import unittest
from hermuz_r10 import FIELDS, sign, gate as old_gate
from hermuz_r10_tag_guard import gate


class TagBoundary(unittest.TestCase):
    def setUp(self):
        self.key = b'fixture-only'
        self.expected = dict(zip(FIELDS, ['a', 'b', 'h', 'review', 'e']))
        self.claim = dict(self.expected, issued=10, expires=20, nonce='n')

    def call(self, fn, tag, claim=None, now=15, revoked=()):
        return fn(self.claim if claim is None else claim, tag,
                  self.expected, self.key, now, revoked)

    def test_original_defect(self):
        for tag in ('é' * 64, '🙂', '\ud800'):
            with self.subTest(tag=tag), self.assertRaises(TypeError):
                self.call(old_gate, tag)

    def test_reject_malformed(self):
        for tag in ('é' * 64, '🙂', '\ud800', '', 'bad', '0'*64,
                    'A'*64, 'a'*63, 'a'*65, 'a'*64+'\n', None, 42, b'a'*64):
            with self.subTest(tag=tag):
                self.assertEqual(self.call(gate, tag), 'UNAUTHENTICATED')

    def test_claim_precedence(self):
        self.assertEqual(self.call(gate, '🙂', {}), 'INVALID')

    def test_valid_and_other_decisions(self):
        tag = sign(self.claim, self.key)
        self.assertEqual(self.call(gate, tag), 'ELIGIBLE')
        self.assertEqual(self.call(gate, tag, now=20), 'STALE')
        self.assertEqual(self.call(gate, tag, revoked={'n'}), 'REVOKED')
        wrong = dict(self.claim, target='other')
        self.assertEqual(self.call(gate, sign(wrong, self.key), wrong), 'MISMATCH')


if __name__ == '__main__':
    unittest.main(verbosity=2)
