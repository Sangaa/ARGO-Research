import sys
from pathlib import Path as _P
sys.path.insert(0, str(_P(__file__).resolve().parent))  # runs under python3 -I
import json
import tempfile
import threading
import unittest
from pathlib import Path

from runtime import Runtime

def receipt(obj):
    return {"exit": 0, "stdout": json.dumps(obj), "stderr": ""}

class IntegratedRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "runtime.sqlite"
        self.r = Runtime(self.path)

    def tearDown(self):
        try:
            self.r.close()
        finally:
            self.tmp.cleanup()

    def test_claim_content_is_bound_to_persisted_task(self):
        self.r.enqueue("t", "builder", "build", {"n": 7})
        claim = self.r.claim("builder", 1)
        altered = (claim[0], claim[1], {"n": 8}, claim[3])
        with self.assertRaisesRegex(ValueError, "claim content mismatch"):
            self.r.complete(altered, receipt({"value": 64}), 2)
        self.assertEqual(self.r.status("t"), "RUNNING")
        self.assertEqual(self.r.complete(claim, receipt({"value": 49}), 2), "DONE")

    def test_public_enqueue_cannot_reserve_internal_child_id(self):
        with self.assertRaisesRegex(ValueError, "reserved internal task identity"):
            self.r.enqueue("t/verify", "attacker", "verify", {"n": 8, "value": 64})
        self.r.enqueue("t", "builder", "build", {"n": 7})
        self.assertEqual(self.r.run("builder", 1), "DONE")
        self.assertEqual(self.r.status("t/verify"), "READY")
        self.assertEqual(self.r.run("reviewer", 2), "DONE")

    def test_verify_accepts_only_exact_boolean_true(self):
        cases = [(True, "DONE"), (1, "FAILED"), (1.0, "FAILED"),
                 (False, "FAILED"), ("true", "FAILED"), (None, "FAILED"),
                 ({"nested": True}, "FAILED")]
        for i, (value, expected) in enumerate(cases):
            task_id = f"verify-{i}"
            self.r.enqueue(task_id, "reviewer", "verify", {"n": 7, "value": 49})
            claim = self.r.claim("reviewer", 10 + i)
            self.assertEqual(claim[0], task_id)
            self.assertEqual(
                self.r.complete(claim, receipt({"verified": value}), 11 + i),
                expected,
            )

    def test_expired_attempt_is_quarantined_and_other_work_continues(self):
        self.r.enqueue("uncertain", "builder", "build", {"n": 7})
        old = self.r.claim("builder", 1, ttl=2)
        effect = Path(self.tmp.name) / "external_effect.txt"
        effect.write_text("effect-id=uncertain\n")
        self.r.close()
        self.r = Runtime(self.path)
        self.assertIsNone(self.r.claim("builder", 4))
        self.assertEqual(self.r.status("uncertain"), "RECONCILE")
        self.assertEqual(effect.read_text().count("effect-id=uncertain"), 1)
        with self.assertRaises(ValueError):
            self.r.complete(old, receipt({"value": 49}), 5)
        self.r.enqueue("independent", "builder", "build", {"n": 3})
        self.assertEqual(self.r.run("builder", 6), "DONE")
        self.assertEqual(self.r.status("uncertain"), "RECONCILE")
        self.assertEqual(effect.read_text().count("effect-id=uncertain"), 1)

    def test_eight_concurrent_identical_enqueues_are_idempotent(self):
        barrier = threading.Barrier(8)
        results, errors = [], []
        def worker():
            conn = Runtime(self.path)
            try:
                barrier.wait()
                conn.enqueue("same", "builder", "build", {"n": 7})
                results.append("ok")
            except Exception as exc:
                errors.append(repr(exc))
            finally:
                conn.close()
        threads = [threading.Thread(target=worker) for _ in range(8)]
        for t in threads: t.start()
        for t in threads: t.join(timeout=15)
        self.assertTrue(all(not t.is_alive() for t in threads))
        self.assertEqual(errors, [])
        self.assertEqual(len(results), 8)
        self.assertEqual(self.r.db.execute("SELECT count(*) FROM tasks WHERE id='same'").fetchone()[0], 1)
        self.assertEqual(self.r.db.execute("SELECT count(*) FROM events WHERE task='same' AND kind='ENQUEUED'").fetchone()[0], 1)

    def test_concurrent_conflicting_payload_has_one_identity_winner(self):
        barrier = threading.Barrier(2)
        results = []
        def worker(n):
            conn = Runtime(self.path)
            try:
                barrier.wait()
                conn.enqueue("collision", "builder", "build", {"n": n})
                results.append(("ok", n))
            except ValueError as exc:
                results.append(("conflict", str(exc)))
            finally:
                conn.close()
        threads = [threading.Thread(target=worker, args=(n,)) for n in (7, 8)]
        for t in threads: t.start()
        for t in threads: t.join(timeout=15)
        self.assertTrue(all(not t.is_alive() for t in threads))
        self.assertEqual(sorted(x[0] for x in results), ["conflict", "ok"])
        row = self.r.db.execute("SELECT payload FROM tasks WHERE id='collision'").fetchone()
        self.assertIn(json.loads(row[0])["n"], (7, 8))
        self.assertEqual(self.r.db.execute("SELECT count(*) FROM events WHERE task='collision' AND kind='ENQUEUED'").fetchone()[0], 1)

    def test_real_worker_handoff_survives_database_reopen(self):
        self.r.enqueue("handoff", "builder", "build", {"n": 7})
        self.assertEqual(self.r.run("builder", 1), "DONE")
        self.r.close()
        self.r = Runtime(self.path)
        self.assertEqual(self.r.run("reviewer", 2), "DONE")
        self.assertEqual(self.r.status("handoff/verify"), "DONE")
        self.assertIsNone(self.r.run("reviewer", 3))

if __name__ == "__main__":
    unittest.main(verbosity=2)
