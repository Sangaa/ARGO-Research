"""Synthetic local runtime experiment. No model/platform integration."""
import hashlib, json, math, sqlite3, subprocess, sys, time, uuid
from pathlib import Path

def encode(x): return json.dumps(x, sort_keys=True, separators=(',', ':'))
def digest(x): return hashlib.sha256(x.encode()).hexdigest()

class Runtime:
    def __init__(self, path):
        self.db=sqlite3.connect(path, isolation_level='IMMEDIATE', timeout=5)
        self.db.executescript('''CREATE TABLE IF NOT EXISTS tasks(id TEXT PRIMARY KEY, seat TEXT, kind TEXT, payload TEXT, state TEXT, token TEXT, deadline REAL, evidence TEXT);
        CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY, task TEXT, kind TEXT, data TEXT);
        CREATE TABLE IF NOT EXISTS effect_intents(
            task_id TEXT PRIMARY KEY,
            effect_id TEXT NOT NULL UNIQUE,
            request_sha256 TEXT NOT NULL,
            phase TEXT NOT NULL,
            attempt INTEGER NOT NULL DEFAULT 0,
            observation TEXT
        );
        CREATE TABLE IF NOT EXISTS experience_searches(
            task_id TEXT NOT NULL,
            claim_token TEXT NOT NULL,
            query TEXT NOT NULL,
            query_sha256 TEXT NOT NULL,
            search_source_blob TEXT NOT NULL,
            search_core_blob TEXT NOT NULL,
            search_mode TEXT NOT NULL CHECK(search_mode = 'BOUNDED_LIBRARY_CARDS_CORE'),
            full_library_module_executed INTEGER NOT NULL CHECK(full_library_module_executed = 0),
            candidate_count INTEGER NOT NULL CHECK(candidate_count >= 0),
            disposition TEXT NOT NULL CHECK(disposition = 'NO_EXPERIENCE'),
            reason TEXT NOT NULL CHECK(reason IN ('NO_CANDIDATES','SELECTED_CARD_NOT_RETRIEVED')),
            selected_card_id TEXT NOT NULL,
            candidate_ids_json TEXT NOT NULL,
            worker_dispatched INTEGER NOT NULL CHECK(worker_dispatched = 0),
            evidence_sha256 TEXT NOT NULL,
            observed_at REAL NOT NULL,
            PRIMARY KEY(task_id, claim_token)
        );''')

    def event(self,task,kind,data):
        self.db.execute('INSERT INTO events(task,kind,data) VALUES(?,?,?)',(task,kind,encode(data)))

    def enqueue(self,id,seat,kind,payload):
        if id.endswith('/verify'):
            raise ValueError('reserved internal task identity')
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            old=self.db.execute('SELECT seat,kind,payload FROM tasks WHERE id=?',(id,)).fetchone()
            if old:
                if old!=(seat,kind,encode(payload)): raise ValueError('identity conflict')
                return
            self.db.execute("INSERT INTO tasks VALUES(?,?,?,?,'READY',NULL,NULL,NULL)",(id,seat,kind,encode(payload)))
            self.event(id,'ENQUEUED',{})

    def claim(self,seat,now,ttl=30):
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            rows=self.db.execute("SELECT id FROM tasks WHERE state='RUNNING' AND deadline<=?",(now,)).fetchall()
            for (id,) in rows:
                self.db.execute("UPDATE tasks SET state='RECONCILE',token=NULL,deadline=NULL WHERE id=?",(id,))
                self.event(id,'LEASE_EXPIRED_RECONCILE',{})
            row=self.db.execute("SELECT id,kind,payload FROM tasks WHERE seat=? AND state='READY' ORDER BY id LIMIT 1",(seat,)).fetchone()
            if row is None:return None
            id,kind,payload=row
            token=uuid.uuid4().hex
            self.db.execute("UPDATE tasks SET state='RUNNING',token=?,deadline=? WHERE id=?",(token,now+ttl,id))
            self.event(id,'CLAIMED',{'seat':seat,'token':token})
            return id,kind,json.loads(payload),token

    def prepare_effect(self, task_id, effect_id, request):
        """Persist a stable effect identity and canonical request hash before dispatch."""
        if type(effect_id) is not str or not effect_id.strip():
            raise ValueError('effect_id required')
        request_sha256=digest(encode(request))
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            task=self.db.execute('SELECT state FROM tasks WHERE id=?',(task_id,)).fetchone()
            if not task or task[0] != 'RUNNING':
                raise ValueError('effect intent requires a RUNNING task')
            old=self.db.execute('SELECT effect_id,request_sha256,phase FROM effect_intents WHERE task_id=?',(task_id,)).fetchone()
            if old:
                if old[0] != effect_id or old[1] != request_sha256:
                    raise ValueError('effect identity/request conflict')
                if old[2] == 'APPLIED':
                    raise ValueError('effect already reconciled as APPLIED')
                return request_sha256
            by_id=self.db.execute('SELECT task_id,request_sha256 FROM effect_intents WHERE effect_id=?',(effect_id,)).fetchone()
            if by_id:
                raise ValueError('effect_id already bound to another task')
            self.db.execute("INSERT INTO effect_intents(task_id,effect_id,request_sha256,phase,attempt,observation) VALUES(?,?,?,'PREPARED',0,NULL)",(task_id,effect_id,request_sha256))
            self.event(task_id,'EFFECT_PREPARED',{'effect_id':effect_id,'request_sha256':request_sha256})
        return request_sha256

    def mark_effect_dispatching(self, task_id):
        """Commit the dispatch boundary before the caller invokes the external system."""
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            task=self.db.execute('SELECT state FROM tasks WHERE id=?',(task_id,)).fetchone()
            row=self.db.execute('SELECT effect_id,request_sha256,phase,attempt FROM effect_intents WHERE task_id=?',(task_id,)).fetchone()
            if not task or task[0] != 'RUNNING' or not row:
                raise ValueError('dispatch requires RUNNING task and prepared effect')
            effect_id,request_sha256,phase,attempt=row
            if phase not in ('PREPARED','NOT_APPLIED_FINAL'):
                raise ValueError('reconciliation required before another dispatch')
            self.db.execute("UPDATE effect_intents SET phase='DISPATCHING',attempt=?,observation=NULL WHERE task_id=?",(attempt+1,task_id))
            self.event(task_id,'EFFECT_DISPATCHING',{'effect_id':effect_id,'request_sha256':request_sha256,'attempt':attempt+1})
            return effect_id,request_sha256,attempt+1

    def inspect_effect(self, effect_id):
        """Read the durable recovery identity/phase for an external adapter."""
        row=self.db.execute('SELECT task_id,effect_id,request_sha256,phase,attempt,observation FROM effect_intents WHERE effect_id=?',(effect_id,)).fetchone()
        if not row:
            raise ValueError('unknown effect_id')
        task_id,stored_id,request_sha256,phase,attempt,observation=row
        return {'task_id':task_id,'effect_id':stored_id,'request_sha256':request_sha256,
                'phase':phase,'attempt':attempt,
                'observation':json.loads(observation) if observation else None}

    def reconcile_effect(self, effect_id, observation):
        """Resolve only from a typed, identity-matching authoritative adapter observation.

        APPLIED -> DONE; NOT_APPLIED_FINAL -> READY; UNKNOWN -> remain RECONCILE.
        The adapter is trusted to assert authoritative evidence; this prototype does
        not cryptographically authenticate that adapter or call an external service.
        """
        required={'effect_id','request_sha256','outcome','proof_type','evidence_id','authoritative'}
        if observation is not None:
            if type(observation) is not dict or set(observation) != required:
                raise ValueError('invalid observation schema')
            if type(observation['authoritative']) is not bool or observation['authoritative'] is not True:
                raise ValueError('authoritative observation required')
            if type(observation['evidence_id']) is not str or not observation['evidence_id'].strip():
                raise ValueError('evidence_id required')
            outcome=observation['outcome']
            if type(outcome) is not str or type(observation['proof_type']) is not str:
                raise ValueError('outcome/proof_type must be strings')
            expected_proof={'APPLIED':'EFFECT_RECEIPT','NOT_APPLIED_FINAL':'FINAL_NON_ACCEPTANCE','UNKNOWN':'INDETERMINATE_QUERY'}
            if outcome not in expected_proof or observation['proof_type'] != expected_proof[outcome]:
                raise ValueError('outcome/proof_type mismatch')
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            row=self.db.execute('''SELECT e.task_id,e.request_sha256,e.phase,e.observation,t.state
                FROM effect_intents e JOIN tasks t ON t.id=e.task_id WHERE e.effect_id=?''',(effect_id,)).fetchone()
            if not row:
                raise ValueError('unknown effect_id')
            task_id,request_sha256,phase,old_observation,task_state=row
            if phase == 'NOT_APPLIED_FINAL' and task_state == 'READY' and observation is None and old_observation:
                prior=json.loads(old_observation)
                if prior.get('proof_type') == 'PERSISTED_PRE_DISPATCH_MARKER':
                    return 'READY'
            if phase == 'PREPARED' and task_state == 'RECONCILE' and observation is None:
                # The durable protocol forbids external dispatch until DISPATCHING is committed.
                # PREPARED therefore proves the dispatch call was never entered.
                observation={'effect_id':effect_id,'request_sha256':request_sha256,
                    'outcome':'NOT_APPLIED_FINAL','proof_type':'PERSISTED_PRE_DISPATCH_MARKER',
                    'evidence_id':'runtime-pre-dispatch:'+task_id,'authoritative':True}
                encoded_observation=encode(observation)
                self.db.execute("UPDATE effect_intents SET phase='NOT_APPLIED_FINAL',observation=? WHERE task_id=?",(encoded_observation,task_id))
                self.db.execute("UPDATE tasks SET state='READY',evidence=?,token=NULL,deadline=NULL WHERE id=?",(encoded_observation,task_id))
                self.event(task_id,'EFFECT_RECONCILED_NOT_APPLIED_FINAL',{'effect_id':effect_id,'request_sha256':request_sha256,'proof_type':'PERSISTED_PRE_DISPATCH_MARKER'})
                return 'READY'
            if observation is None:
                raise ValueError('authoritative adapter observation required after dispatch boundary')
            if observation['effect_id'] != effect_id or observation['request_sha256'] != request_sha256:
                raise ValueError('effect identity/request digest mismatch')
            encoded_observation=encode(observation)
            terminal={'APPLIED':('DONE','APPLIED'),'NOT_APPLIED_FINAL':('READY','NOT_APPLIED_FINAL'),'UNKNOWN':('RECONCILE','UNKNOWN')}
            target_state,target_phase=terminal[outcome]
            if task_state == target_state and phase == target_phase and old_observation == encoded_observation:
                return target_state
            if task_state != 'RECONCILE' or phase not in ('DISPATCHING','UNKNOWN'):
                raise ValueError('task/effect is not awaiting reconciliation')
            self.db.execute('UPDATE effect_intents SET phase=?,observation=? WHERE task_id=?',(target_phase,encoded_observation,task_id))
            if target_state == 'DONE':
                self.db.execute("UPDATE tasks SET state='DONE',evidence=?,token=NULL,deadline=NULL WHERE id=?",(encoded_observation,task_id))
            elif target_state == 'READY':
                self.db.execute("UPDATE tasks SET state='READY',evidence=?,token=NULL,deadline=NULL WHERE id=?",(encoded_observation,task_id))
            else:
                self.db.execute("UPDATE tasks SET state='RECONCILE',evidence=?,token=NULL,deadline=NULL WHERE id=?",(encoded_observation,task_id))
            self.event(task_id,'EFFECT_RECONCILED_'+target_phase,{'effect_id':effect_id,'request_sha256':request_sha256,'evidence_id':observation['evidence_id']})
            return target_state

    def record_no_experience(self, claim, *, query, selected_card_id, reason,
                             candidate_ids, search_source_blob, search_core_blob, search_mode, now):
        # Engine-owned terminal transition, before worker or external-effect dispatch.
        if not isinstance(claim, (tuple, list)) or len(claim) != 4:
            raise ValueError('claim must contain task, kind, payload and token')
        task_id, kind, payload, token = claim
        if type(query) is not str or not query.strip():
            raise ValueError('non-empty query required for NO_EXPERIENCE')
        if type(selected_card_id) is not str or not selected_card_id.strip():
            raise ValueError('selected_card_id required for NO_EXPERIENCE')
        if reason not in ('NO_CANDIDATES', 'SELECTED_CARD_NOT_RETRIEVED'):
            raise ValueError('unsupported NO_EXPERIENCE reason')
        if type(candidate_ids) is not list or any(type(x) is not str or not x.strip() for x in candidate_ids):
            raise ValueError('candidate_ids must be a list of non-empty strings')
        if len(candidate_ids) != len(set(candidate_ids)):
            raise ValueError('candidate_ids must be unique')
        candidate_ids = sorted(candidate_ids)
        if reason == 'NO_CANDIDATES' and candidate_ids:
            raise ValueError('NO_CANDIDATES cannot contain candidate IDs')
        if reason == 'SELECTED_CARD_NOT_RETRIEVED' and (not candidate_ids or selected_card_id in candidate_ids):
            raise ValueError('selected card must be absent from a non-empty candidate set')
        for label, blob in (('search_source_blob', search_source_blob), ('search_core_blob', search_core_blob)):
            if type(blob) is not str or len(blob) != 40 or any(c not in '0123456789abcdef' for c in blob):
                raise ValueError(label + ' must be a lowercase Git blob SHA-1')
        if search_mode != 'BOUNDED_LIBRARY_CARDS_CORE':
            raise ValueError('this local draft records only the bounded Library cards-search core')
        if type(now) not in (int, float) or not math.isfinite(float(now)):
            raise ValueError('now must be a finite number')
        if type(token) is not str or not token:
            raise ValueError('claim token required')

        query_sha256 = digest(query)
        candidates_json = encode(candidate_ids)
        evidence = {
            'schema': 'argo.experience-search.no-hit.v1',
            'disposition': 'NO_EXPERIENCE',
            'reason': reason,
            'query': query,
            'query_sha256': query_sha256,
            'selected_card_id': selected_card_id,
            'candidate_count': len(candidate_ids),
            'candidate_ids': candidate_ids,
            'search_source_blob': search_source_blob,
            'search_core_blob': search_core_blob,
            'search_mode': search_mode,
            'full_library_module_executed': False,
            'worker_dispatched': False,
            'observed_at': now,
        }
        evidence_text = encode(evidence)
        evidence_sha256 = digest(evidence_text)
        expected = (query, query_sha256, search_source_blob, search_core_blob, search_mode, 0,
                    len(candidate_ids), 'NO_EXPERIENCE', reason, selected_card_id,
                    candidates_json, 0, evidence_sha256, now)

        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            prior = self.db.execute(
                '''SELECT query,query_sha256,search_source_blob,search_core_blob,search_mode,
                          full_library_module_executed,candidate_count,disposition,reason,
                          selected_card_id,candidate_ids_json,worker_dispatched,evidence_sha256,observed_at
                   FROM experience_searches WHERE task_id=? AND claim_token=?''',
                (task_id, token),
            ).fetchone()
            if prior:
                # Historical readback must attest the same complete claim as
                # the original write, not merely the task ID and token.
                task_state = self.db.execute(
                    'SELECT state,token,deadline,kind,payload,evidence FROM tasks WHERE id=?',
                    (task_id,),
                ).fetchone()
                if not task_state or task_state[3:5] != (kind, encode(payload)):
                    raise ValueError('NO_EXPERIENCE claim identity conflict')
                if (prior == expected
                        and task_state[:3] == ('NO_EXPERIENCE', None, None)
                        and task_state[5] == evidence_text):
                    return json.loads(task_state[5])
                raise ValueError('NO_EXPERIENCE evidence conflict')

            live = self.db.execute(
                'SELECT state,token,deadline,kind,payload FROM tasks WHERE id=?', (task_id,)
            ).fetchone()
            if (not live or live[0] != 'RUNNING' or live[1] != token
                    or live[2] is None or live[2] <= now
                    or live[3] != kind or live[4] != encode(payload)):
                raise ValueError('stale or mismatched claim; NO_EXPERIENCE refused')

            effect = self.db.execute(
                'SELECT 1 FROM effect_intents WHERE task_id=? LIMIT 1', (task_id,)
            ).fetchone()
            effect_event = self.db.execute(
                "SELECT 1 FROM events WHERE task=? AND kind LIKE 'EFFECT_%' LIMIT 1", (task_id,)
            ).fetchone()
            worker_boundary = self.db.execute(
                "SELECT 1 FROM events WHERE task=? AND kind='WORKER_DISPATCH_BOUNDARY_COMMITTED' LIMIT 1", (task_id,)
            ).fetchone()
            if effect or effect_event:
                raise ValueError('effect intent/dispatch already exists; NO_EXPERIENCE must be pre-effect')
            if worker_boundary:
                raise ValueError('worker dispatch boundary already committed; NO_EXPERIENCE is too late')

            self.db.execute(
                '''INSERT INTO experience_searches
                   (task_id,claim_token,query,query_sha256,search_source_blob,search_core_blob,search_mode,
                    full_library_module_executed,candidate_count,disposition,reason,selected_card_id,
                    candidate_ids_json,worker_dispatched,evidence_sha256,observed_at)
                   VALUES(?,?,?,?,?,?,?,0,?,'NO_EXPERIENCE',?,?,?,0,?,?)''',
                (task_id, token, query, query_sha256, search_source_blob, search_core_blob, search_mode,
                 len(candidate_ids), reason, selected_card_id, candidates_json, evidence_sha256, now),
            )
            cur = self.db.execute(
                "UPDATE tasks SET state='NO_EXPERIENCE',evidence=?,token=NULL,deadline=NULL "
                "WHERE id=? AND state='RUNNING' AND token=? AND deadline>? AND kind=? AND payload=?",
                (evidence_text, task_id, token, now, kind, encode(payload)),
            )
            if cur.rowcount != 1:
                raise ValueError('claim changed while recording NO_EXPERIENCE')
            self.event(task_id, 'NO_EXPERIENCE', {
                'reason': reason,
                'query_sha256': query_sha256,
                'selected_card_id': selected_card_id,
                'candidate_count': len(candidate_ids),
                'candidate_ids': candidate_ids,
                'search_source_blob': search_source_blob,
                'search_core_blob': search_core_blob,
                'search_mode': search_mode,
                'full_library_module_executed': False,
                'worker_dispatched': False,
                'evidence_sha256': evidence_sha256,
            })
        return evidence

    def complete(self,claim,receipt,now):
        id,kind,payload,token=claim
        # Only the trusted local runner supplies this receipt in this prototype.
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            row=self.db.execute('SELECT state,token,deadline,kind,payload FROM tasks WHERE id=?',(id,)).fetchone()
            if not row or row[0]!='RUNNING' or row[1]!=token or row[2]<=now:
                raise ValueError('stale claim')
            if kind != row[3] or encode(payload) != row[4]:
                raise ValueError('claim content mismatch')
            effect=self.db.execute('SELECT phase FROM effect_intents WHERE task_id=?',(id,)).fetchone()
            if effect:
                raise ValueError('effect task must close through reconcile_effect')
            state='FAILED'; result=None
            if receipt['exit']==0:
                try:
                    result=json.loads(receipt['stdout'])
                    if kind=='build' and type(result) is dict and type(result.get('value')) is int and result['value']==payload['n']**2:
                        state='DONE'
                    if kind=='verify' and type(result) is dict and set(result)=={'verified'} and result['verified'] is True and payload['value']==payload['n']**2:
                        state='DONE'
                except (ValueError,TypeError,KeyError):
                    pass
            self.db.execute('UPDATE tasks SET state=?,evidence=?,token=NULL,deadline=NULL WHERE id=?',(state,encode(receipt),id))
            self.event(id,state,{'receipt_sha256':digest(encode(receipt))})
            if kind=='build' and state=='DONE':
                # Result and next task committed together; no lost handoff window.
                child=id+'/verify'
                child_payload={'n':payload['n'],'value':result['value']}
                self.db.execute("INSERT INTO tasks VALUES(?,?,?,?,'READY',NULL,NULL,NULL)",(child,'reviewer','verify',encode(child_payload)))
                self.event(child,'ENQUEUED',{'parent':id})
            return state

    def _commit_worker_dispatch_boundary(self, claim, now):
        # Durable boundary: after this commit the engine must never label the task NO_EXPERIENCE.
        task_id, kind, payload, token = claim
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            live = self.db.execute(
                'SELECT state,token,deadline,kind,payload FROM tasks WHERE id=?', (task_id,)
            ).fetchone()
            if (not live or live[0] != 'RUNNING' or live[1] != token
                    or live[2] is None or live[2] <= now
                    or live[3] != kind or live[4] != encode(payload)):
                raise ValueError('stale or mismatched claim at worker dispatch boundary')
            prior = self.db.execute(
                "SELECT 1 FROM events WHERE task=? AND kind='WORKER_DISPATCH_BOUNDARY_COMMITTED' LIMIT 1",
                (task_id,),
            ).fetchone()
            if prior:
                raise ValueError('worker dispatch boundary already committed')
            self.event(task_id, 'WORKER_DISPATCH_BOUNDARY_COMMITTED', {
                'claim_token_sha256': digest(token),
                'worker_dispatch_attempted': True,
            })

    def run(self,seat,now,pre_dispatch=None):
        claim=self.claim(seat,now)
        if not claim:return None
        if pre_dispatch is not None:
            decision=pre_dispatch(claim)
            if type(decision) is not dict or type(decision.get('disposition')) is not str:
                raise ValueError('pre_dispatch must return a typed decision dictionary')
            disposition=decision['disposition']
            if disposition == 'NO_EXPERIENCE':
                self.record_no_experience(
                    claim,
                    query=decision.get('query'),
                    selected_card_id=decision.get('selected_card_id'),
                    reason=decision.get('reason'),
                    candidate_ids=decision.get('candidate_ids'),
                    search_source_blob=decision.get('search_source_blob'),
                    search_core_blob=decision.get('search_core_blob'),
                    search_mode=decision.get('search_mode'),
                    now=now,
                )
                return 'NO_EXPERIENCE'
            if disposition != 'EXPERIENCE_FOUND':
                raise ValueError('unsupported pre_dispatch disposition')
        self._commit_worker_dispatch_boundary(claim, now)
        _,kind,payload,_=claim
        p=subprocess.run([sys.executable,'-I',str(Path(__file__).resolve()),'worker',kind,encode(payload)],capture_output=True,text=True,timeout=30)
        receipt={'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr}
        return self.complete(claim,receipt,now)

    def status(self,id):
        return self.db.execute('SELECT state FROM tasks WHERE id=?',(id,)).fetchone()[0]

    def close(self):
        self.db.close()

if __name__=='__main__':
    _,mode,kind,raw=sys.argv
    p=json.loads(raw)
    if kind=='build':
        print(encode({'value':p['n']**2}))
    elif kind=='verify':
        print(encode({'verified':p['value']==p['n']**2}))
    else:
        sys.exit(2)
