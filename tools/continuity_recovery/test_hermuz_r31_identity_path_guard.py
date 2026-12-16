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

if __name__=='__main__': unittest.main(verbosity=2)
