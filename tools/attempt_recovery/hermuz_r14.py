"""Local atomic authorization + durable intent; no external dispatch."""
import sqlite3, unittest, tempfile, os, sys, subprocess, hashlib
from contextlib import closing
from hermuz_r10 import gate, sign, encode, FIELDS
KEY=b'fixture-only'
EXPECTED=dict(zip(FIELDS,['repoA','repoB','head1','review','sha256:abc']))
CLAIM=dict(EXPECTED,issued=10,expires=20,nonce='n1')
def init(path):
    with closing(sqlite3.connect(path)) as d,d:
        d.execute('CREATE TABLE intent(nonce TEXT PRIMARY KEY, claim BLOB NOT NULL)')
        d.execute('CREATE TABLE revoked(nonce TEXT PRIMARY KEY)')
def admit(path,claim,tag,expected,key,now,crash=''):
    with closing(sqlite3.connect(path,timeout=10)) as d:
        d.execute('BEGIN IMMEDIATE')
        revoked={r[0] for r in d.execute('SELECT nonce FROM revoked')}
        verdict=gate(claim,tag,expected,key,now,revoked)
        if verdict!='ELIGIBLE': return verdict
        raw=encode(claim)
        old=d.execute('SELECT claim FROM intent WHERE nonce=?',(claim['nonce'],)).fetchone()
        if old: return 'EXISTING' if old[0]==raw else 'CONFLICT'
        d.execute('INSERT INTO intent VALUES (?,?)',(claim['nonce'],raw))
        if crash=='before_commit': os._exit(77)
        d.commit()
        if crash=='after_commit': os._exit(77)
        return 'ADMITTED'
class Tests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.p=t.name+'/db'; init(self.p)
    def call(self,c=CLAIM,now=15,tag=None): return admit(self.p,c,sign(c,KEY) if tag is None else tag,EXPECTED,KEY,now)
    def count(self):
        with closing(sqlite3.connect(self.p)) as d: return d.execute('SELECT count(*) FROM intent').fetchone()[0]
    def child(self,stage=''): return [sys.executable,__file__,'worker',self.p,stage]
    def test_before_commit(self):
        self.assertEqual(subprocess.run(self.child('before_commit')).returncode,77); self.assertEqual(self.count(),0); self.assertEqual(self.call(),'ADMITTED')
    def test_after_commit(self):
        self.assertEqual(subprocess.run(self.child('after_commit')).returncode,77); self.assertEqual(self.count(),1); self.assertEqual(self.call(),'EXISTING')
    def test_race(self):
        ps=[subprocess.Popen(self.child(),stdout=subprocess.PIPE,text=True) for _ in range(8)]
        out=[p.communicate()[0].strip() for p in ps]; self.assertTrue(all(p.returncode==0 for p in ps)); self.assertEqual(sorted(out),['ADMITTED']+['EXISTING']*7); self.assertEqual(self.count(),1)
    def test_invalid(self):
        self.assertEqual(self.call(tag='bad'),'UNAUTHENTICATED'); self.assertEqual(self.call(now=20),'STALE'); self.assertEqual(self.count(),0)
    def test_revoked(self):
        with closing(sqlite3.connect(self.p)) as d,d: d.execute('INSERT INTO revoked VALUES (?)',('n1',))
        self.assertEqual(self.call(),'REVOKED'); self.assertEqual(self.count(),0)
    def test_conflict(self):
        self.assertEqual(self.call(),'ADMITTED'); self.assertEqual(self.call(dict(CLAIM,expires=21)),'CONFLICT'); self.assertEqual(self.count(),1)
    def test_expired_retry(self):
        self.assertEqual(self.call(),'ADMITTED'); self.assertEqual(self.call(now=20),'STALE'); self.assertEqual(self.count(),1)
if __name__=='__main__':
    if len(sys.argv)>1: print(admit(sys.argv[2],CLAIM,sign(CLAIM,KEY),EXPECTED,KEY,15,sys.argv[3]))
    else: unittest.main(verbosity=2)
