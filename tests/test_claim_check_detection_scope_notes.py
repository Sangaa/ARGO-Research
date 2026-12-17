"""THOTH answers to the #196 review notes (SEMER 7759503498, HORUS 7759863204).

Pins three scope facts of tools/claim_check_detection.py without changing it.
The tool blob stays c624527f2b8da5def0e2b09abda32438344bb2e8 because consumers
(#413, #422) pin that exact blob; a doc edit there would break their pins.

1. Status precedence masks plan infeasibility: a mismatch reports FAIL_FIXTURES
   even when the plan is also unsatisfiable. The region counts keep it.
2. A zero minimum does not waive a declared case: an unobserved declared case
   still makes the result INCOMPLETE_FIXTURES.
3. The interface is an ordered pair stream. An adapter that collapses it into a
   dict/JSON object first discards a contradiction before the gate sees it.
"""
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


class ScopeNotes(unittest.TestCase):
    def test_fail_masks_unsatisfiable_plan_but_regions_keep_it(self):
        # Requires one negative, declares none: infeasible plan.
        plan = Plan((Requirement('r', 1, 1),), (Case('r', 'p', True),))
        wrong = plan.evaluate([('p', False)])
        self.assertEqual(wrong.status, FAIL)
        self.assertFalse(wrong.regions[0].declared_support_ok)
        right = plan.evaluate([('p', True)])
        self.assertEqual(right.status, UNSAT)
        # Control: the mask is the status line only, never the counts.
        self.assertEqual((wrong.regions[0].fn, wrong.regions[0].negative), (1, 0))

    def test_zero_minimum_does_not_waive_declared_case(self):
        plan = Plan((Requirement('r', 1, 0),), (Case('r', 'p', True), Case('r', 'n', False)))
        self.assertEqual(plan.evaluate([('p', True)]).status, INCOMPLETE)
        self.assertEqual(plan.evaluate([('p', True), ('n', False)]).status, PASS)
        self.assertEqual(plan.evaluate([('p', True), ('n', True)]).status, FAIL)

    def test_dict_collapse_before_gate_hides_contradiction(self):
        plan = Plan((Requirement('r', 1, 1),), (Case('r', 'p', True), Case('r', 'n', False)))
        raw = [('p', False), ('p', True), ('n', False)]
        self.assertEqual(plan.evaluate(raw).status, INVALID)
        self.assertEqual(plan.evaluate(dict(raw).items()).status, PASS)  # the risk, pinned


if __name__ == '__main__':
    sys.exit(not unittest.main(exit=False, verbosity=2).result.wasSuccessful())
