"""Action-bound authorization; local ledger only. R26 remains unchanged."""
import hermuz_r26 as old
import sqlite3, hmac, tempfile, unittest, subprocess, sys, os
from contextlib import closing

def decide(p,b,tag,action,now,crash=None):
    if not isinstance(b,(tuple,list)) or len(b)!=7 or b[0]!='A' or action not in ('apply','fence') or b[6]!=action or not hmac.compare_digest(old.sign(b),tag): return 'NOT_ADMITTED'
    k=b[:5]
    try:
        with closing(sqlite3.connect(p)) as d,d:
            d.execute('BEGIN IMMEDIATE')
            if now()>=b[5] or d.execute('SELECT 1 FROM revoked WHERE nonce=?',(b[4],)).fetchone(): return 'NOT_ADMITTED'
            r=d.execute('SELECT digest,nonce,state FROM terminal WHERE authority=? AND job=? AND attempt=?',k[:3]).fetchone()
            if r: return r[2] if r[0]==k[3] else 'CONFLICT'
            state='APPLIED' if action=='apply' else 'FENCED_ABSENT'
            d.execute('INSERT INTO terminal VALUES(?,?,?,?,?,?)',(*k,state))
            if crash=='before': os._exit(71)
            d.commit()
            if crash=='after': os._exit(72)
            return state
    except sqlite3.Error: return 'UNKNOWN'

class Tests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.p=t.name+'/db'; old.init(self.p); self.b=('A','job',1,'digest','nonce',20,'apply')
    def call(self,b,action): return decide(self.p,b,old.sign(b),action,lambda:10)
    def test_old_vulnerability(self):
        b=self.b[:6]; self.assertEqual(old.decide(self.p,b,old.sign(b),'fence',lambda:10),'FENCED_ABSENT')
    def test_cross_scope(self):
        self.assertEqual(self.call(self.b,'fence'),'NOT_ADMITTED'); self.assertEqual(self.call(self.b[:6]+('fence',),'apply'),'NOT_ADMITTED'); self.assertEqual(self.call(self.b,'apply'),'APPLIED')
    def test_tamper(self):
        self.assertEqual(decide(self.p,self.b[:6]+('fence',),old.sign(self.b),'fence',lambda:10),'NOT_ADMITTED')
    def test_distinct_authorizations(self):
        f=('A','job',1,'digest','fence-nonce',20,'fence'); self.assertEqual(self.call(f,'fence'),'FENCED_ABSENT'); self.assertEqual(self.call(self.b,'apply'),'FENCED_ABSENT')
    def test_revoked(self):
        old.revoke(self.p,'nonce'); self.assertEqual(self.call(self.b,'apply'),'NOT_ADMITTED')
    def crash(self,phase,code):
        r=subprocess.run([sys.executable,'-c','import hermuz_r27 as m; import sys; b='+repr(self.b)+'; m.decide(sys.argv[1],b,m.old.sign(b),"apply",lambda:10,sys.argv[2])',self.p,phase]); self.assertEqual(r.returncode,code)
    def test_crash_before(self):
        self.crash('before',71); self.assertEqual(self.call(self.b[:6]+('fence',),'fence'),'FENCED_ABSENT')
    def test_crash_after(self):
        self.crash('after',72); self.assertEqual(self.call(self.b[:6]+('fence',),'fence'),'APPLIED')
if __name__=='__main__': unittest.main()
