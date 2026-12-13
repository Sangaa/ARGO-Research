"""Predeclared regression/negative controls for reference-labelled arms."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from claim_check_detection import Case, Plan, Requirement

PASS = 'PASS_DECLARED_FIXTURES'
FAIL = 'FAIL_FIXTURES'
INCOMPLETE = 'INCOMPLETE_FIXTURES'
INVALID = 'INVALID_OBSERVATIONS'
UNSAT = 'UNSATISFIABLE_PLAN'


class Detection(unittest.TestCase):
    def setUp(self):
        self.cases = (Case('target', 'p', True), Case('target', 'n', False))
        self.plan = Plan((Requirement('target', 1, 1),), self.cases)
        self.good = [('p', True), ('n', False)]

    def test_complete_pair(self):
        result = self.plan.evaluate(self.good)
        self.assertEqual((result.status, result.exit_code), (PASS, 0))
        r = result.regions[0]
        self.assertEqual((r.tp, r.tn, r.fp, r.fn), (1, 1, 0, 0))
        self.assertEqual((r.min_positive, r.min_negative), (1, 1))

    def test_positive_arm(self):
        p = Plan((Requirement('target', 1, 0),), self.cases[:1])
        self.assertEqual(p.evaluate([('p', True)]).status, PASS)
        self.assertEqual(p.evaluate([('p', False)]).status, FAIL)

    def test_negative_arm(self):
        p = Plan((Requirement('target', 0, 1),), self.cases[1:])
        self.assertEqual(p.evaluate([('n', False)]).status, PASS)
        self.assertEqual(p.evaluate([('n', True)]).status, FAIL)

    def test_positive_only_cannot_support_both(self):
        p = Plan(self.plan.requirements, self.cases[:1])
        self.assertEqual(p.evaluate([('p', True)]).status, UNSAT)

    def test_negative_only_cannot_support_both(self):
        p = Plan(self.plan.requirements, self.cases[1:])
        self.assertEqual(p.evaluate([('n', False)]).status, UNSAT)

    def test_missing_region(self):
        p = Plan(self.plan.requirements + (Requirement('other', 1, 1),), self.cases)
        self.assertEqual(p.evaluate(self.good).status, UNSAT)

    def test_impossible_plan_even_after_all_cases_run(self):
        p = Plan((Requirement('target', 5, 0),),
                 tuple(Case('target', str(i), True) for i in range(2)))
        good = [('0', True), ('1', True)]
        r = p.evaluate(good)
        self.assertEqual((r.status, r.exit_code), (UNSAT, 1))
        self.assertFalse(r.regions[0].declared_support_ok)
        self.assertEqual(r.regions[0].missing, 0)
        self.assertEqual(p.evaluate([('0', False), ('1', True)]).status, FAIL)
        self.assertEqual(p.evaluate(good + [('0', True)]).status, INVALID)

    def test_feasible_plan_can_finish(self):
        p = Plan((Requirement('target', 5, 0),),
                 tuple(Case('target', str(i), True) for i in range(5)))
        good = [(str(i), True) for i in range(5)]
        r = p.evaluate(good[:2])
        self.assertEqual((r.status, r.exit_code), (INCOMPLETE, 1))
        self.assertTrue(r.regions[0].declared_support_ok)
        self.assertFalse(r.regions[0].support_ok)
        self.assertEqual((p.evaluate(good).status, p.evaluate(good).exit_code), (PASS, 0))

    def test_missed_positive_and_false_alarm(self):
        for data in ([('p', False), ('n', False)], [('p', True), ('n', True)]):
            with self.subTest(data=data):
                self.assertEqual(self.plan.evaluate(data).status, FAIL)

    def test_missing_result(self):
        self.assertEqual(self.plan.evaluate(self.good[:1]).status, INCOMPLETE)

    def test_observed_support_excludes_missing_and_invalid(self):
        for data in ([], [('p', None), ('n', False)], [('p', True)]):
            with self.subTest(data=data):
                r = self.plan.evaluate(data).regions[0]
                self.assertTrue(r.declared_support_ok)
                self.assertFalse(r.support_ok)
        r = self.plan.evaluate([('p', False), ('n', True)]).regions[0]
        self.assertTrue(r.support_ok)  # observed coverage is not agreement
        self.assertEqual((r.observed_positive, r.observed_negative), (1, 1))

    def test_adapter_preserves_status_and_scope(self):
        class Sink:
            def __init__(self):
                self.calls = []
            def check(self, name, ok, detail=''):
                if type(ok) is not bool:
                    raise TypeError('not bool')
                self.calls.append((name, ok, detail))
                return ok
        for data in (self.good, [('p', True)], [('p', False), ('n', False)],
                     [('p', None), ('n', False)], self.good + [('p', True)]):
            result = self.plan.evaluate(data)
            sink = Sink()
            self.assertEqual(result.record_in(sink, 'detector'), result.exit_code == 0)
            self.assertEqual(len(sink.calls), 1)
            name, ok, detail = sink.calls[0]
            self.assertIn(result.status, name)
            self.assertIn('finite fixtures', name)
            self.assertIn('required +1/-1', detail)
        impossible = Plan(self.plan.requirements, self.cases[:1]).evaluate([('p', True)])
        sink = Sink()
        self.assertFalse(impossible.record_in(sink, 'detector'))
        self.assertIn(UNSAT, sink.calls[0][0])
        self.assertIn('declared +1/-0', sink.calls[0][2])
        pure = Plan((Requirement('target', 1, 0),), self.cases[:1])
        self.assertTrue(pure.evaluate([('p', True)]).record_in(Sink(), 'positive arm'))

    def test_invalid_observations(self):
        for value in (None, 'FAIL', 0, 1, {'ok': False}):
            with self.subTest(value=value):
                self.assertEqual(self.plan.evaluate([('p', value), ('n', False)]).status, INVALID)

    def test_duplicate_and_unknown_keys(self):
        for extra in ([('p', True)], [('unknown', False)]):
            self.assertEqual(self.plan.evaluate(self.good + extra).status, INVALID)

    def test_bad_plan(self):
        for req in (Requirement('target', 0, 0), Requirement('target', True, 1),
                    Requirement('target', -1, 1)):
            with self.assertRaises(ValueError):
                Plan((req,), self.cases)
        with self.assertRaises(ValueError):
            Plan(self.plan.requirements, self.cases + self.cases[:1])
        with self.assertRaises(TypeError):
            Plan(self.plan.requirements, (Case('target', 'p', 1),))

    def test_mutable_records_refused(self):
        from types import SimpleNamespace
        with self.assertRaises(TypeError):
            Plan((SimpleNamespace(region="target", min_positive=1, min_negative=1),), self.cases)
        with self.assertRaises(TypeError):
            Plan(self.plan.requirements, (SimpleNamespace(region="target", key="p", expected=True),))

    def test_plan_copies_lists(self):
        req, cases = list(self.plan.requirements), list(self.cases)
        p = Plan(req, cases)
        req.clear(); cases.clear()
        self.assertEqual(p.evaluate(self.good).status, PASS)


if __name__ == '__main__':
    unittest.main(verbosity=2)
