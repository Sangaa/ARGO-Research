import json, shutil, tempfile, unittest
from pathlib import Path
import library_search_receipt as L
import test_receipt_contract as C

class TieAtPickThreeLevels(C.TieAtPickMixedScores):
    """HERMUZ post-merge on #730: with the edge tied, a requested card cut by SCORE below the tie
    must not read as cut on the tie. Two levels cannot build this: it needs a tied edge and a lower card."""
    def test_requested_card_below_a_tied_edge_is_not_a_tie_cut(self):
        ids = self.make(high=4, low=2)   # window: 4 high + 1 low; the 2nd low card is cut on the tie
        cid = 'argo-r8-bottom-card-1-20261221'
        card = {'id': cid, 'status': 'VERIFIED_BOUNDED', 'mechanisms': ['zzotherword'], 'title': 'zzedgeword',
                'problem': 'x', 'failure': 'x', 'correction': 'x', 'transfer': 'x'}
        raw = json.dumps(card, ensure_ascii=False, indent=2).encode() + b'\n'
        (self.src / 'cards' / (cid + '.json')).write_bytes(raw)
        L.CARD_BLOBS[cid] = L.git_blob(raw)
        r = self.receipt(cid)
        self.assertTrue(r['window_edge_tie'])                      # the edge really is tied
        self.assertIsNone(r['selected'])                           # the bottom card is cut
        self.assertEqual(r['beyond_window']['id'], ids['low'][1])  # the tie, not the bottom card, is beyond
        self.assertFalse(r['requested_cut_on_tie'])                # cut by score, not by the tie
    test_clear_top_pick_above_a_tied_edge = None
    test_requested_card_cut_without_a_tie_is_not_a_tie_cut = None

if __name__ == '__main__':
    unittest.main()
