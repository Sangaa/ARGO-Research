"""Local lifecycle prototype; authenticated receipts and attempt-specific grants."""
import sqlite3,tempfile,unittest,hashlib,os,sys,subprocess
from contextlib import closing
from concurrent.futures import ThreadPoolExecutor
from hermuz_r17 import verify,receipt,sign
import hmac
RK=b'receiver-fixture'; AK=b'authority-fixture'
DIG=hashlib.sha256(b'payload').hexdigest()
def init(p):
    with closing(sqlite3.connect(p)) as d,d:
        d.execute('CREATE TABLE job(id TEXT PRIMARY KEY, attempt INTEGER, state TEXT, digest TEXT)')
        d.execute('CREATE TABLE grants(nonce TEXT PRIMARY KEY)')
        d.execute('INSERT INTO job VALUES(?,?,?,?)',('x',1,'UNKNOWN',DIG))
def transition(p,action,proof=None,now=15,crash=''):
    with closing(sqlite3.connect(p,timeout=10)) as d,d:
        d.execute('BEGIN IMMEDIATE')
        a,s,digest=d.execute('SELECT attempt,state,digest FROM job WHERE id=?',('x',)).fetchone()
        if action=='reconcile' and s=='UNKNOWN':
            v=verify({'receiver':RK},dict(issuer='receiver',job='x',attempt=a,digest=digest),proof)
            if v=='DONE': target='DONE'
            elif v=='RETRY_CANDIDATE': a+=1; target='CANDIDATE'
            else: return 'REJECTED'
        elif action=='authorize' and s=='CANDIDATE':
            try:
                b,t=proof
                expected=dict(job='x',attempt=a,digest=digest,nonce=b['nonce'],expires=b['expires'])
                if b!=expected or type(b['attempt']) is not int or type(b['expires']) is not int or not isinstance(b['nonce'],str) or not b['nonce'] or now>=b['expires'] or not hmac.compare_digest(sign(AK,b),t): return 'REJECTED'
                d.execute('INSERT INTO grants VALUES(?)',(b['nonce'],))
            except (TypeError,ValueError,KeyError,sqlite3.IntegrityError): return 'REJECTED'
            target='READY'
        elif action=='dispatch' and s=='READY': target='UNKNOWN'
        else: return 'REJECTED'
        d.execute('UPDATE job SET attempt=?,state=? WHERE id=?',(a,target,'x'))
        if crash=='before': os._exit(77)
        d.commit()
        if crash=='after': os._exit(77)
        return target
def grant(a=2):
    b=dict(job='x',attempt=a,digest=DIG,nonce='n1',expires=20); return b,sign(AK,b)
def absent(a=1): return receipt(RK,'receiver','x',a,b'payload','FENCED_ABSENT')
class Tests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.p=t.name+'/db'; init(self.p)
    def call(self,*a,**kw): return transition(self.p,*a,**kw)
    def state(self):
        with closing(sqlite3.connect(self.p)) as d: return d.execute('SELECT attempt,state FROM job').fetchone(),d.execute('SELECT count(*) FROM grants').fetchone()[0]
    def test_lifecycle(self):
        self.assertEqual(self.call('reconcile',absent()),'CANDIDATE'); self.assertEqual(self.call('dispatch'),'REJECTED'); self.assertEqual(self.call('authorize',grant()),'READY'); self.assertEqual(self.call('dispatch'),'UNKNOWN'); self.assertEqual(self.call('dispatch'),'REJECTED'); self.assertEqual(self.call('reconcile',receipt(RK,'receiver','x',2,b'payload','APPLIED')),'DONE')
    def test_stale(self):
        self.call('reconcile',absent()); self.assertEqual(self.call('authorize',grant(1)),'REJECTED'); self.assertEqual(self.call('authorize',grant(),now=20),'REJECTED'); self.assertEqual(self.state(),((2,'CANDIDATE'),0))
    def test_race(self):
        self.call('reconcile',absent());
        with ThreadPoolExecutor(8) as pool: out=list(pool.map(lambda _:self.call('authorize',grant()),range(32)))
        self.assertEqual(out.count('READY'),1); self.assertEqual(self.state(),((2,'READY'),1))
    def test_crash(self):
        self.call('reconcile',absent())
        for stage,expected in [('before',((2,'CANDIDATE'),0)),('after',((2,'READY'),1))]:
            self.assertEqual(subprocess.run([sys.executable,__file__,self.p,stage]).returncode,77); self.assertEqual(self.state(),expected)
    def test_replay(self):
        self.call('reconcile',absent()); self.call('authorize',grant()); self.call('dispatch'); self.assertEqual(self.call('reconcile',absent()),'REJECTED'); self.call('reconcile',absent(2)); self.assertEqual(self.call('authorize',grant(3)),'REJECTED')
if __name__=='__main__':
    if len(sys.argv)>1: transition(sys.argv[1],'authorize',grant(),crash=sys.argv[2])
    else: unittest.main(verbosity=2)
