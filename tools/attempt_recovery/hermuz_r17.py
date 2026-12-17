"""Authenticated terminal receipts and atomic retry admission. Local prototype."""
import hashlib,hmac,json,sqlite3,tempfile,unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing

def canonical(x): return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def sign(key,body): return hmac.new(key,canonical(body),hashlib.sha256).hexdigest()
def receipt(key,issuer,job,attempt,payload,outcome):
    b=dict(issuer=issuer,job=job,attempt=attempt,digest=hashlib.sha256(payload).hexdigest(),outcome=outcome)
    return b,sign(key,b)
def verify(keys,expected,r):
    try:
        b,s=r
        if set(b)!=set(expected)|{'outcome'} or any(type(b[k]) is not type(v) or b[k]!=v for k,v in expected.items()): return 'UNKNOWN'
        if not hmac.compare_digest(sign(keys[b['issuer']],b),s): return 'UNKNOWN'
        return {'APPLIED':'DONE','FENCED_ABSENT':'RETRY_CANDIDATE'}.get(b['outcome'],'UNKNOWN')
    except (TypeError,ValueError,KeyError,AttributeError): return 'UNKNOWN'
def advance(path,keys,expected,r):
    if verify(keys,expected,r)!='RETRY_CANDIDATE': return 'REJECTED'
    with closing(sqlite3.connect(path,timeout=5)) as d,d:
        d.execute('BEGIN IMMEDIATE')
        n=d.execute('UPDATE jobs SET attempt=attempt+1 WHERE job=? AND attempt=? AND digest=? AND issuer=? AND state=\'UNKNOWN\'',(expected['job'],expected['attempt'],expected['digest'],expected['issuer'])).rowcount
        return 'CANDIDATE_RECORDED' if n else 'STALE'
class Tests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.p=t.name+'/db'; self.key=b'test-only'; self.keys={'receiver':self.key}; self.r=receipt(self.key,'receiver','x',1,b'payload','FENCED_ABSENT'); self.e={k:v for k,v in self.r[0].items() if k!='outcome'}
        with closing(sqlite3.connect(self.p)) as d,d:
            d.execute('CREATE TABLE jobs(job TEXT PRIMARY KEY,attempt INTEGER,digest TEXT,issuer TEXT,state TEXT)'); d.execute('INSERT INTO jobs VALUES(?,?,?,?,?)',('x',1,self.e['digest'],'receiver','UNKNOWN'))
    def test_valid(self): self.assertEqual(verify(self.keys,self.e,self.r),'RETRY_CANDIDATE')
    def test_tamper(self):
        for k,v in [('issuer','other'),('job','y'),('attempt',2),('digest','bad'),('outcome','APPLIED')]:
            b=dict(self.r[0]); b[k]=v; self.assertEqual(verify(self.keys,self.e,(b,self.r[1])),'UNKNOWN')
    def test_signed_wrong_context(self):
        for issuer,job,a,p in [('other','x',1,b'payload'),('receiver','y',1,b'payload'),('receiver','x',2,b'payload'),('receiver','x',1,b'other')]: self.assertEqual(verify(self.keys,self.e,receipt(self.key,issuer,job,a,p,'FENCED_ABSENT')),'UNKNOWN')
    def test_applied(self): self.assertEqual(advance(self.p,self.keys,self.e,receipt(self.key,'receiver','x',1,b'payload','APPLIED')),'REJECTED')
    def test_race(self):
        with ThreadPoolExecutor(8) as pool: results=list(pool.map(lambda _:advance(self.p,self.keys,self.e,self.r),range(32)))
        self.assertEqual(results.count('CANDIDATE_RECORDED'),1); self.assertEqual(results.count('STALE'),31)
        with closing(sqlite3.connect(self.p)) as d: self.assertEqual(d.execute('SELECT attempt FROM jobs').fetchone(),(2,))
    def test_malformed(self):
        for r in [None,(),({},None),([],1),({'outcome':[]},'x')]: self.assertEqual(verify(self.keys,self.e,r),'UNKNOWN')
if __name__=='__main__': unittest.main(verbosity=2)
