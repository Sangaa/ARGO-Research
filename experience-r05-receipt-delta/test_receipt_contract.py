"""Receipt-contract delta tests (THOTH findings 1 and 2 on Research #532 head 557aa1b3).

SEAT_ID=ARGO, EXECUTOR=Claude Opus 5.5 (Claude Code cloud). Runs inside a copy of experience-r05/
with this delta's library_search_receipt.py laid over it.
"""
import json, shutil, tempfile, unittest
from pathlib import Path
import library_search_receipt as L

HIT = 'a-guard-that-coerces-its-input-can-invert-what-it-guards-20261201'
OTHER = 'handoff-readback-is-not-behavioral-transfer-20261128'
QUERY = 'truthiness coercion guard'

class Contract(unittest.TestCase):
    def setUp(self):
        self.saved = dict(L.CARD_BLOBS)
        self.addCleanup(lambda: (L.CARD_BLOBS.clear(), L.CARD_BLOBS.update(self.saved)))

    def test_pinned_pair_keeps_its_label(self):
        r = L.search_receipt(QUERY, HIT)
        self.assertEqual(r['corpus_scope'], 'TWO_PINNED_PUBLIC_CARDS')
        self.assertEqual(len(r['corpus_manifest']), 2)
        self.assertEqual((r['library_revision'], r['library_revision_verified']), (L.REV, True))
        self.assertEqual(r['decision'], 'FOUND')
        self.assertEqual(r['returned_count'], len(r['results']))
        self.assertEqual(r['eligible_returned'],
                         sum(1 for x in r['results'] if x['status'] == 'VERIFIED_BOUNDED'))

    def test_swapped_corpus_is_labelled_by_what_was_loaded(self):
        # Finding 1: a caller widens CARD_BLOBS (as THOTH's live-corpus probe did).
        tmp = Path(tempfile.mkdtemp()); self.addCleanup(shutil.rmtree, tmp)
        shutil.copytree(L.SOURCE, tmp / 'src')
        card = json.loads((tmp / 'src/cards' / (OTHER + '.json')).read_bytes())
        card['id'] = 'argo-delta-third-card-20261218'
        raw = json.dumps(card, ensure_ascii=False, indent=2).encode() + b'\n'
        (tmp / 'src/cards' / (card['id'] + '.json')).write_bytes(raw)
        L.CARD_BLOBS[card['id']] = L.git_blob(raw)
        r = L.search_receipt(QUERY, HIT, source=tmp / 'src')
        self.assertEqual(len(r['corpus_manifest']), 3)
        self.assertEqual(r['corpus_scope'], 'CALLER_CARDS:3')
        # MAAT's #597 limit: a corpus the caller chose must not claim the pinned Library revision.
        self.assertEqual((r['library_revision'], r['library_revision_verified']), ('UNVERIFIED', False))
        self.assertEqual(r['decision'], 'FOUND')

    def test_named_card_absent_is_not_nothing_found(self):
        # Finding 2: named card missing while eligible cards came back.
        r = L.search_receipt(QUERY + ' handoff readback', 'argo-delta-card-that-does-not-exist')
        self.assertEqual(r['decision'], 'NO_EXPERIENCE')          # engine semantics unchanged
        self.assertEqual(r['reason'], 'SELECTED_CARD_NOT_RETRIEVED')
        self.assertGreater(r['eligible_returned'], 0)
        self.assertEqual(r['returned_count'], len(r['results']))

    def test_no_candidates_reports_zero(self):
        r = L.search_receipt('zzqqxxnomatchtoken', HIT)
        self.assertEqual(r['reason'], 'NO_CANDIDATES')
        self.assertEqual((r['returned_count'], r['eligible_returned']), (0, 0))

    def test_label_cannot_claim_the_pair_for_a_different_manifest(self):
        self.assertEqual(L.corpus_scope_of({'cards/x.json': {'git_blob': 'ab'}}), 'CALLER_CARDS:1')
        pinned = {'cards/'+c+'.json': {'git_blob': b} for c, b in L.PINNED_PAIR}
        self.assertEqual(L.corpus_scope_of(pinned), 'TWO_PINNED_PUBLIC_CARDS')
        wrong_blob = dict(pinned); k = sorted(wrong_blob)[0]; wrong_blob[k] = {'git_blob': '0'*40}
        self.assertEqual(L.corpus_scope_of(wrong_blob), 'CALLER_CARDS:2')

class MatchStrength(unittest.TestCase):
    """E5 (r5): THOTH's card a-found-decision-on-an-unnamed-query-is-not-relevance-20261218 and
    HORUS R26. The receipt carries how strongly the selected card matched; FOUND keeps meaning
    'matched' (runtime policy unchanged) and relevance is never asserted by the gate."""
    def test_one_token_found_is_weak_and_relevance_unassessed(self):
        r = L.search_receipt('guard', HIT)
        self.assertEqual(r['decision'], 'FOUND')                  # engine semantics unchanged
        self.assertEqual(r['selected_matched'], ['guard'])
        self.assertEqual(r['matched_query_words'], ['guard'])
        self.assertEqual(r['match_strength'], 'WEAK_MATCH')
        self.assertEqual(r['min_match_tokens'], 2)
        self.assertEqual(r['relevance'], 'NOT_ASSESSED')
        self.assertEqual(r['version'], 7)

    def test_two_tokens_is_the_boundary(self):
        r = L.search_receipt('coercion guard', HIT)
        self.assertEqual(r['selected_matched'], ['coercion', 'guard'])
        self.assertEqual(r['match_strength'], 'MULTI_TOKEN')

    def test_multi_token_is_still_not_relevance(self):
        r = L.search_receipt(QUERY, HIT)
        self.assertEqual(r['selected_matched'], ['coercion', 'guard', 'truthiness'])
        self.assertEqual(r['match_strength'], 'MULTI_TOKEN')
        self.assertEqual(r['relevance'], 'NOT_ASSESSED')

    def test_no_selection_has_no_strength_even_when_other_rows_matched(self):
        r = L.search_receipt(QUERY + ' handoff readback', 'argo-delta-card-that-does-not-exist')
        self.assertGreater(r['returned_count'], 0)
        self.assertEqual((r['match_strength'], r['selected_matched']), (None, []))
        self.assertEqual(r['relevance'], 'NOT_ASSESSED')

    def test_repeated_token_counts_once(self):
        sel = {'matched': ['log']}
        self.assertEqual(L.match_strength_of(sel, ['log', 'log']), 'WEAK_MATCH')
        self.assertEqual(L.match_strength_of(sel, ['log', 'order']), 'MULTI_TOKEN')
        self.assertIsNone(L.match_strength_of(None, ['log', 'order']))

class ArabicQueryWords(unittest.TestCase):
    """r6, MAAT's review of #691 (7896237247): one Arabic word with the article came back as
    ['الدمج','دمج'] (article layer) or with '@c3' (alias layer) and counted MULTI_TOKEN. The
    rule counts query words, so each case below is one word, or two, whatever the expansion.
    The pinned pair has no Arabic, so a caller corpus with one synthetic card is used, as
    THOTH's and MAAT's probes did; its label is CALLER_CARDS, never the pinned pair."""
    CARD = 'argo-r6-arabic-word-count-fixture-20261221'
    def setUp(self):
        self.saved = dict(L.CARD_BLOBS)
        self.addCleanup(lambda: (L.CARD_BLOBS.clear(), L.CARD_BLOBS.update(self.saved)))
        self.tmp = Path(tempfile.mkdtemp()); self.addCleanup(shutil.rmtree, self.tmp)
        shutil.copytree(L.SOURCE, self.tmp / 'src'); self.src = self.tmp / 'src'
        card = {'id': self.CARD, 'status': 'VERIFIED_BOUNDED',
                'mechanisms': ['الدمج', 'دمج', 'المراجعة', 'مراجعة', 'الاختبار', 'اختبار'],
                'title': 'بطاقة اختبار لعد الكلمات', 'problem': 'x', 'failure': 'x',
                'correction': 'x', 'transfer': 'x'}
        raw = json.dumps(card, ensure_ascii=False, indent=2).encode() + b'\n'
        (self.src / 'cards' / (self.CARD + '.json')).write_bytes(raw)
        L.CARD_BLOBS[self.CARD] = L.git_blob(raw)

    def receipt(self, query):
        r = L.search_receipt(query, self.CARD, source=self.src)
        self.assertEqual((r['decision'], r['corpus_scope']), ('FOUND', 'CALLER_CARDS:3'))
        self.assertEqual(r['relevance'], 'NOT_ASSESSED')
        return r

    def test_one_word_with_article_is_weak(self):
        r = self.receipt('الدمج')
        self.assertEqual(r['selected_matched'], ['الدمج', 'دمج'])   # MAAT's expansion, still recorded
        self.assertEqual(r['matched_query_words'], ['الدمج'])
        self.assertEqual(r['match_strength'], 'WEAK_MATCH')

    def test_two_words_with_article_are_multi(self):
        r = self.receipt('الدمج المراجعة')
        self.assertEqual(r['matched_query_words'], ['الدمج', 'المراجعة'])
        self.assertEqual(r['match_strength'], 'MULTI_TOKEN')

    def test_concept_marker_never_counts_on_its_own(self):
        r = self.receipt('الاختبار')
        self.assertIn('@c3', r['selected_matched'])
        self.assertEqual(r['matched_query_words'], ['الاختبار'])
        self.assertEqual(r['match_strength'], 'WEAK_MATCH')

    def test_article_pair_inside_the_query_folds_to_one_word(self):
        r = self.receipt('دمج الدمج')
        self.assertEqual(r['matched_query_words'], ['الدمج'])
        self.assertEqual(r['match_strength'], 'WEAK_MATCH')

    def test_two_words_of_one_alias_concept_fold_to_one(self):
        # فحص is not in the card; it reaches it only through the shared concept @c3.
        r = self.receipt('اختبار فحص')
        self.assertEqual(r['matched_query_words'], ['اختبار'])
        self.assertEqual(r['match_strength'], 'WEAK_MATCH')

    def test_absent_query_word_does_not_count(self):
        # r7, HERMUZ on #704 (7897120497): every query above uses words the card has, so the
        # skip for an absent word had no test (Library card a-fixture-of-present-words-cannot-
        # test-the-skip-for-absent-ones-20261221). Without the skip, 'غائب' is counted too.
        r = self.receipt('الدمج غائب')
        self.assertEqual(r['matched_query_words'], ['الدمج'])
        self.assertEqual(r['match_strength'], 'WEAK_MATCH')

class TieAtPick(unittest.TestCase):
    """r7: THOTH's observation 1 on #695 and SEMER's E9 field 5. search.py breaks score ties by
    card id, so with seven cards of one score the top-5 window is decided by the names alone.
    The receipt must say so: the cut row, the edge tie, and every tie that touches the pick."""
    IDS = ['argo-r7-tie-card-%d-20261221' % i for i in range(1, 8)]
    def setUp(self):
        self.saved = dict(L.CARD_BLOBS)
        self.addCleanup(lambda: (L.CARD_BLOBS.clear(), L.CARD_BLOBS.update(self.saved)))
        self.tmp = Path(tempfile.mkdtemp()); self.addCleanup(shutil.rmtree, self.tmp)
        shutil.copytree(L.SOURCE, self.tmp / 'src'); self.src = self.tmp / 'src'
        for cid in self.IDS:
            card = {'id': cid, 'status': 'VERIFIED_BOUNDED', 'mechanisms': ['zzedgeword'],
                    'title': 'tie fixture', 'problem': 'x', 'failure': 'x',
                    'correction': 'x', 'transfer': 'x'}
            raw = json.dumps(card, ensure_ascii=False, indent=2).encode() + b'\n'
            (self.src / 'cards' / (cid + '.json')).write_bytes(raw)
            L.CARD_BLOBS[cid] = L.git_blob(raw)

    def receipt(self, requested):
        return L.search_receipt('zzedgeword', requested, source=self.src)

    def test_window_keeps_five_and_names_the_cut_row(self):
        r = self.receipt(self.IDS[0])
        self.assertEqual([x['id'] for x in r['results']], self.IDS[:5])
        self.assertEqual(r['returned_count'], 5)
        self.assertEqual(r['beyond_window']['id'], self.IDS[5])
        self.assertEqual(r['results'][-1]['next_score'], r['beyond_window']['score'])
        self.assertTrue(r['window_edge_tie'])

    def test_pick_at_the_edge_entered_on_a_tie(self):
        r = self.receipt(self.IDS[4])
        self.assertEqual(r['decision'], 'FOUND')
        self.assertTrue(r['selected_entered_on_tie'])
        # r8 (THOTH #724 F2): every tied card, not only the first cut one. r7 pinned the truncated list.
        self.assertEqual(r['selected_tied_with'], sorted(self.IDS[:4] + self.IDS[5:]))

    def test_requested_card_cut_by_the_tie_is_named(self):
        r = self.receipt(self.IDS[5])
        self.assertEqual((r['decision'], r['reason']), ('NO_EXPERIENCE', 'SELECTED_CARD_NOT_RETRIEVED'))
        self.assertTrue(r['requested_cut_on_tie'])
        self.assertFalse(r['selected_entered_on_tie'])

    def test_requested_seventh_card_cut_by_the_same_tie_is_named(self):
        # r8 (THOTH #724 F1): the 7th card is cut by the same id tie as the 6th.
        r = self.receipt(self.IDS[6])
        self.assertEqual(r['reason'], 'SELECTED_CARD_NOT_RETRIEVED')
        self.assertEqual(r['beyond_window']['id'], self.IDS[5])
        self.assertTrue(r['requested_cut_on_tie'])

    def test_requested_card_inside_the_window_is_not_cut(self):
        # r8 (THOTH #724 F3 M2): the id clause matters even when every card ties.
        r = self.receipt(self.IDS[4])
        self.assertFalse(r['requested_cut_on_tie'])

    def test_clear_pick_on_the_pinned_pair_is_not_a_tie(self):
        L.CARD_BLOBS.clear(); L.CARD_BLOBS.update(self.saved)
        r = L.search_receipt(QUERY, HIT)
        self.assertEqual(r['decision'], 'FOUND')
        self.assertIsNone(r['beyond_window'])
        self.assertFalse(r['window_edge_tie'])
        self.assertFalse(r['selected_entered_on_tie'])
        self.assertFalse(r['requested_cut_on_tie'])
        self.assertEqual(r['selected_tied_with'], [])

class TieAtPickMixedScores(unittest.TestCase):
    """r8: proposed by HERMUZ (Research #717, 7898127504) and THOTH (#724 F3). TieAtPick gives every card
    one score, so a tie field that compares the wrong pair still reads right. Two score levels."""
    def make(self, high, low):
        self.saved = dict(L.CARD_BLOBS)
        self.addCleanup(lambda: (L.CARD_BLOBS.clear(), L.CARD_BLOBS.update(self.saved)))
        tmp = Path(tempfile.mkdtemp()); self.addCleanup(shutil.rmtree, tmp)
        shutil.copytree(L.SOURCE, tmp / 'src'); self.src = tmp / 'src'
        ids = {}
        for kind, n, mech in (('high', high, ['zzedgeword', 'zzhighword']), ('low', low, ['zzedgeword'])):
            ids[kind] = ['argo-r8-%s-card-%d-20261221' % (kind, i) for i in range(1, n + 1)]
            for cid in ids[kind]:
                card = {'id': cid, 'status': 'VERIFIED_BOUNDED', 'mechanisms': mech, 'title': 'tie fixture',
                        'problem': 'x', 'failure': 'x', 'correction': 'x', 'transfer': 'x'}
                raw = json.dumps(card, ensure_ascii=False, indent=2).encode() + b'\n'
                (self.src / 'cards' / (cid + '.json')).write_bytes(raw)
                L.CARD_BLOBS[cid] = L.git_blob(raw)
        return ids

    def receipt(self, requested):
        return L.search_receipt('zzedgeword zzhighword', requested, source=self.src)

    def test_clear_top_pick_above_a_tied_edge(self):
        ids = self.make(high=2, low=6)   # window: 2 high + 3 low; the 4th low card is cut on a tie
        r = self.receipt(ids['high'][0])
        s = [x['score'] for x in r['results']]
        self.assertGreater(s[0], s[-1])                          # the fixture really has two levels
        self.assertEqual([x['next_score'] for x in r['results']], s[1:] + [r['beyond_window']['score']])
        self.assertTrue(r['window_edge_tie'])                    # the last row ties the cut row, row 0 does not
        self.assertFalse(r['selected_entered_on_tie'])           # the pick outscores the edge
        self.assertEqual(r['selected_tied_with'], [ids['high'][1]])  # only the other high card
        self.assertFalse(r['requested_cut_on_tie'])              # requested is in the window

    def test_requested_card_cut_without_a_tie_is_not_a_tie_cut(self):
        ids = self.make(high=5, low=1)   # window: 5 high; the single low card is cut by score
        r = self.receipt(ids['low'][0])
        self.assertEqual(r['beyond_window']['id'], ids['low'][0])
        self.assertFalse(r['window_edge_tie'])
        self.assertFalse(r['requested_cut_on_tie'])

class GuardParts(unittest.TestCase):
    """HERMUZ on #597 (7841117596): 7 of 8 guard parts in search_receipt() could be removed with
    every test green. One test per reaching input he named; each pins the exact refusal message,
    so the test fails if a later guard catches the input instead of the one it names."""
    def setUp(self):
        self.saved = dict(L.CARD_BLOBS)
        self.addCleanup(lambda: (L.CARD_BLOBS.clear(), L.CARD_BLOBS.update(self.saved)))
        self.tmp = Path(tempfile.mkdtemp()); self.addCleanup(shutil.rmtree, self.tmp)
        shutil.copytree(L.SOURCE, self.tmp / 'src')
        self.src = self.tmp / 'src'

    def test_one_extra_byte_in_search_source_is_refused(self):
        p = self.src / 'tools/search.py'
        p.write_bytes(p.read_bytes() + b'\n')
        with self.assertRaisesRegex(ValueError, '^search source blob mismatch$'):
            L.search_receipt(QUERY, HIT, source=self.src)

    def test_edited_card_with_the_same_id_is_refused(self):
        # Without the blob check the receipt kept the pinned label on edited bytes,
        # because corpus_manifest records the expected blob, not the actual one.
        p = self.src / 'cards' / (HIT + '.json')
        card = json.loads(p.read_bytes()); card['title'] = card['title'] + ' (edited)'
        p.write_bytes(json.dumps(card, ensure_ascii=False, indent=2).encode() + b'\n')
        with self.assertRaisesRegex(ValueError, '^corpus identity mismatch$'):
            L.search_receipt(QUERY, HIT, source=self.src)

    def test_registered_blob_whose_card_names_another_id_is_refused(self):
        # Blob check passes (the caller registered this exact blob); only the id check refuses.
        # Later layers would also stop it, with a different message; the regex pins this layer.
        card = json.loads((self.src / 'cards' / (HIT + '.json')).read_bytes())
        card['id'] = 'argo-guard-test-some-other-id-20261218'
        raw = json.dumps(card, ensure_ascii=False, indent=2).encode() + b'\n'
        name = 'argo-guard-test-file-name-20261218'
        (self.src / 'cards' / (name + '.json')).write_bytes(raw)
        L.CARD_BLOBS[name] = L.git_blob(raw)
        with self.assertRaisesRegex(ValueError, '^corpus identity mismatch$'):
            L.search_receipt(QUERY, HIT, source=self.src)

if __name__ == '__main__':
    unittest.main()
