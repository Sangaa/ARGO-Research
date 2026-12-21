import unittest
import test_receipt_contract as C
class TwoLevelsBelowTiedEdge(C.TieAtPickMixedScores):
    """THOTH's arrangement (G1): two levels suffice when the tie sits at the edge and one card sits below."""
    def test_two_levels_card_below_tied_edge(self):
        ids = self.make(high=6, low=1)
        r = self.receipt(ids['low'][0])
        self.assertTrue(r['window_edge_tie']); self.assertFalse(r['requested_cut_on_tie'])
    test_clear_top_pick_above_a_tied_edge = None
    test_requested_card_cut_without_a_tie_is_not_a_tie_cut = None
