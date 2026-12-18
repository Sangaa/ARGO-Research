"""Local candidate: separate observation from mutation, bind nonce globally."""
import sqlite3,hmac,unittest,tempfile
from contextlib import closing
import hermuz_r27 as prev
old=prev.old

def init(p):
    old.init(p)
    with closing(sqlite3.connect(p)) as d,d:
        d.execute('CREATE TABLE IF NOT EXISTS bindings(nonce TEXT PRIMARY KEY, body TEXT NOT NULL)')

def decide(p,b,tag,action,now):
    if not isinstance(b,(tuple,list)) or len(b)!=7 or b[0]!='A' or action not in ('apply','fence','read') or b[6]!=action or not hmac.compare_digest(old.sign(b),tag): return 'NOT_ADMITTED'
    import json
    body=json.dumps(b,separators=(',',':'))
    try:
        with closing(sqlite3.connect(p)) as d,d:
            d.execute('BEGIN IMMEDIATE')
            if now()>=b[5] or d.execute('SELECT 1 FROM revoked WHERE nonce=?',(b[4],)).fetchone(): return 'NOT_ADMITTED'
            prior=d.execute('SELECT body FROM bindings WHERE nonce=?',(b[4],)).fetchone()
            if prior and prior[0]!=body: return 'CONFLICT'
            d.execute('INSERT OR IGNORE INTO bindings VALUES(?,?)',(b[4],body))
            r=d.execute('SELECT digest,nonce,state FROM terminal WHERE authority=? AND job=? AND attempt=?',b[:3]).fetchone()
            if action=='read': return r[2] if r and r[0]==b[3] else 'UNKNOWN'
            if r: return 'NO_CHANGE'
            state='APPLIED' if action=='apply' else 'FENCED_ABSENT'
            d.execute('INSERT INTO terminal VALUES(?,?,?,?,?,?)',(*b[:5],state))
            return state
    except sqlite3.Error: return 'UNKNOWN'

class Tests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.p=t.name+'/db'; init(self.p)
    def call(self,job='j',nonce='n',action='apply',digest='d'):
        b=('A',job,1,digest,nonce,20,action); return decide(self.p,b,old.sign(b),action,lambda:10)
    def test_old_leak(self):
        b=('A','j',1,'d','n',20,'apply'); prev.decide(self.p,b,old.sign(b),'apply',lambda:10)
        f=('A','j',1,'d','other',20,'fence'); self.assertEqual(prev.decide(self.p,f,old.sign(f),'fence',lambda:10),'APPLIED')
    def test_read_scope(self):
        self.assertEqual(self.call(),'APPLIED'); self.assertEqual(self.call(nonce='f',action='fence'),'NO_CHANGE'); self.assertEqual(self.call(nonce='r',action='read'),'APPLIED')
    def test_nonce(self):
        self.assertEqual(self.call(),'APPLIED'); self.assertEqual(self.call(job='other'),'CONFLICT'); self.assertEqual(self.call(action='read'),'CONFLICT')
    def test_read_no_effect(self):
        self.assertEqual(self.call(action='read'),'UNKNOWN'); self.assertEqual(self.call(nonce='a'),'APPLIED')
    def test_revoked_read(self):
        self.call(); old.revoke(self.p,'r'); self.assertEqual(self.call(nonce='r',action='read'),'NOT_ADMITTED')
    def test_rollback_negative(self):
        import shutil
        shutil.copyfile(self.p,self.p+'.bak'); self.assertEqual(self.call(),'APPLIED'); shutil.copyfile(self.p+'.bak',self.p); self.assertEqual(self.call(),'APPLIED')
if __name__=='__main__': unittest.main()
