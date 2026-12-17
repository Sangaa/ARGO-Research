"""Non-idempotent receiver: conservative recovery, no automatic retry after uncertainty."""
import sqlite3, os, sys, subprocess, tempfile, unittest
from contextlib import closing

def init(l,r):
    with closing(sqlite3.connect(l)) as d,d:
        d.execute("CREATE TABLE job(id TEXT PRIMARY KEY, state TEXT NOT NULL)")
        d.execute("INSERT INTO job VALUES ('x','READY')")
    with closing(sqlite3.connect(r)) as d,d:
        d.execute('CREATE TABLE counter(v INTEGER)'); d.execute('INSERT INTO counter VALUES(0)')
def state(l):
    with closing(sqlite3.connect(l)) as d: return d.execute('SELECT state FROM job').fetchone()[0]
def effect(r):
    with closing(sqlite3.connect(r)) as d,d: d.execute('UPDATE counter SET v=v+7')
def run(l,r,stage=''):
    with closing(sqlite3.connect(l,timeout=10)) as d,d:
        if not d.execute("UPDATE job SET state='UNKNOWN' WHERE state='READY'").rowcount: return state(l)
    if stage=='before': os._exit(77)
    effect(r)
    if stage=='after': os._exit(77)
    with closing(sqlite3.connect(l)) as d,d: d.execute("UPDATE job SET state='DONE' WHERE state='UNKNOWN'")
    return 'DONE'
class Tests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.l=t.name+'/l'; self.r=t.name+'/r'; init(self.l,self.r)
    def count(self):
        with closing(sqlite3.connect(self.r)) as d: return d.execute('SELECT v FROM counter').fetchone()[0]
    def cmd(self,stage=''): return [sys.executable,__file__,self.l,self.r,stage]
    def test_before(self):
        self.assertEqual(subprocess.run(self.cmd('before')).returncode,77); self.assertEqual(run(self.l,self.r),'UNKNOWN'); self.assertEqual(self.count(),0)
    def test_after(self):
        self.assertEqual(subprocess.run(self.cmd('after')).returncode,77); self.assertEqual(run(self.l,self.r),'UNKNOWN'); self.assertEqual(self.count(),7)
    def test_negative(self):
        self.assertEqual(subprocess.run(self.cmd('after')).returncode,77); effect(self.r); self.assertEqual(self.count(),14)
    def test_normal(self):
        self.assertEqual(run(self.l,self.r),'DONE'); self.assertEqual(run(self.l,self.r),'DONE'); self.assertEqual(self.count(),7)
    def test_race(self):
        ps=[subprocess.Popen(self.cmd(),stdout=subprocess.PIPE,text=True) for _ in range(8)]
        for p in ps: p.communicate(); self.assertEqual(p.returncode,0)
        self.assertEqual(self.count(),7); self.assertEqual(state(self.l),'DONE')
if __name__=='__main__':
    if len(sys.argv)>1: print(run(*sys.argv[1:]))
    else: unittest.main(verbosity=2)
