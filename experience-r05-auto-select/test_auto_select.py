"""E9 attempt 3 engine change: automatic card selection (route (a), SEMER #742 7916370637).

SEAT_ID=ARGO, EXECUTOR=Claude Opus (Claude Code cloud), scheduled patrol. Runs inside one folder holding
experience-r05/, then experience-r05-receipt-delta/, then this folder laid over them (tests/test_engine_suites.py).
One class per HERMUZ item (#742 7916227360). The fixture gives every card a different score, so each
mutation that drops one condition of the rule (status, strength, first-in-window) picks a different card
(HERMUZ's card a-fixture-where-every-score-ties-cannot-test-which-pair-is-compared-20261221).
"""
import json, shutil, sqlite3, tempfile, unittest
from pathlib import Path
import library_search_receipt as L
from runtime import Runtime, encode, digest

QUERY = 'zzalpha zzbeta zzgamma'
# score = 3*mechanisms + 2*title + 1*body, each a set of shared query words (search.py).
SRC_TOP = 'argo-e9a3-a-source-only-three-words-20261221'      # SOURCE_ONLY, 3 words in mechanisms: 9
VB_ONE = 'argo-e9a3-b-verified-one-word-20261221'            # VERIFIED_BOUNDED, 1 word everywhere: 6
VB_TWO = 'argo-e9a3-c-verified-two-words-20261221'           # VERIFIED_BOUNDED, 2 words: 3 + 1 = 4
VB_TWO_LOW = 'argo-e9a3-d-verified-two-words-low-20261221'   # VERIFIED_BOUNDED, 2 words in body only: 2
CARDS = {
    SRC_TOP: ('SOURCE_ONLY', ['zzalpha', 'zzbeta', 'zzgamma'], 'x', 'x'),
    VB_ONE: ('VERIFIED_BOUNDED', ['zzalpha'], 'zzalpha', 'zzalpha'),
    VB_TWO: ('VERIFIED_BOUNDED', ['zzbeta'], 'x', 'zzgamma'),
    VB_TWO_LOW: ('VERIFIED_BOUNDED', ['x'], 'x', 'zzbeta zzgamma'),
}


class Fixture(unittest.TestCase):
    extra = {}

    def setUp(self):
        self.saved = dict(L.CARD_BLOBS)
        self.addCleanup(lambda: (L.CARD_BLOBS.clear(), L.CARD_BLOBS.update(self.saved)))
        self.tmp = Path(tempfile.mkdtemp()); self.addCleanup(shutil.rmtree, self.tmp)
        shutil.copytree(L.SOURCE, self.tmp / 'src'); self.src = self.tmp / 'src'
        for cid, (status, mech, title, body) in {**CARDS, **self.extra}.items():
            card = {'id': cid, 'status': status, 'mechanisms': mech, 'title': title,
                    'problem': body, 'failure': 'x', 'correction': 'x', 'transfer': 'x'}
            raw = json.dumps(card, ensure_ascii=False, indent=2).encode() + b'\n'
            (self.src / 'cards' / (cid + '.json')).write_bytes(raw)
            L.CARD_BLOBS[cid] = L.git_blob(raw)

    def receipt(self, query=QUERY, requested=None):
        return L.search_receipt(query, requested, source=self.src)


class FixtureIsWhatItSays(Fixture):
    def test_four_distinct_scores_in_rank_order(self):
        r = self.receipt()
        self.assertEqual([(x['id'], x['score']) for x in r['results']],
                         [(SRC_TOP, 9), (VB_ONE, 6), (VB_TWO, 4), (VB_TWO_LOW, 2)])
        by = {c['id']: c for c in r['selection']['considered']}
        self.assertEqual(by[VB_ONE]['match_strength'], 'WEAK_MATCH')
        self.assertEqual(by[VB_TWO]['match_strength'], 'MULTI_TOKEN')
        self.assertEqual(by[VB_TWO_LOW]['match_strength'], 'MULTI_TOKEN')


class Item1NamedCardUnchanged(Fixture):
    """With a card named, nothing about selection appears and the delta's fields keep their meaning.
    Byte-for-byte equality with the delta module is checked in tests/test_e9_auto_select_parity.py."""
    def test_named_source_only_card_is_still_rejected(self):
        r = self.receipt(requested=SRC_TOP)
        self.assertEqual((r['decision'], r['reason']), ('NO_EXPERIENCE', 'SELECTED_CARD_NOT_ELIGIBLE'))
        self.assertNotIn('selection', r)
        self.assertEqual(r['requested_id'], SRC_TOP)

    def test_named_weak_card_is_still_found(self):
        r = self.receipt(requested=VB_ONE)
        self.assertEqual((r['decision'], r['reason'], r['match_strength']), ('FOUND', 'SELECTED', 'WEAK_MATCH'))
        self.assertNotIn('selection', r)


class Item3RuleReadsTheWindow(Fixture):
    def test_auto_picks_first_verified_multi_token(self):
        r = self.receipt()
        self.assertEqual((r['decision'], r['reason']), ('FOUND', 'AUTO_SELECTED'))
        self.assertEqual(r['selected']['id'], VB_TWO)
        self.assertIsNone(r['requested_id'])
        self.assertIsNone(r['rejected_candidate'])
        self.assertEqual(r['selection']['mode'], 'AUTO')
        self.assertEqual(r['selection']['rule'], 'FIRST_IN_WINDOW_VERIFIED_BOUNDED_MULTI_TOKEN')
        self.assertEqual(r['selection']['selected_id'], VB_TWO)
        self.assertEqual(r['match_strength'], 'MULTI_TOKEN')
        self.assertEqual(r['relevance'], 'NOT_ASSESSED')

    def test_considered_lists_the_window_in_rank_order(self):
        r = self.receipt()
        self.assertEqual([c['id'] for c in r['selection']['considered']], [x['id'] for x in r['results']])


class Item3NothingPastTheWindow(Fixture):
    """Five higher-scoring cards that fail the rule push the only qualifying card to rank 6."""
    extra = {'argo-e9a3-w%d-weak-filler-20261221' % i: ('VERIFIED_BOUNDED', ['zzalpha'], 'zzalpha', 'zzalpha')
             for i in range(1, 5)}

    def test_card_cut_from_the_window_is_never_chosen(self):
        r = self.receipt()
        ids = [x['id'] for x in r['results']]
        self.assertNotIn(VB_TWO, ids)
        self.assertEqual((r['decision'], r['reason']), ('NO_EXPERIENCE', 'NO_ELIGIBLE_CANDIDATE'))
        self.assertIsNone(r['selection']['selected_id'])


class Item5TieIsReportedNotResolved(Fixture):
    TWIN = 'argo-e9a3-c2-verified-two-words-twin-20261221'
    TIED_SOURCE = 'argo-e9a3-c3-source-only-tied-20261221'   # same score 4, fails the status condition
    extra = {TWIN: ('VERIFIED_BOUNDED', ['zzbeta'], 'x', 'zzgamma'),
             TIED_SOURCE: ('SOURCE_ONLY', ['zzbeta'], 'x', 'zzgamma')}

    def test_tied_eligible_named_and_decision_unchanged(self):
        r = self.receipt()
        self.assertEqual(r['selected']['id'], VB_TWO)          # id breaks the score tie in search.py
        self.assertEqual(r['decision'], 'FOUND')
        # Only the tied row that also meets the rule; the SOURCE_ONLY row of the same score is not eligible.
        self.assertEqual(r['selection']['tied_eligible'], [self.TWIN])
        self.assertEqual(r['selected_tied_with'], sorted([self.TWIN, self.TIED_SOURCE]))

    def test_no_tie_reports_empty(self):
        for cid in (self.TWIN, self.TIED_SOURCE):
            L.CARD_BLOBS.pop(cid)
            (self.src / 'cards' / (cid + '.json')).unlink()
        self.assertEqual(self.receipt()['selection']['tied_eligible'], [])


class Item5WeakTwinIsNotTiedEligible(Fixture):
    """HERMUZ #785 7919848928 note 1: a VERIFIED_BOUNDED twin with the same score but one query word breaks
    only the strength condition, so dropping that condition from tied_eligible turns this red."""
    WT = 'argo-e9a3-c4-verified-one-word-tied-20261221'   # mech zzbeta (3) + body zzbeta (1) = 4, one word
    extra = {WT: ('VERIFIED_BOUNDED', ['zzbeta'], 'x', 'zzbeta')}

    def test_weak_twin_is_tied_but_not_eligible(self):
        r = self.receipt()
        self.assertEqual(r['selected']['id'], VB_TWO)
        self.assertEqual(r['selected_tied_with'], [self.WT])
        self.assertEqual(r['selection']['tied_eligible'], [])


class Item6NoEligibleCard(Fixture):
    def test_only_source_only_and_weak_rows(self):
        r = self.receipt('zzalpha')
        self.assertEqual((r['decision'], r['reason']), ('NO_EXPERIENCE', 'NO_ELIGIBLE_CANDIDATE'))
        self.assertGreater(r['eligible_returned'], 0)          # a verified card came back, but weak
        self.assertIsNone(r['selected'])

    def test_no_rows_at_all(self):
        r = self.receipt('qzjxv_argo_e9a3_absent')
        self.assertEqual((r['decision'], r['reason']), ('NO_EXPERIENCE', 'NO_CANDIDATES'))


class EngineRun(Fixture):
    """Items 2 and 6 through Runtime.run: the key's absence is the only way into automatic mode, and
    NO_EXPERIENCE dispatches nothing."""
    def run_engine(self, payload):
        db = self.tmp / 'r.sqlite'
        L.search_receipt.__defaults__ = (self.src,)
        self.addCleanup(setattr, L.search_receipt, '__defaults__', (L.ROOT / 'witness/thoth_full_search_witness',))
        r = Runtime(str(db)); self.addCleanup(r.close)
        r.enqueue('t', 'argo', 'build', payload)
        return r, r.run('argo', 1)

    def events(self, r, kind):
        return [json.loads(d) for (d,) in r.db.execute('SELECT data FROM events WHERE task=? AND kind=?', ('t', kind))]

    def test_absent_key_auto_selects_and_runs(self):
        r, out = self.run_engine({'n': 2, 'experience_query': QUERY})
        self.assertEqual(out, 'DONE')
        (rec,) = self.events(r, 'EXPERIENCE_DECISION_V1')
        self.assertEqual((rec['selection']['selected_id'], rec['requested_id']), (VB_TWO, None))
        self.assertEqual(len(self.events(r, 'WORKER_DISPATCH_BOUNDARY_COMMITTED')), 1)
        child = r.db.execute("SELECT payload FROM tasks WHERE id='t/verify'").fetchone()[0]
        self.assertEqual(json.loads(child), {'n': 2, 'value': 4, 'experience_query': QUERY})

    def test_none_value_is_automatic_too(self):
        r, out = self.run_engine({'n': 2, 'experience_query': QUERY, 'experience_card': None})
        self.assertEqual(out, 'DONE')

    def test_blank_or_wrong_type_card_is_refused_not_automatic(self):
        for bad in ('', '   ', 0, False, []):
            with self.subTest(card=bad):
                tmp = Path(tempfile.mkdtemp()); self.addCleanup(shutil.rmtree, tmp)
                rt = Runtime(str(tmp / 'r.sqlite')); self.addCleanup(rt.close)
                rt.enqueue('t', 'argo', 'build', {'n': 2, 'experience_query': QUERY, 'experience_card': bad})
                with self.assertRaisesRegex(ValueError, 'invalid task-bound search policy'):
                    rt.run('argo', 1)

    def test_no_eligible_card_dispatches_nothing(self):
        r, out = self.run_engine({'n': 2, 'experience_query': 'zzalpha'})
        self.assertEqual(out, 'NO_EXPERIENCE')
        self.assertEqual(r.status('t'), 'NO_EXPERIENCE')
        self.assertEqual(self.events(r, 'WORKER_DISPATCH_BOUNDARY_COMMITTED'), [])
        (rec,) = self.events(r, 'EXPERIENCE_DECISION_V1')
        self.assertEqual(rec['reason'], 'NO_ELIGIBLE_CANDIDATE')
        self.assertIsNone(r.db.execute("SELECT 1 FROM tasks WHERE id='t/verify'").fetchone())


if __name__ == '__main__':
    unittest.main()
