import json
import tempfile
import unittest
from pathlib import Path
from runtime import Runtime

class EffectRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "runtime.sqlite"
        self.r = Runtime(self.path)
        self.addCleanup(self.r.close)

    def seed(self):
        self.r.enqueue("effect-task", "operator", "unknown", {"request": "x"})

    def prepare_and_dispatch(self):
        self.seed()
        claim = self.r.claim("operator", 100)
        request_hash = self.r.prepare_effect(claim[0], "effect-1", {"request": "x"})
        effect_id, dispatched_hash, attempt = self.r.mark_effect_dispatching(claim[0])
        self.assertEqual((effect_id, dispatched_hash, attempt), ("effect-1", request_hash, 1))
        return claim, request_hash

    def observation(self, request_hash, outcome, proof_type, evidence_id):
        return {"effect_id": "effect-1", "request_sha256": request_hash, "outcome": outcome,
                "proof_type": proof_type, "evidence_id": evidence_id, "authoritative": True}

    def test_crash_before_dispatch_boundary_uses_persisted_prepared_proof(self):
        self.seed()
        claim = self.r.claim("operator", 100)
        self.r.prepare_effect(claim[0], "effect-1", {"request": "x"})
        self.r.close()
        self.r = Runtime(self.path)
        self.assertEqual(self.r.status("effect-task"), "RUNNING")
        self.assertEqual(self.r.reconcile_effect("effect-1", None), "READY")
        self.assertEqual(self.r.status("effect-task"), "READY")

    def test_crash_after_remote_effect_positive_observation_completes_once(self):
        claim, request_hash = self.prepare_and_dispatch()
        self.r.close()
        self.r = Runtime(self.path)
        obs = self.observation(request_hash, "APPLIED", "EFFECT_RECEIPT", "receipt-1")
        self.assertEqual(self.r.reconcile_effect("effect-1", obs), "DONE")
        self.assertEqual(self.r.reconcile_effect("effect-1", obs), "DONE")
        self.assertEqual(self.r.status("effect-task"), "DONE")

    def test_retry_allowed_only_after_final_non_acceptance_proof(self):
        claim, request_hash = self.prepare_and_dispatch()
        self.assertRaises(ValueError, self.r.reconcile_effect, "effect-1", None)
        obs = self.observation(request_hash, "NOT_APPLIED_FINAL", "FINAL_NON_ACCEPTANCE", "decline-1")
        self.assertEqual(self.r.reconcile_effect("effect-1", obs), "READY")
        self.assertEqual(self.r.status("effect-task"), "READY")

    def test_unknown_or_mismatched_observation_never_releases_task(self):
        claim, request_hash = self.prepare_and_dispatch()
        wrong = self.observation("0" * 64, "NOT_APPLIED_FINAL", "FINAL_NON_ACCEPTANCE", "decline-1")
        self.assertRaises(ValueError, self.r.reconcile_effect, "effect-1", wrong)
        unknown = self.observation(request_hash, "UNKNOWN", "INDETERMINATE_QUERY", "query-1")
        self.assertEqual(self.r.reconcile_effect("effect-1", unknown), "RECONCILE")
        self.assertEqual(self.r.status("effect-task"), "RECONCILE")

if __name__ == "__main__":
    unittest.main(verbosity=2)
