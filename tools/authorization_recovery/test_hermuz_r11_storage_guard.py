import concurrent.futures
import sqlite3
import tempfile
import threading
import unittest
from contextlib import closing
from pathlib import Path
from hermuz_r10 import FIELDS, sign
import hermuz_r11 as old
import hermuz_r11_storage_guard as new


class StorageAdmission(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.p = Path(temp.name) / 'ledger.db'
        new.initialize(self.p)
        self.key = b'fixture-only'
        self.e = dict(zip(FIELDS, ['A', 'B', 'rev', 'review', 'digest']))

    def rows(self):
        with closing(sqlite3.connect(self.p)) as d:
            return d.execute('SELECT authority,nonce,typeof(authority),typeof(nonce) FROM consumed ORDER BY authority,nonce').fetchall()

    def call(self, nonce, authority='issuer', fn=new.reserve, tag=None, now=15, revoked=()):
        c = dict(self.e, issued=10, expires=20, nonce=nonce)
        return fn(self.p, authority, c, sign(c, self.key) if tag is None else tag,
                  self.e, self.key, now, revoked)

    def test_old_signed_surrogates(self):
        for nonce in (chr(0xd800), chr(0xdfff)):
            with self.subTest(nonce=repr(nonce)), self.assertRaises(UnicodeEncodeError):
                self.call(nonce, fn=old.reserve)
        self.assertEqual(self.rows(), [])

    def test_invalid_nonces_leave_ledger_unchanged(self):
        self.assertEqual(self.call('kept'), 'RESERVED')
        initial = self.rows()
        for nonce in ('', None, 7, True, chr(0xd800), 'a'+chr(0xdfff)):
            with self.subTest(nonce=repr(nonce)):
                self.assertEqual(self.call(nonce), 'INVALID')
                self.assertEqual(self.rows(), initial)

    def test_invalid_trusted_authority(self):
        self.assertEqual(self.call('n', authority='7'), 'RESERVED')
        initial = self.rows()
        for authority in ('', None, 7, True, b'issuer', chr(0xd800)):
            with self.subTest(authority=repr(authority)):
                self.assertEqual(self.call('n', authority=authority), 'INVALID_AUTHORITY')
                self.assertEqual(self.rows(), initial)
        self.assertEqual(self.call('n', authority='7'), 'REPLAY')

    def test_exact_unicode_identity(self):
        nonces = ['\x00', 'é', 'e\u0301', '🧪', 'عربي']
        for nonce in nonces:
            self.assertEqual(self.call(nonce), 'RESERVED')
            self.assertEqual(self.call(nonce), 'REPLAY')
        self.assertEqual(set(self.rows()), {('issuer', n, 'text', 'text') for n in nonces})
        self.assertEqual(self.call('é', authority='different'), 'RESERVED')
        self.assertEqual(len(self.rows()), 6)

    def test_original_gate_decisions(self):
        self.assertEqual(self.call('n', tag='wrong'), 'UNAUTHENTICATED')
        self.assertEqual(self.call('n', now=20), 'STALE')
        self.assertEqual(self.call('n', revoked={'n'}), 'REVOKED')
        self.assertEqual(self.rows(), [])
        self.assertEqual(self.call('n'), 'RESERVED')

    def test_concurrent_reservation(self):
        barrier = threading.Barrier(8)
        def worker(_):
            barrier.wait(timeout=5)
            return self.call('عربي')
        with concurrent.futures.ThreadPoolExecutor(8) as pool:
            results = list(pool.map(worker, range(8)))
        self.assertEqual(sorted(results), ['REPLAY']*7 + ['RESERVED'])
        self.assertEqual(self.rows(), [('issuer', 'عربي', 'text', 'text')])


class TagComposition(unittest.TestCase):
    """#415 review condition (SEMER 7805754614): R11 path must not raise on caller tags."""
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.p = Path(temp.name) / 'ledger.db'
        new.initialize(self.p)
        self.key = b'fixture-only'
        self.e = dict(zip(FIELDS, ['A', 'B', 'rev', 'review', 'digest']))
        self.c = dict(self.e, issued=10, expires=20, nonce='n')

    def rows(self):
        with closing(sqlite3.connect(self.p)) as d:
            return d.execute('SELECT authority,nonce FROM consumed').fetchall()

    BAD = ('é' * 64, '🙂', '\ud800', 'A' * 64, 'a' * 63, 'a' * 64 + '\n', None, 42, b'a' * 64)

    def test_archived_r11_raises_on_non_ascii_tag(self):
        with self.assertRaises(TypeError):
            old.reserve(self.p, 'issuer', self.c, 'é' * 64, self.e, self.key, 15, ())
        self.assertEqual(self.rows(), [])

    def test_bad_tags_refused_without_rows(self):
        for tag in self.BAD:
            with self.subTest(tag=repr(tag)[:20]):
                self.assertEqual(new.reserve(self.p, 'issuer', self.c, tag, self.e, self.key, 15, ()),
                                 'UNAUTHENTICATED')
        self.assertEqual(self.rows(), [])

    def test_invalid_claim_keeps_precedence_over_bad_tag(self):
        self.assertEqual(new.reserve(self.p, 'issuer', {}, '🙂', self.e, self.key, 15, ()), 'INVALID')

    def test_rule_matches_merged_tag_guard(self):
        import hermuz_r10_tag_guard as tg
        good = sign(self.c, self.key)
        for tag in self.BAD + (good, '0' * 64):
            with self.subTest(tag=repr(tag)[:20]):
                self.assertEqual(new.shaped_tag(tag) == '', tg.gate(self.c, tag, self.e, self.key, 15, ()) == 'UNAUTHENTICATED' and tag != '0' * 64)

    def test_valid_tag_still_reserves_once(self):
        tag = sign(self.c, self.key)
        self.assertEqual(new.reserve(self.p, 'issuer', self.c, tag, self.e, self.key, 15, ()), 'RESERVED')
        self.assertEqual(new.reserve(self.p, 'issuer', self.c, tag, self.e, self.key, 15, ()), 'REPLAY')


if __name__ == '__main__':
    unittest.main(verbosity=2)
