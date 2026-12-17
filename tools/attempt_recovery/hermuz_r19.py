"""R19: local dispatch admission, not an external execution guarantee."""
import sqlite3, tempfile, unittest, threading
from contextlib import closing
from concurrent.futures import ThreadPoolExecutor
import hermuz_r18 as old

def init(p):
    old.init(p)
    with closing(sqlite3.connect(p)) as d,d:
        d.execute('CREATE TABLE permit(nonce TEXT PRIMARY KEY, expires INTEGER NOT NULL, revoked INTEGER NOT NULL DEFAULT 0)')

def ready(p, proof, now):
    # Prototype uses a single job; reuse R18 verification but persist grant in same transaction.
    import hmac
    with closing(sqlite3.connect(p,timeout=10)) as d,d:
        d.execute('BEGIN IMMEDIATE')
        a,s,digest=d.execute('SELECT attempt,state,digest FROM job').fetchone()
        try:
            b,t=proof
            if s!='CANDIDATE' or b!=dict(job='x',attempt=a,digest=digest,nonce=b['nonce'],expires=b['expires']) or type(b['attempt']) is not int or type(b['expires']) is not int or not isinstance(b['nonce'],str) or not b['nonce'] or now>=b['expires'] or not hmac.compare_digest(old.sign(old.AK,b),t): return 'REJECTED'
            d.execute('INSERT INTO grants VALUES(?)',(b['nonce'],))
            d.execute('INSERT INTO permit VALUES(?,?,0)',(b['nonce'],b['expires']))
            d.execute('UPDATE job SET state="READY"')
        except (TypeError,ValueError,KeyError,sqlite3.IntegrityError):
            d.rollback(); return 'REJECTED'
        return 'READY'

def revoke(p,nonce):
    with closing(sqlite3.connect(p,timeout=10)) as d,d:
        d.execute('BEGIN IMMEDIATE')
        return d.execute('UPDATE permit SET revoked=1 WHERE nonce=?',(nonce,)).rowcount

def dispatch(p,clock):
    with closing(sqlite3.connect(p,timeout=10)) as d,d:
        d.execute('BEGIN IMMEDIATE')
        if d.execute('SELECT state FROM job').fetchone()[0]!='READY': return 'REJECTED'
        # Single-job prototype: latest admitted permit is current.
        expires,revoked=d.execute('SELECT expires,revoked FROM permit ORDER BY rowid DESC LIMIT 1').fetchone()
        if revoked or clock()>=expires:
            d.execute('UPDATE job SET state="CANDIDATE"'); return 'REJECTED'
        d.execute('UPDATE job SET state="UNKNOWN"'); return 'UNKNOWN'

class Tests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.p=t.name+'/db'; init(self.p); old.transition(self.p,'reconcile',old.absent())
    def test_old_counterexample(self):
        self.assertEqual(old.transition(self.p,'authorize',old.grant()),'READY'); self.assertEqual(old.transition(self.p,'dispatch',now=20),'UNKNOWN')
    def test_expiry(self):
        self.assertEqual(ready(self.p,old.grant(),15),'READY'); self.assertEqual(dispatch(self.p,lambda:20),'REJECTED'); self.assertEqual(ready(self.p,old.grant(),15),'REJECTED')
    def test_revocation(self):
        ready(self.p,old.grant(),15); self.assertEqual(revoke(self.p,'n1'),1); self.assertEqual(dispatch(self.p,lambda:19),'REJECTED')
    def test_concurrent(self):
        ready(self.p,old.grant(),15)
        with ThreadPoolExecutor(8) as pool: out=list(pool.map(lambda _:dispatch(self.p,lambda:19),range(32)))
        self.assertEqual(out.count('UNKNOWN'),1); self.assertEqual(out.count('REJECTED'),31)
    def test_valid(self):
        ready(self.p,old.grant(),15); self.assertEqual(dispatch(self.p,lambda:19),'UNKNOWN')
if __name__=='__main__': unittest.main(verbosity=2)
