"""Delayed revocation: authoritative transaction versus stale replica. Local model only."""
import hermuz_r20 as r20
import hermuz_r18 as old
import tempfile, unittest, sqlite3
from contextlib import closing
from concurrent.futures import ThreadPoolExecutor

def execute(authority, proof, expected, clock):
    # No fallback to replica when authority unavailable. Existing DB only.
    try:
        with closing(sqlite3.connect('file:'+authority+'?mode=rw',uri=True)) as d:
            d.execute('SELECT 1 FROM revoked LIMIT 1')
        return r20.apply(authority,proof,expected,clock)
    except sqlite3.Error:
        return 'UNKNOWN'

class Tests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup)
        self.a=t.name+'/authority'; self.b=t.name+'/replica'
        for p in (self.a,self.b): r20.init(p)
        self.proof=old.grant(); self.expected=dict(job='x',attempt=2,digest=old.DIG)
    def run_at(self,p): return execute(p,self.proof,self.expected,lambda:19)
    def test_stale_replica_negative_control(self):
        r20.revoke(self.a,'n1')
        self.assertEqual(self.run_at(self.b),'APPLIED')
        self.assertEqual(self.run_at(self.a),'REJECTED')
    def test_authority_unavailable(self):
        self.assertEqual(self.run_at(self.a+'missing'),'UNKNOWN')
    def test_prior_effect(self):
        self.assertEqual(self.run_at(self.a),'APPLIED'); r20.revoke(self.a,'n1')
        self.assertEqual(self.run_at(self.a),'EXISTING')
    def test_concurrent_after_revocation(self):
        r20.revoke(self.a,'n1')
        with ThreadPoolExecutor(8) as pool: results=list(pool.map(lambda _:self.run_at(self.a),range(32)))
        self.assertEqual(results,['REJECTED']*32)
    def test_read_then_act_is_not_atomic(self):
        with closing(sqlite3.connect(self.a)) as d: self.assertIsNone(d.execute('SELECT 1 FROM revoked').fetchone())
        r20.revoke(self.a,'n1')
        self.assertEqual(self.run_at(self.b),'APPLIED')
        self.assertEqual(self.run_at(self.a),'REJECTED')
if __name__=='__main__': unittest.main(verbosity=2)
