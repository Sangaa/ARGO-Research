import concurrent.futures
import json
import os
import sqlite3
import tempfile
import threading
import unittest
from contextlib import closing
from pathlib import Path
from hermuz_r30 import audit
from hermuz_r31_identity import setup
import hermuz_r31_identity_path_guard as m


class CanonicalStore(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root = Path(t.name)
        self.p, self.w = self.root/'p', self.root/'w'
        setup(str(self.p), str(self.w))
        self.pa, self.wa = self.root/'p-alias', self.root/'w-alias'
        self.pa.symlink_to(self.p)
        self.wa.symlink_to(self.w)

    def rows(self):
        with closing(sqlite3.connect(self.p)) as d:
            return [json.loads(x[0]) for x in d.execute('SELECT event FROM events ORDER BY n')]

    def test_canonical_identity(self):
        self.assertEqual(m.canonical_store(self.w), m.canonical_store(self.wa))
        self.assertEqual(m.canonical_store(self.p), m.canonical_store(self.pa))
        self.assertEqual(m.request(self.pa, self.wa, 'same', 'payload'), 'APPLIED')
        self.assertEqual(m.request(self.p, self.w, 'same', 'payload'), 'ALREADY_APPLIED')
        self.assertEqual(m.request(self.p, self.wa, 'same', 'other'), 'CONFLICT')
        self.assertEqual(self.rows(), [['same','payload']])
        self.assertFalse(Path(str(self.wa)+'.request.lock').exists())
        self.assertFalse(Path(str(self.wa)+'.lock').exists())
        self.assertTrue(audit(self.p,self.w))

    def test_alias_race(self):
        barrier=threading.Barrier(8)
        def worker(i):
            barrier.wait(timeout=5)
            return m.request(self.pa if i%2 else self.p, self.wa if i%2 else self.w, 'same','payload')
        with concurrent.futures.ThreadPoolExecutor(8) as pool:
            results=list(pool.map(worker,range(8)))
        self.assertEqual(sorted(results), ['ALREADY_APPLIED']*7+['APPLIED'])
        self.assertEqual(self.rows(), [['same','payload']])
        self.assertTrue(audit(self.p,self.w))

    def test_refuse_ambiguous_or_missing_stores(self):
        hard=self.root/'hard'; os.link(self.w,hard)
        for p,w in ((self.p,hard),(self.p,self.w),(self.p,self.wa),(self.p,self.root/'missing'),(self.p,self.root),(self.p,self.pa)):
            with self.subTest(p=p,w=w):
                self.assertEqual(m.request(p,w,'x','y'),'INVALID_STORE')
        self.assertEqual(self.rows(),[])
        hard.unlink()
        self.assertEqual(m.request(self.p,self.w,'x','y'),'APPLIED')
        self.assertEqual(self.rows(),[['x','y']])
        self.assertTrue(audit(self.p,self.w))
        # MAAT Library #155 8139327232 (M5): one file holding events, anchor and
        # intent passes the table check for both roles, so only the same-inode
        # refusal stops it. Without it the call wrote an event. Kept inside this
        # test (not a new one) so the folder's test count stays at 20 (ARGO,
        # Research #977 8140436998; HORUS's validator pins it).
        one = self.root/'one'
        setup(str(one), str(one))
        alias = self.root/'one-alias'
        alias.symlink_to(one)
        self.assertTrue(m.has_tables(str(one), m.PRIMARY_TABLES | m.WITNESS_TABLES))
        for p, w in ((one, alias), (one, one), (alias, one)):
            with self.subTest(p=p, w=w):
                self.assertEqual(m.request(p, w, 'same', 'payload'), 'INVALID_STORE')
        with closing(sqlite3.connect(one)) as d:
            self.assertEqual(d.execute('SELECT count(*) FROM events').fetchone()[0], 0)
        self.assertFalse(Path(str(one) + '.primary.lock').exists())


class PrimaryKeyedExclusion(unittest.TestCase):
    """THOTH 7805788191 finding 1 / HORUS #495: two witnesses for one primary."""
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root = Path(t.name)
        self.p, self.w1, self.w2 = (str(self.root/n) for n in ('p', 'w1', 'w2'))
        setup(self.p, self.w1)
        with open(self.w1, 'rb') as a, open(self.w2, 'wb') as b:
            b.write(a.read())

    def rows(self):
        with closing(sqlite3.connect(self.p)) as d:
            return [json.loads(x[0]) for x in d.execute('SELECT event FROM events ORDER BY n')]

    def test_never_two_callers_inside_for_one_primary(self):
        import hermuz_r31_identity as ident
        orig, inside, peak, guard = ident.index, [0], [0], threading.Lock()
        def slow_index(p):
            with guard:
                inside[0] += 1; peak[0] = max(peak[0], inside[0])
            threading.Event().wait(0.3)
            try:
                return orig(p)
            finally:
                with guard:
                    inside[0] -= 1
        ident.index = slow_index
        self.addCleanup(setattr, ident, 'index', orig)
        barrier = threading.Barrier(2)
        # ARGO Research #977 8140436998: the second caller names the primary
        # through a symlink, so an outer lock keyed on the caller's spelling
        # (not the canonical primary) lets both callers in.
        other = self.root/'other-name'; other.symlink_to(self.p)
        def worker(w):
            barrier.wait(timeout=5)
            return m.request(other if w == self.w2 else self.p, w, 'same', 'payload')
        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            results = list(pool.map(worker, (self.w1, self.w2)))
        self.assertEqual(peak[0], 1)
        self.assertEqual(results.count('APPLIED'), 1)
        self.assertTrue(set(results) <= {'APPLIED', 'UNKNOWN'})
        self.assertEqual(self.rows(), [['same', 'payload']])

    def test_second_witness_fails_closed_without_writes(self):
        self.assertEqual(m.request(self.p, self.w1, 'a', 'x'), 'APPLIED')
        self.assertEqual(m.request(self.p, self.w2, 'b', 'y'), 'UNKNOWN')
        self.assertEqual(self.rows(), [['a', 'x']])
        self.assertTrue(audit(self.p, self.w1))


class StatusNotException(unittest.TestCase):
    """THOTH 7805788191 finding 2: swapped or foreign stores return a status."""
    def test_swapped_and_foreign_stores(self):
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup)
        root = Path(t.name); p, w, f = str(root/'p'), str(root/'w'), str(root/'f')
        setup(p, w)
        with closing(sqlite3.connect(f)) as d, d:
            d.execute('CREATE TABLE other(x)')
        open(str(root/'empty'), 'wb').close()
        for a, b in ((w, p), (f, w), (p, f), (str(root/'empty'), w)):
            with self.subTest(a=a, b=b):
                self.assertEqual(m.request(a, b, 'x', 'y'), 'INVALID_STORE')
        self.assertFalse(Path(p + '.lock').exists())
        self.assertEqual(m.request(p, w, 'x', 'y'), 'APPLIED')



class UriSafeNames(unittest.TestCase):
    """THOTH 7806998840: URI syntax characters in legal file names."""
    def test_hash_question_percent_names(self):
        for name in ('p#1', 'p?x', 'p%41'):
            with self.subTest(name=name):
                t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup)
                root = Path(t.name); p, w = str(root/name), str(root/(name + '-w'))
                setup(p, w)
                before = sorted(os.listdir(root))
                self.assertTrue(m.has_tables(p, m.PRIMARY_TABLES))
                self.assertTrue(m.has_tables(w, m.WITNESS_TABLES))
                self.assertEqual(sorted(os.listdir(root)), before)
                self.assertEqual(m.request(p, w, 'x', 'y'), 'APPLIED')
                self.assertTrue(audit(p, w))

    def test_decoy_beside_hash_name_is_not_admitted(self):
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup)
        root = Path(t.name); setup(str(root/'p'), str(root/'w'))
        with open(root/'p#1', 'wb'):
            pass
        self.assertEqual(m.request(str(root/'p#1'), str(root/'w'), 'x', 'y'), 'INVALID_STORE')


if __name__ == '__main__': unittest.main(verbosity=2)
