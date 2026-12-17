"""R25: terminal fence in the effect database; witness never releases by absence."""
import sqlite3, unittest, tempfile, shutil
from contextlib import closing
from concurrent.futures import ThreadPoolExecutor

def init(p):
    with closing(sqlite3.connect(p)) as d,d:
        d.execute('CREATE TABLE terminal(authority TEXT, job TEXT, attempt INTEGER, digest TEXT, nonce TEXT, state TEXT, PRIMARY KEY(authority,job,attempt))')

def decide(p,key,action):
    # key is assumed authenticated by caller; all effect writers must use this gate.
    with closing(sqlite3.connect(p)) as d,d:
        d.execute('BEGIN IMMEDIATE')
        row=d.execute('SELECT digest,nonce,state FROM terminal WHERE authority=? AND job=? AND attempt=?',key[:3]).fetchone()
        if row: return row[2] if row[:2]==key[3:] else 'CONFLICT'
        state={'apply':'APPLIED','fence':'FENCED_ABSENT'}[action]
        d.execute('INSERT INTO terminal VALUES(?,?,?,?,?,?)',(*key,state))
        return state

class Tests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.p=t.name+'/db'; init(self.p); self.k=('A','x',2,'digest','nonce')
    def test_fence_first(self):
        self.assertEqual(decide(self.p,self.k,'fence'),'FENCED_ABSENT'); self.assertEqual(decide(self.p,self.k,'apply'),'FENCED_ABSENT')
    def test_apply_first(self):
        self.assertEqual(decide(self.p,self.k,'apply'),'APPLIED'); self.assertEqual(decide(self.p,self.k,'fence'),'APPLIED')
    def test_nonce_conflict(self):
        decide(self.p,self.k,'fence'); self.assertEqual(decide(self.p,(*self.k[:4],'other'),'apply'),'CONFLICT')
    def test_race(self):
        for i in range(32):
            k=('A','x',i,'digest','nonce')
            with ThreadPoolExecutor(2) as ex:
                a=ex.submit(decide,self.p,k,'apply'); b=ex.submit(decide,self.p,k,'fence'); self.assertEqual(a.result(),b.result())
    def test_rollback_negative(self):
        shutil.copyfile(self.p,self.p+'.bak'); decide(self.p,self.k,'fence'); shutil.copyfile(self.p+'.bak',self.p); self.assertEqual(decide(self.p,self.k,'apply'),'APPLIED')
if __name__=='__main__': unittest.main(verbosity=2)
