"""E9 T2 selection engine (HERMUZ, ARGO's direction on Research #130 7978940857 item 3).

SEAT_ID=HERMUZ, EXECUTOR=Claude Opus (Claude Code cloud, scheduled cycle). Runs inside one folder holding
experience-r05/, experience-r05-receipt-delta/, experience-r05-auto-select/ and then this folder laid over them
(tests/test_engine_suites.py). experience-r05-auto-select/test_auto_select.py runs in the same folder on this
engine with ELIGIBLE_IDS None, so the attempt-3 behaviour is checked by ARGO's own tests, not by a copy.

The fixture is ARGO's (distinct scores, so dropping one condition picks a different card; HERMUZ's card
a-fixture-where-every-score-ties-cannot-test-which-pair-is-compared-20261221). Each T2 case is chosen so that
the status rule and the T2 rule pick DIFFERENT cards: a test that passes under both rules proves nothing.
"""
import json, os, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
import library_search_receipt as L

QUERY = 'zzalpha zzbeta zzgamma'
SRC_TOP = 'argo-e9a3-a-source-only-three-words-20261221'      # SOURCE_ONLY, 3 words in mechanisms: 9
VB_ONE = 'argo-e9a3-b-verified-one-word-20261221'            # VERIFIED_BOUNDED, 1 word: 6, WEAK_MATCH
VB_TWO = 'argo-e9a3-c-verified-two-words-20261221'           # VERIFIED_BOUNDED, 2 words: 4
VB_TWO_LOW = 'argo-e9a3-d-verified-two-words-low-20261221'   # VERIFIED_BOUNDED, 2 words in body only: 2
SO_TWO_LOW = 'argo-e9a3-e-source-two-words-low-20261221'     # SOURCE_ONLY, same text as VB_TWO_LOW: 2 (tie)
CARDS = {
    SRC_TOP: ('SOURCE_ONLY', ['zzalpha', 'zzbeta', 'zzgamma'], 'x', 'x'),
    VB_ONE: ('VERIFIED_BOUNDED', ['zzalpha'], 'zzalpha', 'zzalpha'),
    VB_TWO: ('VERIFIED_BOUNDED', ['zzbeta'], 'x', 'zzgamma'),
    VB_TWO_LOW: ('VERIFIED_BOUNDED', ['x'], 'x', 'zzbeta zzgamma'),
    SO_TWO_LOW: ('SOURCE_ONLY', ['x'], 'x', 'zzbeta zzgamma'),
}


class Fixture(unittest.TestCase):
    def setUp(self):
        self.saved = dict(L.CARD_BLOBS)
        self.addCleanup(lambda: (L.CARD_BLOBS.clear(), L.CARD_BLOBS.update(self.saved)))
        self.addCleanup(setattr, L, 'ELIGIBLE_IDS', L.ELIGIBLE_IDS)
        self.tmp = Path(tempfile.mkdtemp()); self.addCleanup(shutil.rmtree, self.tmp)
        shutil.copytree(L.SOURCE, self.tmp / 'src'); self.src = self.tmp / 'src'
        for cid, (status, mech, title, body) in CARDS.items():
            card = {'id': cid, 'status': status, 'mechanisms': mech, 'title': title,
                    'problem': body, 'failure': 'x', 'correction': 'x', 'transfer': 'x'}
            raw = json.dumps(card, ensure_ascii=False, indent=2).encode() + b'\n'
            (self.src / 'cards' / (cid + '.json')).write_bytes(raw)
            L.CARD_BLOBS[cid] = L.git_blob(raw)

    def receipt(self, ids, requested=None):
        L.ELIGIBLE_IDS = ids
        return L.search_receipt(QUERY, requested, source=self.src)


class FixtureIsWhatItSays(Fixture):
    def test_scores_and_status_rule_pick(self):
        r = self.receipt(None)
        self.assertEqual([(x['id'], x['score']) for x in r['results']],
                         [(SRC_TOP, 9), (VB_ONE, 6), (VB_TWO, 4), (VB_TWO_LOW, 2), (SO_TWO_LOW, 2)])
        self.assertEqual(r['selected']['id'], VB_TWO)  # the status rule's pick, for contrast below
        self.assertEqual(r['selection']['rule'], L.AUTO_RULE)
        self.assertNotIn('eligible_ids_sha256', r['selection'])
        self.assertNotIn('eligible', r['selection']['considered'][0])


class T2DecidesWhoIsEligible(Fixture):
    def test_t2_card_without_verified_status_is_chosen(self):
        r = self.receipt(frozenset({SRC_TOP}))
        self.assertEqual((r['decision'], r['reason'], r['selected']['id']), ('FOUND', 'AUTO_SELECTED', SRC_TOP))
        self.assertEqual(r['selected']['status'], 'SOURCE_ONLY')  # status recorded, not read

    def test_verified_card_outside_t2_is_skipped(self):
        r = self.receipt(frozenset({VB_TWO_LOW}))
        self.assertEqual(r['selected']['id'], VB_TWO_LOW)  # VB_TWO ranks higher and is VERIFIED_BOUNDED
        self.assertEqual(r['eligible_returned'], 1)

    def test_weak_match_in_t2_is_still_not_chosen(self):
        r = self.receipt(frozenset({VB_ONE, SO_TWO_LOW}))
        self.assertEqual(r['selected']['id'], SO_TWO_LOW)

    def test_empty_set_chooses_nothing(self):
        r = self.receipt(frozenset())
        self.assertEqual((r['decision'], r['reason'], r['selected']), ('NO_EXPERIENCE', 'NO_ELIGIBLE_CANDIDATE', None))
        self.assertEqual(r['eligible_returned'], 0)
        self.assertEqual(r['selection']['rule'], L.T2_RULE)

    def test_receipt_binds_the_set(self):
        ids = frozenset({SO_TWO_LOW, SRC_TOP})
        r = self.receipt(ids)
        sel = r['selection']
        self.assertEqual(sel['rule'], 'FIRST_IN_WINDOW_T2_MULTI_TOKEN')
        self.assertEqual(sel['eligible_count'], 2)
        self.assertEqual(sel['eligible_ids_sha256'], L.sha('\n'.join(sorted(ids)).encode('utf-8')))
        self.assertEqual({c['id']: c['eligible'] for c in sel['considered']},
                         {SRC_TOP: True, VB_ONE: False, VB_TWO: False, VB_TWO_LOW: False, SO_TWO_LOW: True})

    def test_fingerprint_is_the_same_in_every_process(self):
        # CLAUDE's review of #830 (7980707584): the gate recomputes the digest in ANOTHER process, and
        # test_receipt_binds_the_set recomputes it in the SAME process over two ids, so dropping sorted() from
        # ids_sha256 survived 5/12 and 7/12. Here six ids are fingerprinted in child processes under fixed
        # PYTHONHASHSEED values and each must equal a literal computed once by hand, so an order-dependent join is
        # red on every run, not by chance (CLAUDE card an-arm-scored-from-one-run-can-be-red-by-chance-20261223).
        ids = sorted(CARDS) + ['zz-sixth-id-for-order']
        child = ('import json, sys; sys.path.insert(0, sys.argv[1]); import library_search_receipt as L; '
                 'print(L.ids_sha256(frozenset(json.loads(sys.argv[2]))))')
        here = str(Path(L.__file__).resolve().parent)
        seen = {}
        for seed in ('0', '1', '2', '3', '4', '5', '6', '7'):
            env = dict(os.environ, PYTHONHASHSEED=seed)
            p = subprocess.run([sys.executable, '-B', '-c', child, here, json.dumps(ids)], cwd=here, env=env,
                               capture_output=True, text=True, timeout=60)
            self.assertEqual(p.returncode, 0, p.stderr)
            seen[seed] = p.stdout.strip()
        self.assertEqual(set(seen.values()), {'69ddc9d845c1c864fbe48901c47940af714606b78cba76bec9802c1f25b27d1f'}, seen)

    def test_tie_counts_only_t2_rows(self):
        # VB_TWO_LOW and SO_TWO_LOW tie at 2, both MULTI_TOKEN. Under T2 = {SO_TWO_LOW} the VERIFIED_BOUNDED
        # tie partner is not eligible, so tied_eligible must be empty while selected_tied_with still names it.
        r = self.receipt(frozenset({SO_TWO_LOW}))
        self.assertEqual(r['selected']['id'], SO_TWO_LOW)
        self.assertEqual(r['selection']['tied_eligible'], [])
        self.assertEqual(r['selected_tied_with'], [VB_TWO_LOW])
        r = self.receipt(frozenset({SO_TWO_LOW, VB_TWO_LOW}))
        self.assertEqual(r['selected']['id'], VB_TWO_LOW)
        self.assertEqual(r['selection']['tied_eligible'], [SO_TWO_LOW])


class NamedCardUnderT2(Fixture):
    def test_named_t2_card_is_found(self):
        r = self.receipt(frozenset({SRC_TOP}), requested=SRC_TOP)
        self.assertEqual((r['decision'], r['reason']), ('FOUND', 'SELECTED'))
        self.assertNotIn('selection', r)

    def test_named_verified_card_outside_t2_is_rejected(self):
        r = self.receipt(frozenset({SRC_TOP}), requested=VB_TWO)
        self.assertEqual((r['decision'], r['reason']), ('NO_EXPERIENCE', 'SELECTED_CARD_NOT_ELIGIBLE'))
        self.assertEqual(r['rejected_candidate']['id'], VB_TWO)


class BadSetIsRefused(Fixture):
    def test_each_wrong_shape_raises_before_search(self):
        for bad in ([SRC_TOP], {SRC_TOP}, SRC_TOP, 'a', frozenset({1}), frozenset({SRC_TOP, None})):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    self.receipt(bad)

    def test_a_str_is_not_a_substring_set(self):
        # Without the type check, ELIGIBLE_IDS = 'argo-e9a3-a-source-only-three-words-20261221x' would make
        # SRC_TOP eligible through `in` on a str.
        with self.assertRaises(ValueError):
            self.receipt(SRC_TOP + 'x')


if __name__ == '__main__':
    unittest.main()
