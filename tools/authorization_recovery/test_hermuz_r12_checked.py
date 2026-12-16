import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
import hermuz_r12 as old
import hermuz_r12_checked as new


class CheckedEffects(unittest.TestCase):
    def db(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        p = str(Path(t.name) / 'db')
        new.init(p)
        return p

    def read(self, p, k):
        with closing(sqlite3.connect(p)) as d:
            return (d.execute('SELECT v,typeof(v) FROM counter').fetchone(),
                    d.execute('SELECT done FROM jobs WHERE id=?', (k,)).fetchone())

    def test_original_overflow(self):
        p = self.db()
        old.enqueue(p, 'seed', new.MAX)
        self.assertEqual(old.execute(p, 'seed'), 'APPLIED')
        old.enqueue(p, 'x', 1)
        self.assertEqual(old.execute(p, 'x'), 'APPLIED')
        self.assertEqual(self.read(p, 'x')[0][1], 'real')
        self.assertEqual(self.read(p, 'x')[1], (1,))

    def test_checked_boundaries(self):
        for start, amount in ((new.MAX, 1), (new.MIN, -1), (new.MAX, -1),
                              (new.MIN, 1), (0, 0)):
            with self.subTest(start=start, amount=amount):
                p = self.db()
                new.enqueue(p, 'seed', start)
                self.assertEqual(new.execute(p, 'seed'), 'APPLIED')
                new.enqueue(p, 'x', amount)
                allowed = new.MIN <= start + amount <= new.MAX
                self.assertEqual(new.execute(p, 'x'), 'APPLIED' if allowed else new.REFUSED)
                self.assertEqual(new.execute(p, 'x'), 'DONE' if allowed else new.REFUSED)
                self.assertEqual(self.read(p, 'x'), ((start+amount if allowed else start, 'integer'), (int(allowed),)))

    def test_invalid_and_legacy(self):
        p = self.db()
        for amount in (True, 0.5, '2', new.MAX+1, new.MIN-1, None):
            with self.subTest(amount=amount), self.assertRaises(ValueError):
                new.enqueue(p, 'x', amount)
        self.assertEqual(self.read(p, 'x'), ((0, 'integer'), None))
        old.enqueue(p, 'x', 0.5)
        self.assertEqual(new.execute(p, 'x'), new.REFUSED)
        self.assertEqual(self.read(p, 'x'), ((0, 'integer'), (0,)))

    def test_successor_crashes(self):
        p = self.db()
        for i, stage in enumerate(('before', 'effect', 'marked', 'committed')):
            k = str(i)
            new.enqueue(p, k, 7)
            proc = subprocess.run([sys.executable, new.__file__, 'worker', p, k, stage], capture_output=True)
            self.assertEqual(proc.returncode, 77)
            committed = stage == 'committed'
            self.assertEqual(self.read(p, k), ((7*(i+committed), 'integer'), (int(committed),)))
            self.assertEqual(new.execute(p, k), 'DONE' if committed else 'APPLIED')
            self.assertEqual(new.execute(p, k), 'DONE')
            self.assertEqual(self.read(p, k), ((7*(i+1), 'integer'), (1,)))

    def test_successor_race(self):
        p = self.db()
        new.enqueue(p, 'x', 5)
        ps = [subprocess.Popen([sys.executable, new.__file__, 'worker', p, 'x', ''], stdout=subprocess.PIPE) for _ in range(8)]
        results = [proc.communicate(timeout=15)[0].decode().strip() for proc in ps]
        self.assertTrue(all(proc.returncode == 0 for proc in ps))
        self.assertEqual(sorted(results), ['APPLIED'] + ['DONE']*7)
        self.assertEqual(self.read(p, 'x'), ((5, 'integer'), (1,)))


if __name__ == '__main__':
    unittest.main(verbosity=2)
