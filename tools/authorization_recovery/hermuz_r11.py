"""Experimental atomic local authorization reservation, not exactly-once external effects."""
import sqlite3, tempfile, unittest, concurrent.futures, threading
from pathlib import Path
from contextlib import closing
from hermuz_r10 import gate, sign, FIELDS

def initialize(path):
    with closing(sqlite3.connect(path)) as db, db:
        db.execute('CREATE TABLE IF NOT EXISTS consumed (authority TEXT NOT NULL, nonce TEXT NOT NULL, PRIMARY KEY(authority,nonce))')

def reserve(path, authority, claim, tag, expected, key, now, revoked):
    # Authority and key must be supplied by trusted configuration, not the caller.
    result=gate(claim,tag,expected,key,now,revoked)
    if result!='ELIGIBLE': return result
    try:
        with closing(sqlite3.connect(path, timeout=10)) as db, db:
            cur=db.execute('INSERT INTO consumed VALUES (?,?) ON CONFLICT(authority,nonce) DO NOTHING',(authority,claim['nonce']))
            result='RESERVED' if cur.rowcount==1 else 'REPLAY'
        return result # only after commit
    except sqlite3.Error:
        return 'UNAVAILABLE'

class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'ledger.db'; initialize(self.path)
        self.key=b'fixture'; self.e=dict(zip(FIELDS,['A','B','rev','review','digest'])); self.c=dict(self.e,issued=10,expires=20,nonce='n')
    def run_gate(self,c=None,tag=None,now=15,authority='issuer',revoked=()):
        c=self.c if c is None else c
        return reserve(self.path,authority,c,sign(c,self.key) if tag is None else tag,self.e,self.key,now,revoked)
    def test_concurrent(self):
        for i in range(20):
            c=dict(self.c,nonce=str(i)); barrier=threading.Barrier(8)
            def worker(_):
                barrier.wait(); return self.run_gate(c)
            with concurrent.futures.ThreadPoolExecutor(8) as pool: results=list(pool.map(worker,range(8)))
            self.assertEqual(sorted(results),['REPLAY']*7+['RESERVED'])
    def test_restart(self):
        self.assertEqual(self.run_gate(),'RESERVED'); initialize(self.path); self.assertEqual(self.run_gate(),'REPLAY')
    def test_invalid_does_not_consume(self):
        self.assertEqual(self.run_gate(tag='bad'),'UNAUTHENTICATED'); self.assertEqual(self.run_gate(now=20),'STALE'); self.assertEqual(self.run_gate(revoked={'n'}),'REVOKED'); self.assertEqual(self.run_gate(),'RESERVED')
    def test_distinct_nonce(self):
        self.assertEqual(self.run_gate(),'RESERVED'); self.assertEqual(self.run_gate(dict(self.c,nonce='other')),'RESERVED')
    def test_unavailable(self):
        self.path=Path(self.tmp.name)/'missing'/'ledger.db'; self.assertEqual(self.run_gate(),'UNAVAILABLE')
    def test_rollback(self):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute('INSERT INTO consumed VALUES (?,?)',('issuer','n')); db.rollback()
        self.assertEqual(self.run_gate(),'RESERVED')
if __name__=='__main__': unittest.main(verbosity=2)
