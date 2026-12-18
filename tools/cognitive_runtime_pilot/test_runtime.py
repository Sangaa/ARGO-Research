import sys
from pathlib import Path as _P
sys.path.insert(0, str(_P(__file__).resolve().parent))  # runs under python3 -I
import tempfile, unittest
from pathlib import Path
from runtime import Runtime
class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.path=Path(self.tmp.name)/'runtime.sqlite'; self.r=Runtime(self.path)
    def tearDown(self): self.r.close();self.tmp.cleanup()
    def seed(self):self.r.enqueue('t','builder','build',{'n':7})
    def test_handoff_and_reopen(self):
        self.seed();self.assertEqual(self.r.run('builder',1),'DONE');self.r.close();self.r=Runtime(self.path)
        self.assertEqual(self.r.run('reviewer',2),'DONE');self.assertEqual(self.r.status('t/verify'),'DONE');self.assertIsNone(self.r.run('reviewer',3))
    def test_expired_claim_moves_to_reconcile_and_rejects_stale(self):
        self.seed();old=self.r.claim('builder',1,ttl=2);self.r.close();self.r=Runtime(self.path)
        self.assertIsNone(self.r.claim('builder',4))
        self.assertEqual(self.r.status('t'),'RECONCILE')
        self.assertRaises(ValueError,self.r.complete,old,{'exit':0,'stdout':'{"value":49}','stderr':''},5)
        self.assertIsNone(self.r.run('builder',6))
    def test_duplicate_identity(self):
        self.seed();self.seed();self.assertRaises(ValueError,self.r.enqueue,'t','builder','build',{'n':8});self.assertEqual(self.r.db.execute('SELECT count(*) FROM tasks').fetchone()[0],1)
    def test_failure_not_success_and_other_task(self):
        self.r.enqueue('bad','builder','unknown',{});self.seed();self.assertEqual(self.r.run('builder',1),'FAILED');self.assertEqual(self.r.run('builder',2),'DONE');self.assertEqual(self.r.run('reviewer',3),'DONE')
    def test_zero_exit_wrong_effect(self):
        self.seed();c=self.r.claim('builder',1);self.assertEqual(self.r.complete(c,{'exit':0,'stdout':'{"value":48}','stderr':''},2),'FAILED');self.assertIsNone(self.r.claim('reviewer',3))
    def test_two_connections_no_duplicate_claim(self):
        self.seed();r2=Runtime(self.path)
        try:self.assertIsNotNone(self.r.claim('builder',1));self.assertIsNone(r2.claim('builder',2))
        finally:r2.close()
if __name__=='__main__':unittest.main(verbosity=2)
