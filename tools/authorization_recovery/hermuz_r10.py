import hashlib,hmac,json,unittest,itertools
FIELDS=('source','target','revision','scope','evidence')
def encode(x): return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()
def sign(claim,key): return hmac.digest(key,encode(claim),'sha256').hex()
def gate(claim,tag,expected,key,now,revoked):
    if type(claim) is not dict or set(claim)!=set(FIELDS)|{'issued','expires','nonce'}: return 'INVALID'
    if any(type(claim[k]) is not str or not claim[k] for k in (*FIELDS,'nonce')): return 'INVALID'
    if any(type(claim[k]) is not int for k in ('issued','expires')) or claim['issued']>=claim['expires']: return 'INVALID'
    if type(tag) is not str or not hmac.compare_digest(sign(claim,key),tag): return 'UNAUTHENTICATED'
    if any(claim[k]!=expected[k] for k in FIELDS): return 'MISMATCH'
    if not claim['issued']<=now<claim['expires']: return 'STALE'
    if claim['nonce'] in revoked: return 'REVOKED'
    return 'ELIGIBLE'
class Tests(unittest.TestCase):
 def setUp(self):
    self.key=b'fixture-only'; self.e=dict(zip(FIELDS,['repoA','repoB','head1','review','sha256:abc'])); self.c=dict(self.e,issued=10,expires=20,nonce='n1')
 def check(self,c=None,tag=None,now=15,revoked=()):
    c=self.c if c is None else c; return gate(c,sign(c,self.key) if tag is None else tag,self.e,self.key,now,revoked)
 def test_valid(self): self.assertEqual(self.check(),'ELIGIBLE')
 def test_tamper(self):
    tag=sign(self.c,self.key)
    for k in (*FIELDS,'nonce'):
      with self.subTest(k=k): self.assertEqual(self.check(dict(self.c,**{k:'changed'}),tag),'UNAUTHENTICATED')
 def test_signed_wrong_context(self):
    for k in FIELDS:
      with self.subTest(k=k): self.assertEqual(self.check(dict(self.c,**{k:'changed'})),'MISMATCH')
 def test_time(self):
    for t,s in [(9,'STALE'),(10,'ELIGIBLE'),(19,'ELIGIBLE'),(20,'STALE')]: self.assertEqual(self.check(now=t),s)
 def test_revocation(self): self.assertEqual(self.check(revoked={'n1'}),'REVOKED')
 def test_wrong_key(self): self.assertEqual(self.check(tag=sign(self.c,b'other')),'UNAUTHENTICATED')
 def test_malformed(self):
    for k in self.c:
      c=dict(self.c); del c[k]; self.assertEqual(self.check(c),'INVALID')
    for c in [dict(self.c,issued=True),dict(self.c,expires=10),dict(self.c,extra=1),dict(self.c,scope='')]: self.assertEqual(self.check(c),'INVALID')
 def test_order(self): self.assertEqual(self.check(dict(reversed(list(self.c.items()))),sign(self.c,self.key)),'ELIGIBLE')
if __name__=='__main__': unittest.main(verbosity=2)
