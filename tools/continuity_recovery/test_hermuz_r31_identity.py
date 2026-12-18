import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from hermuz_r30 import audit
from hermuz_r31 import operate as archive_operate
from hermuz_r31_identity import setup, request, envelope
import hermuz_r31_identity as subject


class StableIdentity(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.p, self.w = [str(Path(temp.name) / n) for n in ('p', 'w')]
        setup(self.p, self.w)

    def rows(self):
        with closing(sqlite3.connect(self.p)) as db:
            return [x[0] for x in db.execute('SELECT event FROM events ORDER BY n')]

    def req(self, k, v):
        return request(self.p, self.w, k, v)

    def child(self, k, v, stage):
        return subprocess.run([sys.executable, '-B', subject.__file__, self.p, self.w,
                               k, v, stage], capture_output=True, timeout=15)

    def test_lost_reply(self):
        self.assertEqual(self.child('a', 'same', 'lost_reply').returncode, 76)
        self.assertEqual(self.rows(), [envelope('a', 'same')])
        self.assertEqual(self.req('a', 'same'), 'ALREADY_APPLIED')
        self.assertEqual(self.req('a', 'different'), 'CONFLICT')
        self.assertEqual(self.req('b', 'same'), 'APPLIED')
        self.assertEqual(self.rows(), [envelope('a', 'same'), envelope('b', 'same')])
        self.assertTrue(audit(self.p, self.w))

    def test_crash_before_log(self):
        self.assertEqual(self.child('a', 'payload', 'intent').returncode, 74)
        self.assertEqual(self.rows(), [])
        self.assertEqual(self.req('a', 'payload'), 'ALREADY_APPLIED')
        self.assertEqual(self.rows(), [envelope('a', 'payload')])
        self.assertTrue(audit(self.p, self.w))

    def test_crash_after_log_other_request(self):
        self.assertEqual(self.child('a', 'payload', 'log').returncode, 75)
        self.assertEqual(self.req('b', 'next'), 'RECOVERED_OTHER_RETRY')
        self.assertEqual(self.rows(), [envelope('a', 'payload')])
        self.assertEqual(self.req('b', 'next'), 'APPLIED')
        self.assertEqual(self.req('a', 'payload'), 'ALREADY_APPLIED')
        self.assertTrue(audit(self.p, self.w))

    def test_invalid_inputs(self):
        for k, v in (('', 'x'), (True, 'x'), ('a', 42), ('a', '\ud800')):
            self.assertEqual(self.req(k, v), 'INVALID_REQUEST')
        self.assertEqual(self.rows(), [])
        self.assertTrue(audit(self.p, self.w))

    def test_concurrent_same_identity(self):
        ps = [subprocess.Popen([sys.executable, '-B', subject.__file__, self.p, self.w,
                                'a', 'payload'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
              for _ in range(8)]
        results = [p.communicate(timeout=15)[0].decode().strip() for p in ps]
        self.assertTrue(all(p.returncode == 0 for p in ps))
        self.assertEqual(sorted(results), ['ALREADY_APPLIED']*7 + ['APPLIED'])
        self.assertEqual(self.rows(), [envelope('a', 'payload')])
        self.assertTrue(audit(self.p, self.w))

    def test_conflicting_concurrent_identity(self):
        ps = [subprocess.Popen([sys.executable, '-B', subject.__file__, self.p, self.w,
                                'a', payload], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
              for payload in ('x', 'y')]
        results = [p.communicate(timeout=15)[0].decode().strip() for p in ps]
        self.assertTrue(all(p.returncode == 0 for p in ps))
        self.assertEqual(sorted(results), ['APPLIED', 'CONFLICT'])
        self.assertIn(self.rows(), ([envelope('a', 'x')], [envelope('a', 'y')]))
        self.assertTrue(audit(self.p, self.w))

    def test_legacy_rejected(self):
        self.assertEqual(archive_operate(self.p, self.w, 'legacy'), 'APPENDED')
        self.assertEqual(self.req('b', 'x'), 'UNKNOWN')
        self.assertEqual(self.rows(), ['legacy'])
        self.assertTrue(audit(self.p, self.w))

    def test_duplicate_rejected(self):
        self.assertEqual(archive_operate(self.p, self.w, envelope('a', 'x')), 'APPENDED')
        self.assertEqual(archive_operate(self.p, self.w, envelope('a', 'x')), 'APPENDED')
        self.assertEqual(self.req('b', 'x'), 'UNKNOWN')
        self.assertEqual(len(self.rows()), 2)
        self.assertTrue(audit(self.p, self.w))  # chain validity is not uniqueness

    def test_tamper_no_false_ack(self):
        self.assertEqual(self.req('a', 'x'), 'APPLIED')
        with closing(sqlite3.connect(self.p)) as db, db:
            db.execute("UPDATE events SET event='fake' WHERE n=1")
        self.assertEqual(self.req('a', 'x'), 'UNKNOWN')
        self.assertFalse(audit(self.p, self.w))


if __name__ == '__main__':
    unittest.main(verbosity=2)
