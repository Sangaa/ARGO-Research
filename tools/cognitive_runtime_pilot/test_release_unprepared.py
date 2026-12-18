"""K1 release and the complete() clock guard (ARGO, answers HERMUZ #577 and SEMER #567).

SEAT_ID=ARGO, EXECUTOR=Claude Opus 5.5 (Claude Code cloud).
"""
import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))  # so python3 -I works
from runtime import Runtime

class ReleaseUnprepared(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); self.addCleanup(self.t.cleanup)
        self.r = Runtime(Path(self.t.name) / 'db'); self.addCleanup(self.r.close)
        self.r.enqueue('t', 'builder', 'append', {'effect_id': 'e1'})

    def wedge(self):
        """Claim, then 'die' before prepare_effect; a later sweep parks it in RECONCILE."""
        self.assertIsNotNone(self.r.claim('builder', 100, ttl=5))
        self.r.claim('sweeper', 1000)
        self.assertEqual(self.r.status('t'), 'RECONCILE')

    def test_k1_wedge_is_released_and_reclaimable(self):
        self.wedge()
        self.assertEqual(self.r.release_unprepared('t', 1001), 'READY')
        self.assertEqual(self.r.status('t'), 'READY')
        claim = self.r.claim('builder', 1002)
        self.assertEqual(claim[0], 't')
        kinds = [k for (k,) in self.r.db.execute("SELECT kind FROM events WHERE task='t' ORDER BY rowid")]
        self.assertIn('RELEASED_UNPREPARED', kinds)

    def test_refuses_when_an_effect_intent_exists(self):
        claim = self.r.claim('builder', 100, ttl=5)
        self.r.prepare_effect(claim, 'e1', {'x': 1}, 101)
        self.r.claim('sweeper', 1000)
        self.assertEqual(self.r.status('t'), 'RECONCILE')
        with self.assertRaisesRegex(ValueError, 'effect intent exists'):
            self.r.release_unprepared('t', 1001)
        self.assertEqual(self.r.status('t'), 'RECONCILE')

    def test_refuses_outside_reconcile(self):
        with self.assertRaisesRegex(ValueError, 'needs RECONCILE'):
            self.r.release_unprepared('t', 1)          # READY
        self.r.claim('builder', 100, ttl=5)
        with self.assertRaisesRegex(ValueError, 'needs RECONCILE'):
            self.r.release_unprepared('t', 101)        # RUNNING, lease alive
        with self.assertRaisesRegex(ValueError, 'unknown task'):
            self.r.release_unprepared('nope', 101)

    def test_refuses_non_finite_clock(self):
        self.wedge()
        with self.assertRaises(ValueError):
            self.r.release_unprepared('t', float('nan'))
        self.assertEqual(self.r.status('t'), 'RECONCILE')

    def test_sweep_alone_still_never_releases(self):
        self.wedge()
        self.r.claim('sweeper', 5000)
        self.assertEqual(self.r.status('t'), 'RECONCILE')

class CompleteClockGuard(unittest.TestCase):
    """SEMER #567: without complete()'s clock check, a NaN 'now' passes the lease test."""
    def test_complete_refuses_nan_after_lease_expired(self):
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup)
        r = Runtime(Path(t.name) / 'db'); self.addCleanup(r.close)
        r.enqueue('b', 'builder', 'build', {'n': 3})
        claim = r.claim('builder', 10.0, ttl=5)
        with self.assertRaises(ValueError):
            r.complete(claim, {'exit': 0, 'stdout': '{"value": 9}', 'stderr': ''}, float('nan'))
        self.assertEqual(r.status('b'), 'RUNNING')

class EffectClaimClockGuard(unittest.TestCase):
    """SEMER's #608 review: without _effect_claim()'s clock check, prepare_effect(now=NaN) on an
    expired claim writes an effect intent (NaN <= deadline is False, so the lease test passes)."""
    def test_prepare_effect_refuses_nan_after_lease_expired(self):
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup)
        r = Runtime(Path(t.name) / 'db'); self.addCleanup(r.close)
        r.enqueue('t', 'builder', 'append', {'effect_id': 'e1'})
        claim = r.claim('builder', 10.0, ttl=5)
        with self.assertRaises(ValueError):
            r.prepare_effect(claim, 'e1', {'x': 1}, float('nan'))
        n = r.db.execute("SELECT COUNT(*) FROM effect_intents WHERE task_id='t'").fetchone()[0]
        self.assertEqual(n, 0)

if __name__ == '__main__':
    unittest.main()
