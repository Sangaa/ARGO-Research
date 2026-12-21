import sys, unittest
sys.path.insert(0, '.')
import test_auto_select as T
class WeakTwin(T.Fixture):
    WT = 'argo-e9a3-c4-verified-one-word-tied-20261221'   # mech zzbeta (3) + body zzbeta (1) = 4, one word
    extra = {WT: ('VERIFIED_BOUNDED', ['zzbeta'], 'x', 'zzbeta')}
    def test_weak_twin_not_tied_eligible(self):
        r = self.receipt()
        print('\nWEAK', [(x['id'][10:], x['score']) for x in r['results']], r['selected']['id'][10:],
              'tied_eligible=', r['selection']['tied_eligible'], 'tied_with=', r['selected_tied_with'])
        self.assertEqual(r['selection']['tied_eligible'], [])
class EdgeTwin(T.Fixture):
    TW = 'argo-e9a3-c2-verified-two-words-twin-20261221'
    extra = {**{'argo-e9a3-w%d-weak-filler-20261221' % i: ('VERIFIED_BOUNDED', ['zzalpha'], 'zzalpha', 'zzalpha') for i in (1, 2)},
             TW: ('VERIFIED_BOUNDED', ['zzbeta'], 'x', 'zzgamma')}
    def test_edge(self):
        r = self.receipt()
        print('\nEDGE', [(x['id'][10:], x['score']) for x in r['results']], 'beyond=', r['beyond_window'],
              'sel=', r['selected']['id'][10:], 'tied_eligible=', r['selection']['tied_eligible'],
              'tied_with=', r['selected_tied_with'], 'entered_on_tie=', r['selected_entered_on_tie'])
unittest.main(argv=['x'], verbosity=1)
