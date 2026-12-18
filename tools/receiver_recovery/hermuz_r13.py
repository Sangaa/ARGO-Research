"""Experimental external-effect recovery: durable intent + receiver deduplication."""
import sqlite3, tempfile, unittest, subprocess, sys, os
from contextlib import closing
from pathlib import Path

def init(local,remote):
    with closing(sqlite3.connect(local)) as d,d:
        d.execute('CREATE TABLE jobs(id TEXT PRIMARY KEY, payload INTEGER NOT NULL, done INTEGER NOT NULL DEFAULT 0)')
    with closing(sqlite3.connect(remote)) as d,d:
        d.execute('CREATE TABLE receipts(id TEXT PRIMARY KEY, payload INTEGER NOT NULL)')
        d.execute('CREATE TABLE counter(v INTEGER NOT NULL)'); d.execute('INSERT INTO counter VALUES(0)')

def enqueue(local,k,p):
    with closing(sqlite3.connect(local)) as d,d:
        d.execute('INSERT INTO jobs(id,payload) VALUES (?,?) ON CONFLICT(id) DO NOTHING',(k,p))
        if d.execute('SELECT payload FROM jobs WHERE id=?',(k,)).fetchone()!=(p,): raise ValueError('identity conflict')

def receiver(remote,k,p,dedup=True):
    with closing(sqlite3.connect(remote,timeout=10)) as d:
        d.execute('BEGIN IMMEDIATE')
        row=d.execute('SELECT payload FROM receipts WHERE id=?',(k,)).fetchone()
        if row is not None and row!=(p,): raise ValueError('receiver identity conflict')
        if row is None: d.execute('INSERT INTO receipts VALUES (?,?)',(k,p))
        if row is None or not dedup: d.execute('UPDATE counter SET v=v+?',(p,))
        d.commit()

def run(local,remote,k,stage='',dedup=True):
    with closing(sqlite3.connect(local)) as d:
        row=d.execute('SELECT payload,done FROM jobs WHERE id=?',(k,)).fetchone()
    if row is None: return 'MISSING'
    if row[1]: return 'DONE'
    if stage=='before': os._exit(77)
    receiver(remote,k,row[0],dedup)
    if stage=='lost_reply': os._exit(77)
    with closing(sqlite3.connect(local)) as d,d: d.execute('UPDATE jobs SET done=1 WHERE id=?',(k,))
    if stage=='after_ack': os._exit(77)
    return 'ACK'

class Tests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.l=Path(t.name)/'local'; self.r=Path(t.name)/'remote'; init(self.l,self.r)
    def count(self):
        with closing(sqlite3.connect(self.r)) as d: return d.execute('SELECT v FROM counter').fetchone()[0]
    def child(self,k,stage,dedup=True): return subprocess.run([sys.executable,__file__,'worker',str(self.l),str(self.r),k,stage,str(int(dedup))],capture_output=True)
    def test_crashes(self):
        for i,stage in enumerate(('before','lost_reply','after_ack')):
            k=str(i); enqueue(self.l,k,7); self.assertEqual(self.child(k,stage).returncode,77)
            self.assertEqual(self.count(),7*(i+(stage!='before')))
            run(self.l,self.r,k); self.assertEqual(run(self.l,self.r,k),'DONE'); self.assertEqual(self.count(),7*(i+1))
    def test_negative_control(self):
        enqueue(self.l,'x',7); self.assertEqual(self.child('x','lost_reply',False).returncode,77); run(self.l,self.r,'x',dedup=False); self.assertEqual(self.count(),14)
    def test_race(self):
        enqueue(self.l,'x',5); ps=[subprocess.Popen([sys.executable,__file__,'worker',str(self.l),str(self.r),'x','','1'],stdout=subprocess.PIPE) for _ in range(8)]
        for p in ps: p.communicate(); self.assertEqual(p.returncode,0)
        self.assertEqual(self.count(),5)
    def test_conflict(self):
        enqueue(self.l,'x',5); receiver(self.r,'x',6)
        with self.assertRaises(ValueError): run(self.l,self.r,'x')
        self.assertEqual(self.count(),6)
        with closing(sqlite3.connect(self.l)) as d: self.assertEqual(d.execute('SELECT done FROM jobs').fetchone(),(0,))
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='worker': print(run(*sys.argv[2:6],dedup=sys.argv[6]=='1'))
    else: unittest.main(verbosity=2)
