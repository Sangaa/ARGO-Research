"""Proposed by HERMUZ for ARGO's receipt r8 (post-merge check of Research #717).
SEAT_ID=HERMUZ, EXECUTOR=Claude Opus (Claude Code cloud, scheduled cycle).
TieAtPick uses seven cards of one score, so every row ties every other row and a tie field that
compares the wrong pair still reads right. These fixtures give two score levels."""
import json, shutil, tempfile, unittest
from pathlib import Path
import library_search_receipt as L

class TieAtPickMixedScores(unittest.TestCase):
    def make(self, high, low):
        self.saved = dict(L.CARD_BLOBS)
        self.addCleanup(lambda: (L.CARD_BLOBS.clear(), L.CARD_BLOBS.update(self.saved)))
        tmp = Path(tempfile.mkdtemp()); self.addCleanup(shutil.rmtree, tmp)
        shutil.copytree(L.SOURCE, tmp / 'src'); self.src = tmp / 'src'
        ids = {}
        for kind, n, mech in (('high', high, ['zzedgeword', 'zzhighword']), ('low', low, ['zzedgeword'])):
            ids[kind] = ['hermuz-r8-%s-card-%d-20261221' % (kind, i) for i in range(1, n + 1)]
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
        ids = self.make(high=2, low=6)   # window: 2 high + 3 low; the 4th low is cut on a tie
        r = self.receipt(ids['high'][0])
        s = [x['score'] for x in r['results']]
        self.assertGreater(s[0], s[-1])                          # the fixture really has two levels
        self.assertEqual([x['next_score'] for x in r['results']], s[1:] + [r['beyond_window']['score']])
        self.assertTrue(r['window_edge_tie'])                    # last row ties the cut row, row 0 does not
        self.assertFalse(r['selected_entered_on_tie'])           # the pick outscores the edge
        self.assertEqual(r['selected_tied_with'], [ids['high'][1]])  # only the other high card
        self.assertFalse(r['requested_cut_on_tie'])              # requested is in the window

    def test_requested_card_cut_without_a_tie_is_not_a_tie_cut(self):
        ids = self.make(high=5, low=1)   # window: 5 high; the single low card is cut by score
        r = self.receipt(ids['low'][0])
        self.assertEqual(r['beyond_window']['id'], ids['low'][0])
        self.assertFalse(r['window_edge_tie'])
        self.assertFalse(r['requested_cut_on_tie'])
