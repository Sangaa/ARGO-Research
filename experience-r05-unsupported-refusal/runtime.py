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

    SUPPORTED_EXPERIENCE_KINDS=('build','verify')

    def enqueue(self,id,seat,kind,payload):
        if id.endswith('/verify'):
            raise ValueError('reserved internal task identity')
        # HERMUZ R05 successor: refuse before any durable write, so an
        # unsupported experience-gated task never reaches the claim boundary
        # (the K1 window between claim() and the refusal cannot open for it).
        if self._requires_experience(payload) and kind not in self.SUPPORTED_EXPERIENCE_KINDS:
            raise ValueError('experience-gated kind not supported: %s' % kind)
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

    def _effect_claim(self, claim, now):
        """Called inside the same IMMEDIATE transaction as the effect write.

        now uses the same trusted clock domain as claim()/complete(); it must
        represent the current time, not the original claim time.
        """
        if type(now) not in (int,float) or not math.isfinite(now):
            raise ValueError('finite current clock required')
        task_id,kind,payload,token=claim
        row=self.db.execute('SELECT state,token,deadline,kind,payload,evidence FROM tasks WHERE id=?',(task_id,)).fetchone()
        if not row or row[0]!='RUNNING' or row[1]!=token or row[2] is None or row[2]<=now:
            raise ValueError('stale claim')
        if kind!=row[3] or encode(payload)!=row[4]:
            raise ValueError('claim content mismatch')
        return task_id,row[5]

    @staticmethod
    def _release_matches(effect_id, request_sha256, attempt, stored, evidence):
        """A prior local release is usable only before the next dispatch marker.

        Legacy unbound observations are deliberately not auto-promoted.
        """
        if not stored or stored!=evidence:
            return False
        prior=json.loads(stored)
        if type(prior) is not dict:
            return False
        if (prior.get('effect_id')!=effect_id or prior.get('request_sha256')!=request_sha256
                or type(prior.get('attempt')) is not int or prior['attempt']!=attempt
                or prior.get('authoritative') is not True or prior.get('outcome')!='NOT_APPLIED_FINAL'
                or type(prior.get('evidence_id')) is not str or not prior['evidence_id'].strip()):
            return False
        return ((attempt==0 and prior.get('proof_type')=='PERSISTED_PRE_DISPATCH_MARKER')
                or (attempt>=1 and prior.get('proof_type')=='FINAL_NON_ACCEPTANCE'))

    def prepare_effect(self, claim, effect_id, request, now):
        """Bind a stable effect/request to the current unexpired full claim."""
        if type(effect_id) is not str or not effect_id.strip():
            raise ValueError('effect_id required')
        request_sha256=digest(encode(request))
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            task_id,evidence=self._effect_claim(claim,now)
            if self._requires_experience(claim[2]):
                raise ValueError('experience-gated external effects not supported')
            old=self.db.execute('SELECT effect_id,request_sha256,phase,attempt,observation FROM effect_intents WHERE task_id=?',(task_id,)).fetchone()
            if old:
                if old[0]!=effect_id or old[1]!=request_sha256:
                    raise ValueError('effect identity/request conflict')
                if old[2] not in ('PREPARED','NOT_APPLIED_FINAL'):
                    raise ValueError('reconciliation required before preparation')
                if old[2]=='NOT_APPLIED_FINAL' and not self._release_matches(effect_id,request_sha256,old[3],old[4],evidence):
                    raise ValueError('prior release is not generation-bound; explicit recovery required')
                return request_sha256
            by_id=self.db.execute('SELECT task_id FROM effect_intents WHERE effect_id=?',(effect_id,)).fetchone()
            if by_id:
                raise ValueError('effect_id already bound to another task')
            self.db.execute("INSERT INTO effect_intents(task_id,effect_id,request_sha256,phase,attempt,observation) VALUES(?,?,?,'PREPARED',0,NULL)",(task_id,effect_id,request_sha256))
            self.event(task_id,'EFFECT_PREPARED',{'effect_id':effect_id,'request_sha256':request_sha256,'claim_token':claim[3]})
        return request_sha256

    def mark_effect_dispatching(self, claim, effect_id, request, now):
        """Commit the marker exactly once before cooperative provider dispatch."""
        request_sha256=digest(encode(request))
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            task_id,evidence=self._effect_claim(claim,now)
            if self._requires_experience(claim[2]):
                raise ValueError('experience-gated external effects not supported')
            row=self.db.execute('SELECT effect_id,request_sha256,phase,attempt,observation FROM effect_intents WHERE task_id=?',(task_id,)).fetchone()
            if not row:
                raise ValueError('dispatch requires prepared effect')
            stored_id,stored_digest,phase,attempt,prior=row
            if (effect_id,request_sha256)!=(stored_id,stored_digest):
                raise ValueError('effect identity/request conflict')
            if phase not in ('PREPARED','NOT_APPLIED_FINAL'):
                raise ValueError('reconciliation required before another dispatch')
            if phase=='NOT_APPLIED_FINAL' and not self._release_matches(effect_id,request_sha256,attempt,prior,evidence):
                raise ValueError('prior release is not generation-bound; explicit recovery required')
            self.db.execute("UPDATE effect_intents SET phase='DISPATCHING',attempt=?,observation=NULL WHERE task_id=?",(attempt+1,task_id))
            # The old proof is historical (in events), not current-attempt evidence.
            self.db.execute("UPDATE tasks SET evidence=NULL WHERE id=?",(task_id,))
            self.event(task_id,'EFFECT_DISPATCHING',{'effect_id':effect_id,'request_sha256':request_sha256,'attempt':attempt+1,'claim_token':claim[3]})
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
        """Resolve only current-generation typed authoritative evidence.

        Trusts the adapter and cooperative dispatch protocol; does not authenticate
        a real provider or prove finality. None never releases a new dispatch.
        """
        required={'effect_id','request_sha256','attempt','outcome','proof_type','evidence_id','authoritative'}
        if observation is not None:
            if type(observation) is not dict or set(observation)!=required:
                raise ValueError('invalid observation schema')
            if type(observation['attempt']) is not int or observation['attempt']<1:
                raise ValueError('positive integer dispatch attempt required')
            if observation['authoritative'] is not True:
                raise ValueError('authoritative observation required')
            if type(observation['evidence_id']) is not str or not observation['evidence_id'].strip():
                raise ValueError('evidence_id required')
            outcome=observation['outcome']
            expected_proof={'APPLIED':'EFFECT_RECEIPT','NOT_APPLIED_FINAL':'FINAL_NON_ACCEPTANCE','UNKNOWN':'INDETERMINATE_QUERY'}
            if type(outcome) is not str or outcome not in expected_proof or observation['proof_type']!=expected_proof[outcome]:
                raise ValueError('outcome/proof_type mismatch')
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            row=self.db.execute("""SELECT e.task_id,e.request_sha256,e.phase,e.attempt,e.observation,t.state,t.evidence
                FROM effect_intents e JOIN tasks t ON t.id=e.task_id WHERE e.effect_id=?""",(effect_id,)).fetchone()
            if not row:
                raise ValueError('unknown effect_id')
            task_id,request_sha256,phase,attempt,old_observation,task_state,task_evidence=row
            if observation is None:
                if phase=='NOT_APPLIED_FINAL' and task_state in ('READY','RECONCILE'):
                    if not self._release_matches(effect_id,request_sha256,attempt,old_observation,task_evidence):
                        raise ValueError('prior release is not generation-bound; explicit recovery required')
                    if task_state=='RECONCILE':
                        # No new dispatch was committed: preserve prior proof and attempt.
                        self.db.execute("UPDATE tasks SET state='READY',token=NULL,deadline=NULL WHERE id=?",(task_id,))
                        self.event(task_id,'UNDISPATCHED_LEASE_RELEASED',{'effect_id':effect_id,'request_sha256':request_sha256,'attempt':attempt,'prior_observation_sha256':digest(old_observation)})
                    return 'READY'
                if phase=='PREPARED' and attempt==0 and task_state=='RECONCILE':
                    prior={'effect_id':effect_id,'request_sha256':request_sha256,'attempt':0,
                        'outcome':'NOT_APPLIED_FINAL','proof_type':'PERSISTED_PRE_DISPATCH_MARKER',
                        'evidence_id':'runtime-pre-dispatch:'+task_id,'authoritative':True}
                    encoded=encode(prior)
                    self.db.execute("UPDATE effect_intents SET phase='NOT_APPLIED_FINAL',observation=? WHERE task_id=?",(encoded,task_id))
                    self.db.execute("UPDATE tasks SET state='READY',evidence=?,token=NULL,deadline=NULL WHERE id=?",(encoded,task_id))
                    self.event(task_id,'EFFECT_RECONCILED_NOT_APPLIED_FINAL',{'effect_id':effect_id,'request_sha256':request_sha256,'attempt':0,'observation':prior})
                    return 'READY'
                raise ValueError('authoritative adapter observation required after dispatch boundary')
            if observation['effect_id']!=effect_id or observation['request_sha256']!=request_sha256:
                raise ValueError('effect identity/request digest mismatch')
            if observation['attempt']!=attempt:
                raise ValueError('stale dispatch observation')
            encoded=encode(observation)
            terminal={'APPLIED':('DONE','APPLIED'),'NOT_APPLIED_FINAL':('READY','NOT_APPLIED_FINAL'),'UNKNOWN':('RECONCILE','UNKNOWN')}
            target_state,target_phase=terminal[outcome]
            if task_state==target_state and phase==target_phase and old_observation==encoded and task_evidence==encoded:
                return target_state
            if task_state!='RECONCILE' or phase not in ('DISPATCHING','UNKNOWN'):
                raise ValueError('task/effect is not awaiting reconciliation')
            # Never silently accept a previously recorded evidence ID as a new
            # generation's proof. Fresh provider receipts must have fresh IDs.
            for (raw,) in self.db.execute("SELECT data FROM events WHERE task=? AND kind LIKE 'EFFECT_RECONCILED_%'",(task_id,)):
                event=json.loads(raw)
                old=event.get('observation')
                prior_id=old.get('evidence_id') if type(old) is dict else event.get('evidence_id')
                if prior_id==observation['evidence_id'] and (event.get('attempt')!=attempt or old!=observation):
                    raise ValueError('observation evidence identity conflict')
            self.db.execute("UPDATE effect_intents SET phase=?,observation=? WHERE task_id=?",(target_phase,encoded,task_id))
            self.db.execute("UPDATE tasks SET state=?,evidence=?,token=NULL,deadline=NULL WHERE id=?",(target_state,encoded,task_id))
            self.event(task_id,'EFFECT_RECONCILED_'+target_phase,{'effect_id':effect_id,'request_sha256':request_sha256,'attempt':attempt,'evidence_id':observation['evidence_id'],'observation':observation})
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

            if self._requires_experience(payload):
                raise ValueError('task-bound full search required; bounded receipt not accepted')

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
            decision=None
            if self._requires_experience(payload):
                decision=self._experience_receipt(claim)
                if not decision or decision['decision']!='FOUND':
                    raise ValueError('experience receipt required before completion')
                boundary=self.db.execute("SELECT data FROM events WHERE task=? AND kind='WORKER_DISPATCH_BOUNDARY_COMMITTED'",(id,)).fetchone()
                if not boundary or json.loads(boundary[0]).get('experience_receipt_sha256')!=digest(encode(decision)):
                    raise ValueError('experience-bound worker boundary required')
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
            link={'receipt_sha256':digest(encode(receipt))}
            if decision is not None: link['experience_receipt_sha256']=digest(encode(decision))
            self.event(id,state,link)
            if kind=='build' and state=='DONE':
                # Result and next task committed together; no lost handoff window.
                child=id+'/verify'
                child_payload={'n':payload['n'],'value':result['value']}
                child_event={'parent':id}
                if decision is not None:
                    child_payload.update(experience_query=payload['experience_query'], experience_card=payload['experience_card'])
                    child_event['parent_experience_receipt_sha256']=digest(encode(decision))
                self.db.execute("INSERT INTO tasks VALUES(?,?,?,?,'READY',NULL,NULL,NULL)",(child,'reviewer','verify',encode(child_payload)))
                self.event(child,'ENQUEUED',child_event)
            return state

    @staticmethod
    def _requires_experience(payload):
        return type(payload) is dict and ('experience_query' in payload or 'experience_card' in payload)

    def _experience_receipt(self, claim):
        task_id,kind,payload,token=claim
        identity={'task_id':task_id,'kind':kind,'payload_sha256':digest(encode(payload)),'claim_token':token}
        task=self.db.execute('SELECT kind,payload FROM tasks WHERE id=?',(task_id,)).fetchone()
        if not task or task!=(kind,encode(payload)):
            raise ValueError('experience claim identity conflict')
        for (raw,) in self.db.execute("SELECT data FROM events WHERE task=? AND kind='EXPERIENCE_DECISION_V1'",(task_id,)):
            receipt=json.loads(raw)
            if receipt['identity']['claim_token']==token:
                if receipt['identity']!=identity:
                    raise ValueError('experience claim identity conflict')
                return receipt

    def read_experience_receipt(self, claim):
        # Historical readback is read-only, never a new authorization.
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            receipt=self._experience_receipt(claim)
            if not receipt:
                raise ValueError('experience receipt not found')
            if receipt['decision']=='NO_EXPERIENCE':
                state=self.db.execute('SELECT state,token,deadline,evidence FROM tasks WHERE id=?',(claim[0],)).fetchone()
                if state!=('NO_EXPERIENCE',None,None,encode(receipt)):
                    raise ValueError('experience receipt state conflict')
            return receipt

    def _commit_experience(self, claim, clock):
        from library_search_receipt import search_receipt
        task_id,kind,payload,token=claim
        query,requested=payload.get('experience_query'),payload.get('experience_card')
        if type(query) is not str or not query.strip() or type(requested) is not str or not requested.strip():
            raise ValueError('invalid task-bound search policy')
        try:
            receipt=search_receipt(query,requested)
        except Exception as exc:
            # Technical failure is not a search result or evidence of absence.
            with self.db:
                self.db.execute('BEGIN IMMEDIATE')
                self._effect_claim(claim,clock())
                if self._experience_receipt(claim) or self.db.execute("SELECT 1 FROM events WHERE task=? AND (kind LIKE 'EFFECT_%' OR kind='WORKER_DISPATCH_BOUNDARY_COMMITTED')",(task_id,)).fetchone() or self.db.execute('SELECT 1 FROM effect_intents WHERE task_id=?',(task_id,)).fetchone():
                    raise ValueError('search failure requires pre-dispatch boundary') from exc
                failure={'task_id':task_id,'kind':kind,'payload_sha256':digest(encode(payload)), 'claim_token':token,'error_type':type(exc).__name__,'error':str(exc),'query':query,'requested_id':requested}
                self.event(task_id,'EXPERIENCE_SEARCH_FAILED',failure)
                self.db.execute("UPDATE tasks SET state='SEARCH_FAILED',evidence=?,token=NULL,deadline=NULL WHERE id=?",(encode(failure),task_id))
            return {'decision':'SEARCH_FAILED'}
        receipt['identity']={'task_id':task_id,'kind':kind,'payload_sha256':digest(encode(payload)),'claim_token':token}
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            self._effect_claim(claim,clock())
            if self._experience_receipt(claim):
                raise ValueError('decision already recorded for this claim')
            if self.db.execute('SELECT 1 FROM effect_intents WHERE task_id=?',(task_id,)).fetchone() or self.db.execute("SELECT 1 FROM events WHERE task=? AND (kind LIKE 'EFFECT_%' OR kind='WORKER_DISPATCH_BOUNDARY_COMMITTED')",(task_id,)).fetchone():
                raise ValueError('experience decision requires pre-dispatch boundary')
            self.event(task_id,'EXPERIENCE_DECISION_V1',receipt)
            if receipt['decision']=='NO_EXPERIENCE':
                self.db.execute("UPDATE tasks SET state='NO_EXPERIENCE',evidence=?,token=NULL,deadline=NULL WHERE id=?",(encode(receipt),task_id))
            else:
                # Receipt and dispatch authorization commit together.
                self.event(task_id,'WORKER_DISPATCH_BOUNDARY_COMMITTED',{'claim_token_sha256':digest(token),'experience_receipt_sha256':digest(encode(receipt))})
        return receipt

    def _refuse_unsupported(self, claim, clock):
        task_id,kind,payload,token=claim
        evidence={'task_id':task_id,'kind':kind,'payload_sha256':digest(encode(payload)),
                  'claim_token_sha256':digest(token),'reason':'UNSUPPORTED_EXPERIENCE_GATED_KIND',
                  'supported_kinds':list(self.SUPPORTED_EXPERIENCE_KINDS),
                  'search_invoked':False,'worker_dispatched':False}
        evidence_text=encode(evidence)
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            now=clock()
            self._effect_claim(claim,now)          # raises 'stale claim' / mismatch
            if (self._experience_receipt(claim)
                    or self.db.execute('SELECT 1 FROM effect_intents WHERE task_id=?',(task_id,)).fetchone()
                    or self.db.execute("SELECT 1 FROM events WHERE task=? AND (kind LIKE 'EFFECT_%' OR kind='WORKER_DISPATCH_BOUNDARY_COMMITTED')",(task_id,)).fetchone()):
                raise ValueError('unsupported refusal requires pre-dispatch boundary')
            cur=self.db.execute(
                "UPDATE tasks SET state='UNSUPPORTED_CAPABILITY',evidence=?,token=NULL,deadline=NULL "
                "WHERE id=? AND state='RUNNING' AND token=? AND deadline>? AND kind=? AND payload=?",
                (evidence_text,task_id,token,now,kind,encode(payload)))
            if cur.rowcount!=1:
                raise ValueError('stale claim')
            self.event(task_id,'EXPERIENCE_UNSUPPORTED_CAPABILITY',evidence)
        return 'UNSUPPORTED_CAPABILITY'

    def _settle_stranded_unsupported(self, seat):
        # ARGO review of #637 (residual): a legacy unsupported row whose worker died
        # after claim() and before _refuse_unsupported() is swept to RECONCILE, and
        # nothing releases it. Its answer is already known (unsupported), so settle it
        # here, but only while nothing of the effect protocol has started.
        settled=[]
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            rows=self.db.execute("SELECT id,kind,payload FROM tasks WHERE seat=? AND state='RECONCILE' ORDER BY id",(seat,)).fetchall()
            for task_id,kind,raw in rows:
                payload=json.loads(raw)
                if not self._requires_experience(payload) or kind in self.SUPPORTED_EXPERIENCE_KINDS:
                    continue
                if (self.db.execute("SELECT 1 FROM events WHERE task=? AND kind='EXPERIENCE_DECISION_V1'",(task_id,)).fetchone()
                        or self.db.execute('SELECT 1 FROM effect_intents WHERE task_id=?',(task_id,)).fetchone()
                        or self.db.execute("SELECT 1 FROM events WHERE task=? AND (kind LIKE 'EFFECT_%' OR kind='WORKER_DISPATCH_BOUNDARY_COMMITTED')",(task_id,)).fetchone()):
                    continue  # something may have happened: leave it for effect reconciliation
                evidence={'task_id':task_id,'kind':kind,'payload_sha256':digest(raw),
                          'claim_token_sha256':None,'from_state':'RECONCILE',
                          'reason':'UNSUPPORTED_EXPERIENCE_GATED_KIND',
                          'supported_kinds':list(self.SUPPORTED_EXPERIENCE_KINDS),
                          'search_invoked':False,'worker_dispatched':False}
                cur=self.db.execute(
                    "UPDATE tasks SET state='UNSUPPORTED_CAPABILITY',evidence=?,token=NULL,deadline=NULL "
                    "WHERE id=? AND state='RECONCILE' AND kind=? AND payload=?",(encode(evidence),task_id,kind,raw))
                if cur.rowcount==1:
                    self.event(task_id,'EXPERIENCE_UNSUPPORTED_CAPABILITY',evidence)
                    settled.append(task_id)
        return settled

    def run(self,seat,now,clock=None):
        clock=clock or (lambda:now)
        claim=self.claim(seat,now)
        self._settle_stranded_unsupported(seat)
        if not claim:return None
        _,kind,payload,_=claim
        if self._requires_experience(payload):
            if kind not in self.SUPPORTED_EXPERIENCE_KINDS:
                # Rows enqueued before this successor (or written directly) still
                # exist; settle them as a typed terminal refusal instead of
                # raising with the task left RUNNING (HERMUZ #532 7831175992).
                return self._refuse_unsupported(claim,clock)
            decision=self._commit_experience(claim,clock)
            if decision['decision'] in ('NO_EXPERIENCE','SEARCH_FAILED'):
                return decision['decision']
        p=subprocess.run([sys.executable,'-I',str(Path(__file__).resolve()),'worker',kind,encode(payload)],capture_output=True,text=True,timeout=30)
        receipt={'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr}
        return self.complete(claim,receipt,clock())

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
