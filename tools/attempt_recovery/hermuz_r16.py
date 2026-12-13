"""Reconciliation with a terminal, attempt-bound receipt; simulated trusted observer."""
import sqlite3, unittest, tempfile
from contextlib import closing
from itertools import product

def decide(job, attempt, receipt):
    if receipt is None: return 'UNKNOWN'
    j,a,outcome,terminal=receipt
    if (j,a)!=(job,attempt) or terminal is not True: return 'UNKNOWN'
    return {'APPLIED':'DONE','FENCED_ABSENT':'RETRY_CANDIDATE'}.get(outcome,'UNKNOWN')

class Receiver:
    def __init__(self,path):
        self.path=path
        with closing(sqlite3.connect(path)) as d,d:
            d.execute('CREATE TABLE attempts(job TEXT, attempt INTEGER, outcome TEXT, PRIMARY KEY(job,attempt))')
            d.execute('CREATE TABLE counter(v INTEGER)'); d.execute('INSERT INTO counter VALUES(0)')
    def terminal(self,job,attempt,apply):
        with closing(sqlite3.connect(self.path,timeout=10)) as d,d:
            d.execute('BEGIN IMMEDIATE')
            row=d.execute('SELECT outcome FROM attempts WHERE job=? AND attempt=?',(job,attempt)).fetchone()
            if row: return (job,attempt,row[0],True)
            outcome='APPLIED' if apply else 'FENCED_ABSENT'
            if apply: d.execute('UPDATE counter SET v=v+7')
            d.execute('INSERT INTO attempts VALUES(?,?,?)',(job,attempt,outcome))
            return (job,attempt,outcome,True)
    def count(self):
        with closing(sqlite3.connect(self.path)) as d: return d.execute('SELECT v FROM counter').fetchone()[0]

class Tests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.r=Receiver(t.name+'/remote')
    def test_lost_reply(self):
        self.r.terminal('x',1,True)
        self.assertEqual(decide('x',1,self.r.terminal('x',1,False)),'DONE'); self.assertEqual(self.r.count(),7)
    def test_fence_delayed_request(self):
        self.assertEqual(decide('x',1,self.r.terminal('x',1,False)),'RETRY_CANDIDATE')
        self.assertEqual(self.r.terminal('x',1,True)[2],'FENCED_ABSENT'); self.assertEqual(self.r.count(),0)
        self.r.terminal('x',2,True); self.assertEqual(self.r.count(),7)
    def test_negative_unfenced_absence(self):
        # A read of zero does not prevent an old request arriving later.
        self.assertEqual(self.r.count(),0); self.r.terminal('x',2,True); self.r.terminal('x',1,True); self.assertEqual(self.r.count(),14)
    def test_binding(self):
        for j,a,o,t in product(['x','y'],[1,2],['APPLIED','FENCED_ABSENT','OTHER'],[True,False]):
            result=decide('x',1,(j,a,o,t))
            if result!='UNKNOWN': self.assertEqual((j,a,t),('x',1,True)); self.assertIn(o,['APPLIED','FENCED_ABSENT'])
        self.assertEqual(decide('x',1,None),'UNKNOWN')
if __name__=='__main__': unittest.main(verbosity=2)
