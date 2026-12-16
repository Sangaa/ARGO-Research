import sqlite3
import tempfile
import unittest
from contextlib import closing
from hermuz_r30 import audit
from hermuz_r31 import setup, operate as old_operate
from hermuz_r31_text_guard import operate


class TextBoundary(unittest.TestCase):
    def databases(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        p, w = t.name + '/p', t.name + '/w'
        setup(p, w)
        return p, w

    def rows(self, p, w):
        with closing(sqlite3.connect(p)) as d, closing(sqlite3.connect(w)) as a:
            return (d.execute('SELECT event,typeof(event) FROM events').fetchall(),
                    a.execute('SELECT count(*) FROM intent').fetchone()[0])

    def test_original_coercion(self):
        for event in (42, True, 1.5):
            with self.subTest(event=event):
                p, w = self.databases()
                self.assertEqual(old_operate(p, w, event), 'APPENDED')
                self.assertEqual(old_operate(p, w), 'UNKNOWN')
                self.assertFalse(audit(p, w))

    def test_invalid_has_no_effect(self):
        for event in (42, True, 1.5, b'bytes', [], '\ud800'):
            with self.subTest(event=event):
                p, w = self.databases()
                self.assertEqual(operate(p, w, event), 'INVALID_EVENT')
                self.assertEqual(self.rows(p, w), ([], 0))
                self.assertEqual(operate(p, w), 'CLEAN')
                self.assertTrue(audit(p, w))

    def test_valid_round_trip(self):
        for event in ('42', '', 'مرحبا', '🙂', 'a\x00b'):
            with self.subTest(event=event):
                p, w = self.databases()
                self.assertEqual(operate(p, w, event), 'APPENDED')
                self.assertEqual(self.rows(p, w), ([(event, 'text')], 0))
                self.assertEqual(operate(p, w), 'CLEAN')
                self.assertTrue(audit(p, w))


if __name__ == '__main__':
    unittest.main(verbosity=2)
