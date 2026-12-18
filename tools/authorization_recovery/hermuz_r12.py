"""Local transactional effect prototype. No external exactly-once claim."""
import sqlite3, tempfile, unittest, subprocess, sys, os
from contextlib import closing
from pathlib import Path

def init(p):
    with closing(sqlite3.connect(p)) as d, d:
        d.execute('CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY, amount INTEGER NOT NULL, done INTEGER NOT NULL DEFAULT 0)')
        d.execute('CREATE TABLE IF NOT EXISTS counter(v INTEGER NOT NULL)')
        d.execute('INSERT INTO counter SELECT 0 WHERE NOT EXISTS(SELECT 1 FROM counter)')

def enqueue(p,k,a):
    with closing(sqlite3.connect(p)) as d, d:
        d.execute('INSERT INTO jobs(id,amount) VALUES (?,?) ON CONFLICT(id) DO NOTHING',(k,a))
        if d.execute('SELECT amount FROM jobs WHERE id=?',(k,)).fetchone()!=(a,): raise ValueError('identity conflict')

def execute(p,k,crash=''):
    with closing(sqlite3.connect(p,timeout=10)) as d:
        d.execute('BEGIN IMMEDIATE')
        row=d.execute('SELECT amount,done FROM jobs WHERE id=?',(k,)).fetchone()
        if row is None: return 'MISSING'
        if row[1]: return 'DONE'
        if crash=='before': os._exit(77)
        d.execute('UPDATE counter SET v=v+?',(row[0],))
        if crash=='effect': os._exit(77)
        d.execute('UPDATE jobs SET done=1 WHERE id=?',(k,))
        if crash=='marked': os._exit(77)
        d.commit()
        if crash=='committed': os._exit(77)
        return 'APPLIED'

class Tests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.p=Path(t.name)/'db'; init(self.p)
    def state(self):
        with closing(sqlite3.connect(self.p)) as d: return d.execute('SELECT v FROM counter').fetchone()[0],d.execute('SELECT sum(done) FROM jobs').fetchone()[0]
    def child(self,k,stage): return subprocess.run([sys.executable,__file__,'worker',str(self.p),k,stage],capture_output=True)
    def test_crashes(self):
        for i,stage in enumerate(('before','effect','marked','committed')):
            k=str(i); enqueue(self.p,k,7); self.assertEqual(self.child(k,stage).returncode,77)
            self.assertEqual(self.state(),(7*(i+(stage=='committed')),i+(stage=='committed')))
            self.assertEqual(execute(self.p,k),'DONE' if stage=='committed' else 'APPLIED'); self.assertEqual(execute(self.p,k),'DONE'); self.assertEqual(self.state(),(7*(i+1),i+1))
    def test_process_race(self):
        enqueue(self.p,'x',5)
        ps=[subprocess.Popen([sys.executable,__file__,'worker',str(self.p),'x',''],stdout=subprocess.PIPE) for _ in range(8)]
        results=[p.communicate()[0].decode().strip() for p in ps]; self.assertTrue(all(p.returncode==0 for p in ps)); self.assertEqual(sorted(results),['APPLIED']+['DONE']*7); self.assertEqual(self.state(),(5,1))
    def test_conflict(self):
        enqueue(self.p,'x',5); enqueue(self.p,'x',5)
        with self.assertRaises(ValueError): enqueue(self.p,'x',6)
        self.assertEqual(execute(self.p,'x'),'APPLIED'); self.assertEqual(self.state(),(5,1))
    def test_missing(self): self.assertEqual(execute(self.p,'x'),'MISSING'); self.assertEqual(self.state(),(0,None))
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='worker': print(execute(*sys.argv[2:]))
    else: unittest.main(verbosity=2)
