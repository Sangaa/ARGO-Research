"""Synthetic local runtime experiment. No model/platform integration."""
import hashlib, json, sqlite3, subprocess, sys, time, uuid
from pathlib import Path

def encode(x): return json.dumps(x, sort_keys=True, separators=(',', ':'))
def digest(x): return hashlib.sha256(x.encode()).hexdigest()

class Runtime:
    def __init__(self, path):
        self.db=sqlite3.connect(path, isolation_level='IMMEDIATE', timeout=5)
        self.db.executescript('''CREATE TABLE IF NOT EXISTS tasks(id TEXT PRIMARY KEY, seat TEXT, kind TEXT, payload TEXT, state TEXT, token TEXT, deadline REAL, evidence TEXT);
        CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY, task TEXT, kind TEXT, data TEXT);''')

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
