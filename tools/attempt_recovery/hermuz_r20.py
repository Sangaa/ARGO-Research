"""Receiver-side authorization/effect linearization, local SQLite model."""
import sqlite3,tempfile,unittest,hmac,threading
from contextlib import closing
from concurrent.futures import ThreadPoolExecutor
import hermuz_r18 as old
import hermuz_r19 as prev

def init(p):
    with closing(sqlite3.connect(p)) as d,d:
        d.executescript('CREATE TABLE revoked(nonce TEXT PRIMARY KEY); CREATE TABLE effects(job TEXT, attempt INTEGER, digest TEXT, nonce TEXT UNIQUE, PRIMARY KEY(job,attempt));')

def revoke(p,nonce):
    with closing(sqlite3.connect(p,timeout=10)) as d,d:
        d.execute('BEGIN IMMEDIATE'); d.execute('INSERT OR IGNORE INTO revoked VALUES(?)',(nonce,))

def apply(p,proof,expected,clock):
    try:
        b,t=proof
        if set(b)!= {'job','attempt','digest','nonce','expires'} or type(b['attempt']) is not int or type(b['expires']) is not int or not isinstance(b['nonce'],str) or not b['nonce'] or any(b[k]!=expected[k] for k in ('job','attempt','digest')) or not hmac.compare_digest(old.sign(old.AK,b),t): return 'REJECTED'
    except (TypeError,ValueError,KeyError): return 'REJECTED'
    with closing(sqlite3.connect(p,timeout=10)) as d,d:
        d.execute('BEGIN IMMEDIATE')
        row=d.execute('SELECT digest,nonce FROM effects WHERE job=? AND attempt=?',(b['job'],b['attempt'])).fetchone()
        if row: return 'EXISTING' if row==(b['digest'],b['nonce']) else 'CONFLICT'
        if clock()>=b['expires'] or d.execute('SELECT 1 FROM revoked WHERE nonce=?',(b['nonce'],)).fetchone(): return 'REJECTED'
        try: d.execute('INSERT INTO effects VALUES(?,?,?,?)',(b['job'],b['attempt'],b['digest'],b['nonce']))
        except sqlite3.IntegrityError: return 'REJECTED'
        return 'APPLIED'

class Tests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.p=t.name+'/receiver'; self.local=t.name+'/local'; init(self.p); self.proof=old.grant(); self.expected=dict(job='x',attempt=2,digest=old.DIG)
    def apply(self,now=19): return apply(self.p,self.proof,self.expected,lambda:now)
    def count(self):
        with closing(sqlite3.connect(self.p)) as d: return d.execute('SELECT count(*) FROM effects').fetchone()[0]
    def test_gap(self):
        prev.init(self.local); old.transition(self.local,'reconcile',old.absent()); prev.ready(self.local,self.proof,15); self.assertEqual(prev.dispatch(self.local,lambda:19),'UNKNOWN'); prev.revoke(self.local,'n1'); revoke(self.p,'n1'); self.assertEqual(self.apply(),'REJECTED'); self.assertEqual(self.count(),0)
    def test_expiry(self): self.assertEqual(self.apply(20),'REJECTED'); self.assertEqual(self.count(),0)
    def test_effect_first(self):
        self.assertEqual(self.apply(),'APPLIED'); revoke(self.p,'n1'); self.assertEqual(self.apply(21),'EXISTING'); self.assertEqual(self.count(),1)
    def test_binding(self):
        self.expected['attempt']=3; self.assertEqual(self.apply(),'REJECTED')
    def test_race(self):
        for i in range(20):
            p=self.p+str(i); init(p); barrier=threading.Barrier(2)
            def a(): barrier.wait(); return apply(p,self.proof,self.expected,lambda:19)
            def r(): barrier.wait(); revoke(p,'n1')
            with ThreadPoolExecutor(2) as pool:
                x=pool.submit(a); y=pool.submit(r); result=x.result(); y.result()
            with closing(sqlite3.connect(p)) as d: n=d.execute('SELECT count(*) FROM effects').fetchone()[0]
            self.assertEqual(n,int(result=='APPLIED')); self.assertEqual(apply(p,self.proof,self.expected,lambda:19),'EXISTING' if n else 'REJECTED')
    def test_duplicate(self):
        with ThreadPoolExecutor(8) as pool: out=list(pool.map(lambda _:self.apply(),range(32)))
        self.assertEqual(out.count('APPLIED'),1); self.assertEqual(out.count('EXISTING'),31); self.assertEqual(self.count(),1)
if __name__=='__main__': unittest.main(verbosity=2)
