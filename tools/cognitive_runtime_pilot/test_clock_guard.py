"""SEMER tooltest G (#559) regressions: one finite-clock rule for claim() and complete().

Before the fix, claim(now=nan) stored a NULL deadline, so the task stayed RUNNING
forever and complete() crashed with TypeError; claim(now=inf) made a lease that
never expired. Each refusal below has a finite control that must still succeed,
so a guard that refused everything would fail this file.
"""
import sys
from pathlib import Path as _P
sys.path.insert(0, str(_P(__file__).resolve().parent))  # runs under python3 -I
import sqlite3, tempfile, unittest
from pathlib import Path
from runtime import Runtime

NONFINITE = (float('nan'), float('inf'), float('-inf'))
NOT_A_NUMBER = (None, '10', True)


def ok_receipt():
    return {'exit': 0, 'stdout': '{"value": 9}', 'stderr': ''}


class ClockGuardTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / 'runtime.sqlite'
        self.r = Runtime(self.path)
        self.r.enqueue('t1', 'builder', 'build', {'n': 3})

    def tearDown(self):
        self.r.close(); self.tmp.cleanup()

    def rows(self):
        return self.r.db.execute('SELECT * FROM tasks ORDER BY id').fetchall()

    def test_claim_refuses_nonfinite_or_nonnumeric_clock_and_writes_nothing(self):
        before = self.rows()
        for now in NONFINITE + NOT_A_NUMBER:
            with self.subTest(now=now):
                with self.assertRaisesRegex(ValueError, 'finite current clock required'):
                    self.r.claim('builder', now)
                self.assertEqual(self.rows(), before)
        self.assertEqual(self.r.status('t1'), 'READY')

    def test_claim_refuses_bad_ttl(self):
        for ttl in NONFINITE + NOT_A_NUMBER + (0, -5):
            with self.subTest(ttl=ttl):
                with self.assertRaisesRegex(ValueError, 'finite positive lease ttl required'):
                    self.r.claim('builder', 10, ttl=ttl)
        self.assertEqual(self.r.status('t1'), 'READY')

    def test_finite_control_claims_and_expires(self):
        c = self.r.claim('builder', 10.0, ttl=5)
        self.assertIsNotNone(c)
        self.r.claim('builder', 1e12)  # sweep
        self.assertEqual(self.r.status('t1'), 'RECONCILE')
        with self.assertRaisesRegex(ValueError, 'stale claim'):
            self.r.complete(c, ok_receipt(), 1e12)

    def test_complete_refuses_nonfinite_clock_and_finite_control_completes(self):
        c = self.r.claim('builder', 10, ttl=5)
        for now in NONFINITE + NOT_A_NUMBER:
            with self.subTest(now=now):
                with self.assertRaisesRegex(ValueError, 'finite current clock required'):
                    self.r.complete(c, ok_receipt(), now)
                self.assertEqual(self.r.status('t1'), 'RUNNING')
        self.assertEqual(self.r.complete(c, ok_receipt(), 11), 'DONE')

    def test_legacy_null_deadline_lease_is_reclaimed_not_immortal(self):
        # A database written before this rule: claim(now=nan) stored NULL.
        c = self.r.claim('builder', 10, ttl=5)
        self.r.db.execute("UPDATE tasks SET deadline=NULL WHERE id='t1'"); self.r.db.commit()
        with self.assertRaisesRegex(ValueError, 'stale claim'):
            self.r.complete(c, ok_receipt(), 11)  # was TypeError
        self.r.claim('builder', 12)
        self.assertEqual(self.r.status('t1'), 'RECONCILE')

    def test_sqlite_stores_nan_as_null(self):
        # The mechanism the guard exists for; if sqlite ever kept NaN, revisit.
        db = sqlite3.connect(':memory:')
        db.execute('CREATE TABLE x(v REAL)'); db.execute('INSERT INTO x VALUES(?)', (float('nan'),))
        self.assertIsNone(db.execute('SELECT v FROM x').fetchone()[0])
        db.close()


if __name__ == '__main__':
    unittest.main(verbosity=2)
