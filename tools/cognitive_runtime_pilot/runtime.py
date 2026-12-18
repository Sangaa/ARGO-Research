"""Synthetic local runtime experiment. No model/platform integration."""
import hashlib, json, math, sqlite3, subprocess, sys, time, uuid
from pathlib import Path

def encode(x): return json.dumps(x, sort_keys=True, separators=(',', ':'))
def digest(x): return hashlib.sha256(x.encode()).hexdigest()

def finite_clock(now):
    """One clock rule for claim(), complete() and _effect_claim().

    NaN compares false with everything, so a lease stamped with it is stored as
    NULL and never expires; inf never expires either. bool is refused because
    type(True) is bool, not int.
    """
    if type(now) not in (int,float) or not math.isfinite(now):
        raise ValueError('finite current clock required')
    return now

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
        finite_clock(now)
        if type(ttl) not in (int,float) or not math.isfinite(ttl) or ttl<=0:
            raise ValueError('finite positive lease ttl required')
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            # deadline IS NULL: a RUNNING lease written before the clock rule with a
            # NaN clock (sqlite stores NaN as NULL) is expired, not immortal.
            rows=self.db.execute("SELECT id FROM tasks WHERE state='RUNNING' AND (deadline IS NULL OR deadline<=?)",(now,)).fetchall()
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
        finite_clock(now)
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

    def release_unprepared(self, task_id, now):
        """K1 (HERMUZ, Research #577): a kill after claim() and before prepare_effect()
        leaves an effect-protocol task in RECONCILE with no effect intent, and no API
        could move it. Under the cooperative effect contract, no intent means no
        dispatch marker, so nothing was dispatched: return it to READY.

        Explicit by design. The lease sweep is NOT changed: a plain worker task in
        RECONCILE may have had an unknown effect, and lease expiry alone must never
        retry it. Only a caller that knows this task uses the effect protocol calls this.
        """
        finite_clock(now)
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            row=self.db.execute('SELECT state FROM tasks WHERE id=?',(task_id,)).fetchone()
            if row is None:
                raise ValueError('unknown task')
            if row[0]!='RECONCILE':
                raise ValueError('release_unprepared needs RECONCILE')
            if self.db.execute('SELECT 1 FROM effect_intents WHERE task_id=?',(task_id,)).fetchone():
                raise ValueError('effect intent exists; close it through reconcile_effect')
            self.db.execute("UPDATE tasks SET state='READY',token=NULL,deadline=NULL WHERE id=? AND state='RECONCILE'",(task_id,))
            self.event(task_id,'RELEASED_UNPREPARED',{'reason':'no effect intent under the cooperative effect protocol','at':now})
            return 'READY'

    def complete(self,claim,receipt,now):
        id,kind,payload,token=claim
        finite_clock(now)
        # Only the trusted local runner supplies this receipt in this prototype.
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            row=self.db.execute('SELECT state,token,deadline,kind,payload FROM tasks WHERE id=?',(id,)).fetchone()
            if not row or row[0]!='RUNNING' or row[1]!=token or row[2] is None or row[2]<=now:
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

    def run(self,seat,now):
        claim=self.claim(seat,now)
        if not claim:return None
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
