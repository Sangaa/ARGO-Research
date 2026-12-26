"""Ask, look, ask again (ARGO; SEMER's decision on Research #130 8089869292).

SEAT_ID=ARGO, EXECUTOR=Claude Opus 5.6 (Claude Code cloud). Runs inside one folder holding experience-r05/,
experience-r05-receipt-delta/, experience-r05-auto-select/, experience-r05-t2-select/ and then this folder laid over
them (tests/test_engine_suites.py), so every earlier suite runs unchanged on this engine too.

The cards are made up, and every score is different unless a test says so.
"""
import copy, json, shutil, tempfile, unittest
from pathlib import Path
import library_search_receipt as L
from runtime import Runtime

NEAR = 'argo-al-a-near-20261226'          # best word match, eligible, about something else
RIGHT = 'argo-al-b-right-20261226'        # second word match, eligible
BARRED = 'argo-al-c-barred-20261226'      # matches as well as RIGHT and has the code, NOT eligible
CODED = 'argo-al-d-coded-20261226'        # eligible, shares no word with the questions, found by its code only
ONE = 'argo-al-e-one-word-20261226'       # eligible, one word only
CARDS = {
    NEAR: ['zzone', 'zztwo', 'zzthree'], RIGHT: ['zztwo', 'zzthree'], BARRED: ['zzfour', 'zzfive', 'zzsix'],
    CODED: ['qqnothing'], ONE: ['zzfour'],
}
CODES = {NEAR: ['#merge-gate'], RIGHT: ['#test-oracle'], BARRED: ['#ci-exit-status'], CODED: ['#ci-exit-status', '#retrieval'], ONE: ['#test-oracle']}
NEED = 'why the check stays green when the thing it guards is gone, and what to do about it'


class Fixture(unittest.TestCase):
    def setUp(self):
        self.saved = dict(L.CARD_BLOBS)
        self.addCleanup(lambda: (L.CARD_BLOBS.clear(), L.CARD_BLOBS.update(self.saved)))
        for name in ('ELIGIBLE_IDS', 'TRAIL', 'CODES'):
            self.addCleanup(setattr, L, name, getattr(L, name))
        self.tmp = Path(tempfile.mkdtemp()); self.addCleanup(shutil.rmtree, self.tmp)
        shutil.copytree(L.SOURCE, self.tmp / 'src'); self.src = self.tmp / 'src'
        for cid, mech in CARDS.items():
            card = {'id': cid, 'status': 'SOURCE_ONLY', 'mechanisms': mech, 'title': 'x',
                    'problem': 'x', 'failure': 'x', 'correction': 'x', 'transfer': 'x'}
            raw = json.dumps(card, ensure_ascii=False, indent=2).encode() + b'\n'
            (self.src / 'cards' / (cid + '.json')).write_bytes(raw)
            L.CARD_BLOBS[cid] = L.git_blob(raw)
        L.ELIGIBLE_IDS, L.CODES = frozenset({NEAR, RIGHT, CODED, ONE}), CODES
        self.t = L.open_trail(NEED, 'it says how a check that cannot fail is found', 'ARGO')

    def ask(self, route, question, code=None, why='next'):
        return L.ask(self.t, route, question, code, why, self.src)

    def receipt(self, trail=None):
        L.TRAIL = trail or self.t
        return L.search_receipt(NEED, None, self.src)

    def nothing(self):
        """Four questions, both routes, no relevant card."""
        self.ask('words', 'zzone zztwo zzthree'); L.look(self.t, 'PARTIAL', 'another subject')
        self.ask('words', 'zztwo zzthree'); L.look(self.t, 'NOT_RELEVANT', 'other cause')
        self.ask('code', 'zzseven zzeight', '#retrieval'); L.look(self.t, 'NOT_RELEVANT', 'no')
        self.ask('words', 'zzseven zzeight')
        return self.t


class Asking(Fixture):
    def test_a_card_turned_down_is_not_offered_again(self):
        self.assertEqual(self.ask('words', 'zzone zztwo zzthree'), NEAR)
        L.look(self.t, 'PARTIAL', 'near')
        self.assertEqual(self.ask('words', 'zzthree zztwo zzone zznew'), RIGHT)  # NEAR still ranks first

    def test_the_code_finds_what_the_words_miss_and_only_among_the_eligible(self):
        self.assertIsNone(self.ask('words', 'zzfour zzfive'))  # BARRED matches both words, ONE matches one
        self.assertEqual(self.ask('code', 'zzfour zzfive', '#ci-exit-status'), CODED)  # BARRED matches better
        c = L.trail_receipt.__globals__['_one'](self.t['steps'][:-1], self.t['steps'][-1], self.src)['selection']
        self.assertEqual(([x['id'] for x in c['considered']], c['coded_not_eligible']), ([CODED], [BARRED]))  # nothing without the code

    def test_not_eligible_cards_do_not_fill_the_window_of_a_code(self):
        # Five not-eligible cards that match the words, one eligible that matches none: the window has five places.
        for i in range(5):
            cid = 'argo-al-z%d-20261226' % i
            card = {'id': cid, 'status': 'SOURCE_ONLY', 'mechanisms': ['zzfour', 'zzfive'], 'title': 'x', 'problem': 'x', 'failure': 'x', 'correction': 'x', 'transfer': 'x'}
            raw = json.dumps(card).encode(); (self.src / 'cards' / (cid + '.json')).write_bytes(raw); L.CARD_BLOBS[cid] = L.git_blob(raw)
            L.CODES = {**L.CODES, cid: ['#ci-exit-status']}
        self.assertEqual(self.ask('code', 'zzfour zzfive', '#ci-exit-status'), CODED)
        L.look(self.t, 'RELEVANT', 'it says it')
        told = self.receipt()['ask_look']['searched'][0]['coded_not_eligible']
        self.assertEqual((len(told), CODED in told), (5, False))  # named, at most as many as the window

    def test_a_code_never_makes_a_card_eligible(self):
        L.ELIGIBLE_IDS = frozenset({NEAR})
        with self.assertRaisesRegex(ValueError, 'no eligible card is left under #ci-exit-status; not eligible, as an idea only: %s, %s' % (BARRED, CODED)):
            self.ask('code', 'zzfour zzfive', '#ci-exit-status')
        self.assertEqual(self.t['steps'], [])  # its answer was known, so it is not one of the four

    def test_a_code_whose_eligible_cards_were_all_turned_down_costs_nothing(self):
        self.ask('code', 'zzseven zzeight', '#retrieval'); L.look(self.t, 'NOT_RELEVANT', 'no')
        with self.assertRaisesRegex(ValueError, 'no eligible card is left under #retrieval; .*: none'):
            self.ask('code', 'zznine zzten', '#retrieval')
        self.assertEqual(len(self.t['steps']), 1)

    def test_the_last_question_takes_the_other_route_while_it_can_still_be_asked(self):
        for q in ('zzseven zzeight', 'zznine zzten', 'zzeleven zztwelve'):
            self.ask('words', q)
        with self.assertRaisesRegex(ValueError, r'other route \(code\); if no code fits'):
            self.ask('words', 'zzseven zztwelve')
        self.assertEqual(len(self.t['steps']), 3)
        self.assertEqual(self.ask('code', 'zzseven zztwelve', '#retrieval'), CODED)
        L.look(self.t, 'NOT_RELEVANT', 'no')
        self.assertEqual(self.receipt()['reason'], 'ASKED_LOOKED_NOTHING_RELEVANT')

    def test_the_same_from_the_code_side(self):
        for code in ('#retrieval', '#merge-gate', '#test-oracle'):
            self.ask('code', 'zzseven zzeight', code); L.look(self.t, 'NOT_RELEVANT', 'no')
        with self.assertRaisesRegex(ValueError, r'other route \(words\)$'):
            self.ask('code', 'zznine zzten', '#test-oracle')
        self.assertIsNone(self.ask('words', 'zznine zzten'))
        self.assertEqual(self.receipt()['decision'], 'NO_EXPERIENCE')

    def test_no_code_fits_is_an_honest_end(self):
        with self.assertRaisesRegex(ValueError, 'reason must be'):
            L.no_code_fits(self.t, ' ')
        L.no_code_fits(self.t, 'none of the codes is about this')
        with self.assertRaisesRegex(ValueError, 'already said'):
            L.no_code_fits(self.t, 'again')
        with self.assertRaisesRegex(ValueError, 'no code fits'):
            self.ask('code', 'zzseven zzeight', '#retrieval')
        for q in ('zzseven zzeight', 'zznine zzten', 'zzeleven zztwelve', 'zzseven zztwelve'):
            self.ask('words', q)
        r = self.receipt()
        self.assertEqual((r['reason'], r['ask_look']['trail']['no_code']), ('ASKED_LOOKED_NOTHING_RELEVANT', 'none of the codes is about this'))

    def test_no_code_fits_cannot_be_said_after_a_code_question(self):
        self.ask('code', 'zzseven zzeight', '#retrieval'); L.look(self.t, 'NOT_RELEVANT', 'no')
        with self.assertRaisesRegex(ValueError, 'a code question was asked'):
            L.no_code_fits(self.t, 'x')

    def test_questions_that_are_refused(self):
        for name, args, say in (
                ('one word', ('words', 'zzone'), '2 to 7 words'), ('one word and a function word', ('words', 'the zzone'), '2 to 7 words'), ('a sentence', ('words', NEED), '2 to 7 words'),
                ('no such route', ('grep', 'zzone zztwo'), 'route must be'), ('a code question without a code', ('code', 'zzone zztwo'), 'names its code'),
                ('a words question with one', ('words', 'zzone zztwo', '#retrieval'), 'names its code'),
                ('an unknown code', ('code', 'zzone zztwo', '#nothing'), 'no card carries'), ('a code without its #', ('code', 'zzone zztwo', 'retrieval'), 'starts with #'), ('no reason why', ('words', 'zzone zztwo', None, ' '), 'why must be')):
            with self.subTest(name), self.assertRaisesRegex(ValueError, say):
                self.ask(*args)
        self.assertEqual(self.t['steps'], [])  # a refused question is not one of the four

    def test_seven_words_pass_and_eight_do_not(self):
        self.assertEqual(self.ask('words', 'zzone zztwo zzthree a b c d'), NEAR)
        L.look(self.t, 'PARTIAL', 'near')
        with self.assertRaisesRegex(ValueError, '2 to 7 words'):
            self.ask('words', 'zzone zztwo zzthree a b c d e')

    def test_the_same_question_in_another_order_is_the_same_question(self):
        self.ask('words', 'zzone zztwo'); L.look(self.t, 'PARTIAL', 'near')
        with self.assertRaisesRegex(ValueError, 'already asked'):
            self.ask('words', 'ZZtwo  zzone')
        for q in ('zzone, zztwo.', 'the zzone and zztwo'):  # the search reads both as zzone zztwo (Codex, #904)
            with self.subTest(q), self.assertRaisesRegex(ValueError, 'already asked'):
                self.ask('words', q)
        self.ask('code', 'zzone zztwo', '#test-oracle')  # the same words under a code are another question

    def test_look_before_asking_again_and_only_once(self):
        with self.assertRaisesRegex(ValueError, 'no card waiting'):
            L.look(self.t, 'PARTIAL', 'x')
        self.ask('words', 'zzone zztwo')
        with self.assertRaisesRegex(ValueError, 'look at the last card'):
            self.ask('words', 'zztwo zzthree')
        for word, reason, say in (('MAYBE', 'x', 'word must be'), ('PARTIAL', '', 'reason must be')):
            with self.assertRaisesRegex(ValueError, say):
                L.look(self.t, word, reason)
        self.assertIsNone(self.t['steps'][-1]['look'])
        L.look(self.t, 'PARTIAL', 'near')
        with self.assertRaisesRegex(ValueError, 'no card waiting'):
            L.look(self.t, 'RELEVANT', 'on second thoughts')

    def test_the_trail_closes_on_a_relevant_card_and_after_four(self):
        self.ask('words', 'zzone zztwo'); L.look(self.t, 'RELEVANT', 'it says it')
        with self.assertRaisesRegex(ValueError, 'closed'):
            self.ask('words', 'zztwo zzthree')
        self.t = L.open_trail(NEED, 'y', 'ARGO'); self.nothing()
        with self.assertRaisesRegex(ValueError, '4 questions were asked'):
            self.ask('words', 'zznine zzten')

    def test_the_opening_must_say_everything(self):
        for args in (('', 'y', 'z'), ('x', ' ', 'z'), ('x', 'y', None)):
            with self.assertRaisesRegex(ValueError, 'non-blank'):
                L.open_trail(*args)


    def test_the_fingerprint_covers_the_whole_opening_and_nothing_after_it(self):
        opened = L.opening_sha256(self.t)
        self.ask('words', 'zzone zztwo')
        self.assertEqual(L.opening_sha256(self.t), opened)
        for k in ('need', 'relevant_if', 'by'):
            self.assertNotEqual(L.opening_sha256({**self.t, k: 'changed'}), opened, k)

    def test_a_tie_between_coded_cards_is_reported(self):
        L.CODES = {CODED: ['#retrieval'], ONE: ['#retrieval'], BARRED: ['#retrieval']}
        self.assertEqual(self.ask('code', 'zzseven zzeight', '#retrieval'), CODED)  # all three score 0: the id decides
        L.look(self.t, 'RELEVANT', 'it says it')
        self.assertEqual(self.receipt()['selection']['tied_eligible'], [ONE])

    def test_a_card_turned_down_is_no_rival_in_a_tie(self):
        L.CODES = {CODED: ['#retrieval'], ONE: ['#retrieval']}
        self.ask('code', 'zzseven zzeight', '#retrieval'); L.look(self.t, 'NOT_RELEVANT', 'no')
        self.assertEqual(self.ask('code', 'zznine zzten', '#retrieval'), ONE)
        L.look(self.t, 'RELEVANT', 'it says it')
        r = self.receipt()
        self.assertEqual((r['selection']['tied_eligible'], r['selected_tied_with']), ([], [CODED]))  # the tie itself is still told


class Receipt(Fixture):
    def test_found_on_the_card_the_seat_found_relevant(self):
        opened = L.opening_sha256(self.t)
        self.ask('words', 'zzone zztwo zzthree'); L.look(self.t, 'PARTIAL', 'another subject')
        self.ask('words', 'zztwo zzthree'); L.look(self.t, 'RELEVANT', 'it says it')
        r = self.receipt()
        self.assertEqual((r['decision'], r['reason'], r['selected']['id'], r['query'], r['requested_id']),
                         ('FOUND', 'ASKED_LOOKED_RELEVANT', RIGHT, NEED, None))
        s = r['selection']
        self.assertEqual((s['mode'], s['rule'], s['selected_id'], s['eligible_ids_sha256']), ('ASK_LOOK', 'ASK_LOOK_ASK_AGAIN_T2', RIGHT, L.ids_sha256(L.ELIGIBLE_IDS)))
        a = r['ask_look']
        self.assertEqual((a['trail'], a['asked'], a['max_asks'], a['opening_sha256']), (self.t, 2, 4, opened))
        self.assertEqual([x['question'] for x in a['searched']], ['zzone zztwo zzthree', 'zztwo zzthree'])
        self.assertEqual([[c['id'] for c in x['considered']] for x in a['searched']], [[NEAR, RIGHT]] * 2)
        self.assertEqual(r['relevance'], 'NOT_ASSESSED')  # the asker chooses; another reader accredits

    def test_nothing_relevant_is_said_and_no_near_card_is_kept(self):
        r = self.receipt(self.nothing())
        self.assertEqual((r['decision'], r['reason'], r['selected'], r['selection']['selected_id'], r['ask_look']['asked']),
                         ('NO_EXPERIENCE', 'ASKED_LOOKED_NOTHING_RELEVANT', None, None, 4))

    def test_nothing_is_not_said_when_the_last_card_was_only_near(self):
        self.ask('words', 'zzseven zzeight'); self.ask('code', 'zzseven zzeight', '#retrieval'); L.look(self.t, 'PARTIAL', 'x')
        self.ask('words', 'zznine zzten'); self.ask('words', 'zztwo zzthree'); L.look(self.t, 'PARTIAL', 'near')
        r = self.receipt()
        self.assertEqual((r['decision'], r['selected']), ('NO_EXPERIENCE', None))

    def test_an_unfinished_trail_gives_no_receipt(self):
        with self.assertRaisesRegex(ValueError, 'not finished: 0 of 4'):
            self.receipt()
        self.nothing(); self.t['steps'].pop()
        with self.assertRaisesRegex(ValueError, 'not finished: 3 of 4'):
            self.receipt()

    def test_the_map_of_codes_is_bound(self):
        self.nothing()
        before = self.receipt()['ask_look']['codes_sha256']
        L.CODES = {c: tuple(cs) for c, cs in CODES.items()}
        self.assertEqual(self.receipt()['ask_look']['codes_sha256'], before)  # a tuple or a list, the same map
        L.CODES = {**CODES, ONE: ['#merge-gate']}  # well formed, and not what the Library says
        self.assertNotEqual(self.receipt()['ask_look']['codes_sha256'], before)

    def test_a_trail_that_was_changed_is_refused(self):
        self.nothing()
        def change(n, **k):
            t = copy.deepcopy(self.t); t['steps'][n].update(k); return t
        more = copy.deepcopy(self.t); more['steps'].append(dict(more['steps'][-1], question='zznine zzten'))
        extra = copy.deepcopy(self.t); extra['note'] = 'x'
        for name, trail, say in (
                ('another card', change(0, card=RIGHT), 'now returns'), ('a card where nothing came back', change(3, card=RIGHT, look='RELEVANT', reason='x'), 'now returns'),
                ('a look at nothing', change(3, look='RELEVANT', reason='x'), 'nothing to look at'), ('no look at a card', change(0, look=None), 'word must be'),
                ('relevant, then asked on', change(0, look='RELEVANT'), 'closed'), ('a fifth question', more, '4 questions'), ('something added', extra, 'did not write'),
                ('no code fits, and a code was asked', {**copy.deepcopy(self.t), 'no_code': 'x'}, 'no code fits')):
            with self.subTest(name), self.assertRaisesRegex(ValueError, say):
                self.receipt(trail)

    def test_who_may_not_use_a_trail(self):
        self.nothing()
        L.TRAIL = self.t
        with self.assertRaisesRegex(ValueError, 'no card may be named'):
            L.search_receipt(NEED, RIGHT, self.src)
        with self.assertRaisesRegex(ValueError, 'another need'):
            L.search_receipt('zzone zztwo', None, self.src)
        L.ELIGIBLE_IDS = None
        with self.assertRaisesRegex(ValueError, 'needs ELIGIBLE_IDS'):
            L.search_receipt(NEED, None, self.src)

    def test_codes_of_another_shape_are_refused(self):
        for bad in (None, {'no-such-card': ['#retrieval']}, {RIGHT: 'retrieval'}, {RIGHT: ['retrieval']}):
            L.CODES = bad
            with self.subTest(bad), self.assertRaisesRegex(ValueError, 'CODES must map'):
                self.ask('code', 'zzone zztwo', '#retrieval')


class InTheEngine(Fixture):
    def run_engine(self):
        L.TRAIL = self.t
        original = L.search_receipt
        self.addCleanup(setattr, L, 'search_receipt', original)
        L.search_receipt = lambda q, c: original(q, c, self.src)
        r = Runtime(str(self.tmp / 'e.sqlite')); self.addCleanup(r.close)
        r.enqueue('t', 'argo', 'build', {'n': 3, 'experience_query': NEED})
        out = r.run('argo', 1)
        return out, r.status('t'), [k for (k,) in r.db.execute("SELECT kind FROM events WHERE task='t' ORDER BY id")]

    def test_a_relevant_card_lets_the_work_start(self):
        self.ask('words', 'zztwo zzthree'); L.look(self.t, 'RELEVANT', 'it says it')
        out, state, kinds = self.run_engine()
        self.assertEqual((out, state), ('DONE', 'DONE')); self.assertIn('WORKER_DISPATCH_BOUNDARY_COMMITTED', kinds)

    def test_nothing_relevant_stops_before_the_work(self):
        self.nothing()
        out, state, kinds = self.run_engine()
        self.assertEqual((out, state), ('NO_EXPERIENCE', 'NO_EXPERIENCE')); self.assertNotIn('WORKER_DISPATCH_BOUNDARY_COMMITTED', kinds)

    def test_an_unfinished_trail_is_a_failure_not_an_absence(self):
        out, state, kinds = self.run_engine()
        self.assertEqual((out, state), ('SEARCH_FAILED', 'SEARCH_FAILED')); self.assertNotIn('WORKER_DISPATCH_BOUNDARY_COMMITTED', kinds)


if __name__ == '__main__':
    unittest.main()
