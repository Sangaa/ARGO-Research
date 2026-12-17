"""Independent durable reservation witness. Fail closed; no cross-DB atomicity assumed."""
import sqlite3, tempfile, shutil, unittest, subprocess, sys, os
from contextlib import closing
import hermuz_r22 as prev
import hermuz_r18 as old

def witness_init(p):
    with closing(sqlite3.connect(p)) as d,d:
        d.execute('CREATE TABLE reservations(job TEXT, attempt INTEGER, digest TEXT, state TEXT, PRIMARY KEY(job,attempt))')

def run(w,a,proof,expected,cut=None):
    # Reservation is intentionally irreversible without independent reconciliation.
    with closing(sqlite3.connect(w)) as d,d:
        d.execute('BEGIN IMMEDIATE')
        row=d.execute('SELECT digest,state FROM reservations WHERE job=? AND attempt=?',(expected['job'],expected['attempt'])).fetchone()
        if row: return 'CONFLICT' if row[0]!=expected['digest'] else 'RECORDED' if row[1]=='APPLIED' else 'UNKNOWN'
        d.execute('INSERT INTO reservations VALUES(?,?,?,?)',(expected['job'],expected['attempt'],expected['digest'],'PENDING'))
    if cut=='reserved': os._exit(71)
    result=prev.apply(a,proof,expected,lambda:19,('A',0))
    if cut=='effect': os._exit(72)
    if result=='APPLIED':
        with closing(sqlite3.connect(w)) as d,d:
            d.execute("UPDATE reservations SET state='APPLIED' WHERE job=? AND attempt=?",(expected['job'],expected['attempt']))
    return result

def inputs(): return old.grant(),dict(job='x',attempt=2,digest=old.DIG)
class Tests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.a=t.name+'/a'; self.w=t.name+'/w'; self.b=t.name+'/b'; prev.init(self.a,'A'); witness_init(self.w); shutil.copyfile(self.a,self.b)
    def run_it(self): return run(self.w,self.a,*inputs())
    def count(self):
        with closing(sqlite3.connect(self.a)) as d: return d.execute('SELECT count(*) FROM effects').fetchone()[0]
    def crash(self,cut,code):
        p=subprocess.run([sys.executable,__file__,self.w,self.a,cut],timeout=10); self.assertEqual(p.returncode,code)
    def test_normal(self):
        self.assertEqual(self.run_it(),'APPLIED'); self.assertEqual(self.run_it(),'RECORDED'); self.assertEqual(self.count(),1)
    def test_crash_before_effect(self):
        self.crash('reserved',71); self.assertEqual(self.count(),0); self.assertEqual(self.run_it(),'UNKNOWN')
    def test_crash_after_effect(self):
        self.crash('effect',72); self.assertEqual(self.count(),1); self.assertEqual(self.run_it(),'UNKNOWN')
    def test_effect_rollback(self):
        self.assertEqual(self.run_it(),'APPLIED'); shutil.copyfile(self.b,self.a); self.assertEqual(self.run_it(),'RECORDED'); self.assertEqual(self.count(),0)
    def test_both_rollback_negative(self):
        b=self.w+'.bak'; shutil.copyfile(self.w,b); self.assertEqual(self.run_it(),'APPLIED'); shutil.copyfile(self.b,self.a); shutil.copyfile(b,self.w); self.assertEqual(self.run_it(),'APPLIED')
if __name__=='__main__':
    if len(sys.argv)==4: run(sys.argv[1],sys.argv[2],*inputs(),cut=sys.argv[3])
    else: unittest.main()
