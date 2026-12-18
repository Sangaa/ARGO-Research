"""Rollback detection with independent trusted generation witness; local model."""
import sqlite3, tempfile, unittest, shutil, hmac
from contextlib import closing
import hermuz_r18 as old
import hermuz_r20 as r20
import hermuz_r21 as prev

def init(p, identity):
    r20.init(p)
    with closing(sqlite3.connect(p)) as d,d:
        d.execute('CREATE TABLE identity(id TEXT, generation INTEGER)')
        d.execute('INSERT INTO identity VALUES(?,0)',(identity,))

def revoke(p, nonce):
    with closing(sqlite3.connect(p)) as d,d:
        d.execute('BEGIN IMMEDIATE')
        d.execute('INSERT OR IGNORE INTO revoked VALUES(?)',(nonce,))
        d.execute('UPDATE identity SET generation=generation+1')
        return d.execute('SELECT generation FROM identity').fetchone()[0]

def apply(p, proof, expected, clock, witness):
    # Witness is trusted, current and stable for this operation by assumption.
    if witness is None: return 'UNKNOWN'
    try:
        b,t=proof
        if set(b)!= {'job','attempt','digest','nonce','expires'} or type(b['attempt']) is not int or type(b['expires']) is not int or not isinstance(b['nonce'],str) or not b['nonce'] or any(b[k]!=expected[k] for k in ('job','attempt','digest')) or not hmac.compare_digest(old.sign(old.AK,b),t): return 'REJECTED'
        with closing(sqlite3.connect('file:'+p+'?mode=rw',uri=True)) as d,d:
            d.execute('BEGIN IMMEDIATE')
            if d.execute('SELECT id,generation FROM identity').fetchall()!=[witness]: return 'UNKNOWN'
            row=d.execute('SELECT digest,nonce FROM effects WHERE job=? AND attempt=?',(b['job'],b['attempt'])).fetchone()
            if row: return 'EXISTING' if row==(b['digest'],b['nonce']) else 'CONFLICT'
            if clock()>=b['expires'] or d.execute('SELECT 1 FROM revoked WHERE nonce=?',(b['nonce'],)).fetchone(): return 'REJECTED'
            d.execute('INSERT INTO effects VALUES(?,?,?,?)',(b['job'],b['attempt'],b['digest'],b['nonce']))
            return 'APPLIED'
    except (sqlite3.Error,TypeError,ValueError,KeyError): return 'UNKNOWN'

class Tests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.p=t.name+'/a'; self.b=t.name+'/backup'; init(self.p,'A'); shutil.copyfile(self.p,self.b); self.proof=old.grant(); self.expected=dict(job='x',attempt=2,digest=old.DIG)
    def run_at(self,p,w): return apply(p,self.proof,self.expected,lambda:19,w)
    def test_rollback_negative_control(self):
        g=revoke(self.p,'n1'); shutil.copyfile(self.b,self.p)
        self.assertEqual(self.run_at(self.p,('A',g)),'UNKNOWN')
        self.assertEqual(prev.execute(self.p,self.proof,self.expected,lambda:19),'APPLIED')
    def test_current_revoked(self):
        g=revoke(self.p,'n1'); self.assertEqual(self.run_at(self.p,('A',g)),'REJECTED')
    def test_wrong_identity(self): self.assertEqual(self.run_at(self.p,('B',0)),'UNKNOWN')
    def test_missing_witness(self): self.assertEqual(self.run_at(self.p,None),'UNKNOWN')
    def test_current(self):
        self.assertEqual(self.run_at(self.p,('A',0)),'APPLIED'); self.assertEqual(self.run_at(self.p,('A',0)),'EXISTING')
    def test_same_generation_effect_rollback_limitation(self):
        self.assertEqual(self.run_at(self.p,('A',0)),'APPLIED'); shutil.copyfile(self.b,self.p)
        self.assertEqual(self.run_at(self.p,('A',0)),'APPLIED')
if __name__=='__main__': unittest.main(verbosity=2)
