"""Append-only reference experiment; trusted anchor, no direct writers.
The event log is authoritative; no external effects are performed.
"""
import sqlite3, hashlib, json, os, tempfile, unittest, subprocess, sys, shutil
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
ZERO='0'*64
def digest(n,old,event):
    return hashlib.sha256(json.dumps([n,old,event],separators=(',',':')).encode()).hexdigest()
def init(p,w):
    with closing(sqlite3.connect(p)) as d,d:
        d.execute('CREATE TABLE events(n INTEGER PRIMARY KEY, event TEXT, hash TEXT)')
    with closing(sqlite3.connect(w)) as d,d:
        d.execute('CREATE TABLE anchor(n INTEGER, hash TEXT)'); d.execute('INSERT INTO anchor VALUES(0,?)',(ZERO,))
def append(p,w,event,crash=False):
    with closing(sqlite3.connect(w)) as a,a:
        a.execute('BEGIN IMMEDIATE'); n,h=a.execute('SELECT * FROM anchor').fetchone()
        with closing(sqlite3.connect(p)) as d,d:
            d.execute('BEGIN IMMEDIATE'); tip=d.execute('SELECT n,hash FROM events ORDER BY n DESC LIMIT 1').fetchone() or (0,ZERO)
            if tip!=(n,h): return 'UNKNOWN'
            new=digest(n+1,h,event); d.execute('INSERT INTO events VALUES(?,?,?)',(n+1,event,new))
        if crash: os._exit(73)
        a.execute('UPDATE anchor SET n=?,hash=?',(n+1,new)); return 'APPENDED'
def audit(p,w):
    with closing(sqlite3.connect(w)) as a,closing(sqlite3.connect(p)) as d:
        a.execute('BEGIN IMMEDIATE'); target=a.execute('SELECT * FROM anchor').fetchone(); n,h=0,ZERO
        for i,e,v in d.execute('SELECT * FROM events ORDER BY n'):
            if i!=n+1 or digest(i,h,e)!=v: return False
            n,h=i,v
        return (n,h)==target
class Tests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.p=t.name+'/log'; self.w=t.name+'/anchor'; init(self.p,self.w)
    def test_concurrent(self):
        with ThreadPoolExecutor(8) as pool: self.assertEqual(list(pool.map(lambda i:append(self.p,self.w,str(i)),range(64))),['APPENDED']*64)
        self.assertTrue(audit(self.p,self.w))
    def test_crash(self):
        r=subprocess.run([sys.executable,__file__,'crash',self.p,self.w]); self.assertEqual(r.returncode,73); self.assertEqual(append(self.p,self.w,'next'),'UNKNOWN'); self.assertFalse(audit(self.p,self.w))
    def test_rollback(self):
        shutil.copyfile(self.p,self.p+'.bak'); append(self.p,self.w,'one'); shutil.copyfile(self.p+'.bak',self.p); self.assertEqual(append(self.p,self.w,'two'),'UNKNOWN')
    def test_old_row_tamper_negative(self):
        append(self.p,self.w,'one'); append(self.p,self.w,'two')
        with closing(sqlite3.connect(self.p)) as d,d: d.execute("UPDATE events SET event='changed' WHERE n=1")
        self.assertEqual(append(self.p,self.w,'three'),'APPENDED'); self.assertFalse(audit(self.p,self.w))
    def test_double_rollback_negative(self):
        for p in (self.p,self.w): shutil.copyfile(p,p+'.bak')
        append(self.p,self.w,'one')
        for p in (self.p,self.w): shutil.copyfile(p+'.bak',p)
        self.assertTrue(audit(self.p,self.w)); self.assertEqual(append(self.p,self.w,'one'),'APPENDED')
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='crash': append(sys.argv[2],sys.argv[3],'crash',True)
    else: unittest.main()
