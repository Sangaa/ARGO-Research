import sys
from pathlib import Path as _P
sys.path.insert(0, str(_P(__file__).resolve().parent))  # runs under python3 -I
import tempfile
import unittest
from pathlib import Path
from runtime import Runtime

class EffectRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.path=Path(self.tmp.name)/'runtime.sqlite'
        self.r=Runtime(self.path)
    def tearDown(self):
        self.r.close(); self.tmp.cleanup()
    def seed_dispatching(self, task_id, effect_id, request, now=100):
        self.r.enqueue(task_id,'builder','external',request)
        claim=self.r.claim('builder',now,ttl=5)
        digest=self.r.prepare_effect(claim,effect_id,request,now)
        dispatch=self.r.mark_effect_dispatching(claim,effect_id,request,now)
        return claim,digest,dispatch
    def observe(self,effect_id,digest,attempt,outcome,proof,evidence):
        return {'effect_id':effect_id,'request_sha256':digest,'outcome':outcome,
                'proof_type':proof,'evidence_id':evidence,'authoritative':True,'attempt':attempt}
    def test_crash_after_remote_effect_positive_observation_completes_once(self):
        claim,digest,dispatch=self.seed_dispatching('task-applied','fx-001',{'amount':17,'currency':'USD'})
        self.assertEqual(dispatch,('fx-001',digest,1))
        with self.assertRaisesRegex(ValueError,'effect task must close through reconcile_effect'):
            self.r.complete(claim,{'exit':0,'stdout':'{}','stderr':''},101)
        # Isolated fake external system records the effect, then the worker dies before complete().
        remote={'fx-001':{'request_sha256':dispatch[1],'attempt':dispatch[2],'receipt_id':'remote-receipt-9'}}
        self.r.close(); self.r=Runtime(self.path)
        self.assertIsNone(self.r.claim('builder',106))
        self.assertEqual(self.r.status('task-applied'),'RECONCILE')
        inspected=self.r.inspect_effect('fx-001')
        self.assertEqual((inspected['effect_id'],inspected['request_sha256'],inspected['phase'],inspected['attempt']),('fx-001',digest,'DISPATCHING',1))
        observation=self.observe('fx-001',remote['fx-001']['request_sha256'],remote['fx-001']['attempt'],'APPLIED','EFFECT_RECEIPT',remote['fx-001']['receipt_id'])
        self.assertEqual(self.r.reconcile_effect('fx-001',observation),'DONE')
        self.assertEqual(self.r.reconcile_effect('fx-001',observation),'DONE')
        self.assertEqual(self.r.status('task-applied'),'DONE')
        with self.assertRaisesRegex(ValueError,'stale claim'):
            self.r.complete(claim,{'exit':0,'stdout':'{}','stderr':''},107)
        self.assertEqual(self.r.db.execute("SELECT count(*) FROM events WHERE task='task-applied' AND kind='EFFECT_RECONCILED_APPLIED'").fetchone()[0],1)
    def test_crash_before_dispatch_boundary_uses_persisted_prepared_proof(self):
        self.r.enqueue('task-prepared','builder','external',{'file':'report.csv'})
        claim=self.r.claim('builder',100,ttl=5)
        digest=self.r.prepare_effect(claim,'fx-prepared',{'file':'report.csv'},100)
        # Simulate crash after durable preparation but before dispatch-boundary commit.
        self.r.close(); self.r=Runtime(self.path)
        self.assertIsNone(self.r.claim('builder',106))
        inspected=self.r.inspect_effect('fx-prepared')
        self.assertEqual((inspected['phase'],inspected['attempt']),('PREPARED',0))
        self.assertEqual(self.r.reconcile_effect('fx-prepared',None),'READY')
        self.assertEqual(self.r.reconcile_effect('fx-prepared',None),'READY')
        self.assertEqual(self.r.status('task-prepared'),'READY')
        retry=self.r.claim('builder',107)
        self.assertIsNotNone(retry)
        self.assertEqual(self.r.prepare_effect(retry,'fx-prepared',{'file':'report.csv'},107),digest)
        self.assertEqual(self.r.mark_effect_dispatching(retry,'fx-prepared',{'file':'report.csv'},107),('fx-prepared',digest,1))

    def test_retry_allowed_only_after_final_non_acceptance_proof(self):
        claim,digest,dispatch=self.seed_dispatching('task-not-sent','fx-002',{'document':'D-2'})
        self.r.close(); self.r=Runtime(self.path)
        self.assertIsNone(self.r.claim('builder',106))
        observation=self.observe('fx-002',digest,dispatch[2],'NOT_APPLIED_FINAL','FINAL_NON_ACCEPTANCE','provider-final-lookup-2')
        self.assertEqual(self.r.reconcile_effect('fx-002',observation),'READY')
        new_claim=self.r.claim('builder',107)
        self.assertIsNotNone(new_claim)
        self.assertEqual(self.r.prepare_effect(new_claim,'fx-002',{'document':'D-2'},107),digest)
        self.assertEqual(self.r.mark_effect_dispatching(new_claim,'fx-002',{'document':'D-2'},107),('fx-002',digest,2))
        with self.assertRaisesRegex(ValueError,'effect identity/request conflict'):
            self.r.prepare_effect(new_claim,'fx-002',{'document':'D-CHANGED'},107)
    def test_unknown_or_mismatched_observation_never_releases_task(self):
        _,digest,dispatch=self.seed_dispatching('task-unknown','fx-003',{'key':'v'})
        self.r.close(); self.r=Runtime(self.path)
        self.assertIsNone(self.r.claim('builder',106))
        mismatch=self.observe('fx-003',('0'*64),dispatch[2],'APPLIED','EFFECT_RECEIPT','receipt-x')
        with self.assertRaisesRegex(ValueError,'identity/request digest mismatch'):
            self.r.reconcile_effect('fx-003',mismatch)
        unknown=self.observe('fx-003',digest,dispatch[2],'UNKNOWN','INDETERMINATE_QUERY','lookup-unknown-3')
        self.assertEqual(self.r.reconcile_effect('fx-003',unknown),'RECONCILE')
        self.assertEqual(self.r.status('task-unknown'),'RECONCILE')
        self.assertIsNone(self.r.claim('builder',107))
        non_authoritative=self.observe('fx-003',digest,dispatch[2],'NOT_APPLIED_FINAL','FINAL_NON_ACCEPTANCE','untrusted')
        non_authoritative['authoritative']=1
        with self.assertRaisesRegex(ValueError,'authoritative observation required'):
            self.r.reconcile_effect('fx-003',non_authoritative)
        self.assertEqual(self.r.status('task-unknown'),'RECONCILE')

if __name__=='__main__': unittest.main(verbosity=2)
