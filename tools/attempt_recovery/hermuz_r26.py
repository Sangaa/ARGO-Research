"""Integrated local prototype: durable witness is the authoritative terminal gate.
Effect is a transactional ledger entry, not an external side effect.
"""
import sqlite3, hmac, json, hashlib, tempfile, unittest, shutil
from contextlib import closing
from concurrent.futures import ThreadPoolExecutor
KEY=b'fixture-only'
def sign(body):
    return hmac.new(KEY,json.dumps(body,separators=(',',':')).encode(),hashlib.sha256).hexdigest()
def init(p):
    with closing(sqlite3.connect(p)) as d,d:
        d.executescript('CREATE TABLE revoked(nonce TEXT PRIMARY KEY); CREATE TABLE terminal(authority TEXT,job TEXT,attempt INTEGER,digest TEXT,nonce TEXT,state TEXT,PRIMARY KEY(authority,job,attempt));')
def decide(p,b,tag,action,now):
    if not hmac.compare_digest(sign(b),tag) or len(b)!=6 or b[0]!='A' or action not in ('apply','fence'): return 'NOT_ADMITTED'
    k=b[:5]
    try:
        with closing(sqlite3.connect(p)) as d,d:
            d.execute('BEGIN IMMEDIATE')
            r=d.execute('SELECT digest,nonce,state FROM terminal WHERE authority=? AND job=? AND attempt=?',k[:3]).fetchone()
            if r: return r[2] if tuple(r[:2])==tuple(k[3:]) else 'CONFLICT'
            if now()>=b[5] or d.execute('SELECT 1 FROM revoked WHERE nonce=?',(b[4],)).fetchone(): return 'NOT_ADMITTED'
            state='APPLIED' if action=='apply' else 'FENCED_ABSENT'
            d.execute('INSERT INTO terminal VALUES(?,?,?,?,?,?)',(*k,state))
            return state
    except sqlite3.Error: return 'UNKNOWN'
def revoke(p,nonce):
    with closing(sqlite3.connect(p)) as d,d: d.execute('INSERT OR IGNORE INTO revoked VALUES(?)',(nonce,))
def reconcile(p,b,tag,snapshot):
    if not hmac.compare_digest(sign(b),tag): return ('UNKNOWN','UNKNOWN')
    try:
        with closing(sqlite3.connect(p)) as d:
            r=d.execute('SELECT digest,nonce,state FROM terminal WHERE authority=? AND job=? AND attempt=?',b[:3]).fetchone()
        if not r or tuple(r[:2])!=tuple(b[3:5]): return ('UNKNOWN','UNKNOWN')
        return (r[2], 'PRESENT_AT_READ' if tuple(b[:5]) in snapshot else 'ABSENT_AT_READ')
    except sqlite3.Error: return ('UNKNOWN','UNKNOWN')
class Tests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.p=t.name+'/w'; init(self.p); self.b=('A','job',1,'digest','nonce',20)
    def call(self,a,b=None,now=10):
        b=b or self.b; return decide(self.p,b,sign(b),a,lambda:now)
    def test_fence_survives_projection_loss(self):
        self.assertEqual(self.call('fence'),'FENCED_ABSENT'); self.assertEqual(reconcile(self.p,self.b,sign(self.b),set()),('FENCED_ABSENT','ABSENT_AT_READ')); self.assertEqual(self.call('apply'),'FENCED_ABSENT')
    def test_history(self):
        self.assertEqual(self.call('apply'),'APPLIED'); self.assertEqual(reconcile(self.p,self.b,sign(self.b),set()),('APPLIED','ABSENT_AT_READ'))
    def test_auth(self):
        self.assertEqual(decide(self.p,self.b,'bad','apply',lambda:10),'NOT_ADMITTED'); self.assertEqual(self.call('apply',now=20),'NOT_ADMITTED'); revoke(self.p,'nonce'); self.assertEqual(self.call('apply'),'NOT_ADMITTED')
    def test_conflict(self):
        self.call('fence'); self.assertEqual(self.call('apply',('A','job',1,'digest','other',20)),'CONFLICT')
    def test_race(self):
        with ThreadPoolExecutor(8) as ex:
            results=list(ex.map(self.call,['apply','fence']*16))
        self.assertEqual(len(set(results)),1)
    def test_witness_rollback_negative(self):
        shutil.copyfile(self.p,self.p+'.bak'); self.call('fence'); shutil.copyfile(self.p+'.bak',self.p); self.assertEqual(self.call('apply'),'APPLIED')
if __name__=='__main__': unittest.main()
