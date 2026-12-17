"""External continuity anchor, fail closed on mismatch. Local simulation only.
All callers must use this gate; no direct R28 writes after enrollment.
"""
import sqlite3, hashlib, json, os, shutil, tempfile, unittest
from contextlib import closing
import hermuz_r28 as prev

def fingerprint(p):
    with closing(sqlite3.connect('file:'+os.path.abspath(p)+'?mode=ro',uri=True)) as d:
        d.execute('BEGIN')
        rows=[(t,d.execute('SELECT * FROM '+t+' ORDER BY 1,2' if t!='revoked' else 'SELECT * FROM revoked ORDER BY 1').fetchall()) for t in ('bindings','revoked','terminal')]
        return hashlib.sha256(json.dumps(rows,separators=(',',':')).encode()).hexdigest()

def enroll(p,w):
    # Explicit trusted baseline, never automatic recovery.
    with closing(sqlite3.connect(w)) as d,d:
        d.execute('CREATE TABLE anchor(id INTEGER PRIMARY KEY CHECK(id=1), digest TEXT NOT NULL)')
        d.execute('INSERT INTO anchor VALUES(1,?)',(fingerprint(p),))

def gate(p,w,operation,interrupt=False):
    try:
        with closing(sqlite3.connect('file:'+os.path.abspath(w)+'?mode=rw',uri=True)) as d,d:
            d.execute('BEGIN IMMEDIATE')
            row=d.execute('SELECT digest FROM anchor WHERE id=1').fetchone()
            if not row or row[0]!=fingerprint(p): return 'CONTINUITY_UNKNOWN'
            result=operation()
            if interrupt: raise RuntimeError('simulated interruption after ledger commit')
            d.execute('UPDATE anchor SET digest=? WHERE id=1',(fingerprint(p),))
            return result
    except (sqlite3.Error,OSError): return 'CONTINUITY_UNKNOWN'

class Tests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.p=t.name+'/db'; self.w=t.name+'/anchor'; prev.init(self.p)
    def call(self,nonce='n',action='apply',interrupt=False):
        b=('A','j',1,'d',nonce,20,action)
        return gate(self.p,self.w,lambda:prev.decide(self.p,b,prev.old.sign(b),action,lambda:10),interrupt)
    def test_migration(self):
        b=('A','j',1,'d','n',20,'apply'); prev.decide(self.p,b,prev.old.sign(b),'apply',lambda:10); prev.old.revoke(self.p,'blocked'); enroll(self.p,self.w)
        self.assertEqual(self.call('r','read'),'APPLIED'); self.assertEqual(self.call('blocked','read'),'NOT_ADMITTED'); self.assertEqual(self.call(),'NO_CHANGE')
    def test_rollback(self):
        enroll(self.p,self.w); shutil.copyfile(self.p,self.p+'.bak'); self.assertEqual(self.call(),'APPLIED'); shutil.copyfile(self.p+'.bak',self.p); self.assertEqual(self.call(),'CONTINUITY_UNKNOWN')
    def test_interruption(self):
        enroll(self.p,self.w)
        with self.assertRaises(RuntimeError): self.call(interrupt=True)
        self.assertEqual(self.call(),'CONTINUITY_UNKNOWN')
    def test_missing_anchor(self):
        self.assertEqual(self.call(),'CONTINUITY_UNKNOWN'); self.assertFalse(os.path.exists(self.w))
    def test_both_rollback_negative(self):
        enroll(self.p,self.w)
        for p in (self.p,self.w): shutil.copyfile(p,p+'.bak')
        self.assertEqual(self.call(),'APPLIED')
        for p in (self.p,self.w): shutil.copyfile(p+'.bak',p)
        self.assertEqual(self.call(),'APPLIED')
    def test_revocation_rollback(self):
        enroll(self.p,self.w); shutil.copyfile(self.p,self.p+'.bak'); gate(self.p,self.w,lambda:prev.old.revoke(self.p,'n')); self.assertEqual(self.call(),'NOT_ADMITTED'); shutil.copyfile(self.p+'.bak',self.p); self.assertEqual(self.call(),'CONTINUITY_UNKNOWN')
if __name__=='__main__': unittest.main()
