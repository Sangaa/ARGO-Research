"""Recovery prototype: durable intent in trusted witness before log commit.
All writers must use this protocol. Full audit, not a scalable checkpoint proof.
"""
import sqlite3, os, sys, unittest, tempfile, subprocess
from contextlib import closing
from hermuz_r30 import digest, ZERO, init

def setup(p,w):
    init(p,w)
    with closing(sqlite3.connect(w)) as a,a:
        a.execute('CREATE TABLE intent(n INTEGER, event TEXT, hash TEXT)')

def scan(d):
    n,h=0,ZERO
    for i,e,v in d.execute('SELECT * FROM events ORDER BY n'):
        if i!=n+1 or digest(i,h,e)!=v: return None
        n,h=i,v
    return n,h

def operate(p,w,event=None,crash=None):
    # Serialize across both commits using a separate OS lock (local POSIX only).
    import fcntl
    with open(w+'.lock','a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        with closing(sqlite3.connect(w)) as a,closing(sqlite3.connect(p)) as d:
            n,h=a.execute('SELECT * FROM anchor').fetchone()
            pending=a.execute('SELECT * FROM intent').fetchall()
            tip=scan(d)
            if len(pending)>1: return 'UNKNOWN'
            if pending:
                i,e,v=pending[0]
                if i!=n+1 or digest(i,h,e)!=v: return 'UNKNOWN'
                if tip==(n,h):
                    with d: d.execute('INSERT INTO events VALUES(?,?,?)',(i,e,v))
                elif tip!=(i,v): return 'UNKNOWN'
                with a:
                    a.execute('UPDATE anchor SET n=?,hash=?',(i,v)); a.execute('DELETE FROM intent')
                return 'RECOVERED' # never silently consume a new request
            if tip!=(n,h): return 'UNKNOWN'
            if event is None: return 'CLEAN'
            v=digest(n+1,h,event)
            with a: a.execute('INSERT INTO intent VALUES(?,?,?)',(n+1,event,v))
            if crash=='intent': os._exit(74)
            with d: d.execute('INSERT INTO events VALUES(?,?,?)',(n+1,event,v))
            if crash=='log': os._exit(75)
            with a:
                a.execute('UPDATE anchor SET n=?,hash=?',(n+1,v)); a.execute('DELETE FROM intent')
            return 'APPENDED'

class Tests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.p=t.name+'/p'; self.w=t.name+'/w'; setup(self.p,self.w)
    def crash(self,stage,code):
        self.assertEqual(subprocess.run([sys.executable,__file__,stage,self.p,self.w]).returncode,code)
    def count(self):
        with closing(sqlite3.connect(self.p)) as d: return d.execute('SELECT count(*) FROM events').fetchone()[0]
    def test_intent_crash(self):
        self.crash('intent',74); self.assertEqual(self.count(),0); self.assertEqual(operate(self.p,self.w),'RECOVERED'); self.assertEqual(self.count(),1); self.assertEqual(operate(self.p,self.w),'CLEAN')
    def test_log_crash(self):
        self.crash('log',75); self.assertEqual(self.count(),1); self.assertEqual(operate(self.p,self.w),'RECOVERED'); self.assertEqual(self.count(),1)
    def test_unwitnessed_suffix(self):
        with closing(sqlite3.connect(self.p)) as d,d: d.execute('INSERT INTO events VALUES(1,?,?)',('fake',digest(1,ZERO,'fake')))
        self.assertEqual(operate(self.p,self.w),'UNKNOWN')
    def test_old_tamper(self):
        operate(self.p,self.w,'one'); operate(self.p,self.w,'two')
        with closing(sqlite3.connect(self.p)) as d,d: d.execute("UPDATE events SET event='fake' WHERE n=1")
        self.assertEqual(operate(self.p,self.w,'three'),'UNKNOWN')
    def test_new_request_not_consumed(self):
        self.crash('intent',74); self.assertEqual(operate(self.p,self.w,'new'),'RECOVERED'); self.assertEqual(self.count(),1); self.assertEqual(operate(self.p,self.w,'new'),'APPENDED'); self.assertEqual(self.count(),2)
    def test_concurrent(self):
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(8) as pool: self.assertEqual(list(pool.map(lambda i:operate(self.p,self.w,str(i)),range(32))),['APPENDED']*32)
        self.assertEqual(self.count(),32); self.assertEqual(operate(self.p,self.w),'CLEAN')
if __name__=='__main__':
    if len(sys.argv)>1: operate(sys.argv[2],sys.argv[3],'original',sys.argv[1])
    else: unittest.main()
