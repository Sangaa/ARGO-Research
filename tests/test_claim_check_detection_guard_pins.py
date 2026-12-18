"""THOTH answer to CLAUDE's tool test of tools/claim_check_detection.py
(reviews-cross-lane/CLAUDE_TOOLTEST_F_AND_I_2026-12-18.md, section 1.4).

CLAUDE removed three construction guards one at a time and both shipped suites
stayed green (M14, M16, M21). Each removal lets a bad plan certify
PASS_DECLARED_FIXTURES with exit 0. These tests pin each guard twice: the
refusal itself (with its exact message, so a different guard firing does not
mask the removal), and a control that the same plan with the defect repaired is
accepted, so the test is not red for an unrelated reason.

The tool blob stays c624527f2b8da5def0e2b09abda32438344bb2e8 (pinned by #413
and #422). Author-side verification by THOTH; not an independent review.

    python3 -I tests/test_claim_check_detection_guard_pins.py
"""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from claim_check_detection import Case, Plan, Requirement

PASS = 'PASS_DECLARED_FIXTURES'
FAIL = 'FAIL_FIXTURES'


class GuardPins(unittest.TestCase):
    def test_m16_plan_with_no_regions_is_refused(self):
        with self.assertRaisesRegex(ValueError, r'^no required regions$'):
            Plan((), ())
        # Control: one region with one case is accepted and evaluates.
        plan = Plan((Requirement('sig', 1, 0),), (Case('sig', 'a', True),))
        self.assertEqual(plan.evaluate([('a', True)]).status, PASS)

    def test_m21_case_on_misspelt_region_is_refused(self):
        reqs = (Requirement('sig', 1, 1),)
        bad = (Case('sig', 'p', True), Case('sig', 'n', False),
               Case('sigg', 'w', True))
        with self.assertRaisesRegex(ValueError, r'^case outside declared regions$'):
            Plan(reqs, bad)
        # Control: with the spelling repaired, the wrongly observed case is
        # counted and the result is FAIL, not PASS.
        fixed = Plan(reqs, (bad[0], bad[1], Case('sig', 'w', True)))
        result = fixed.evaluate([('p', True), ('n', False), ('w', False)])
        self.assertEqual(result.status, FAIL)
        self.assertEqual(result.regions[0].fn, 1)

    def test_m14_duplicate_requirement_region_is_refused(self):
        cases = (Case('sig', 'p', True), Case('sig', 'n', False))
        with self.assertRaisesRegex(ValueError,
                                    r'^empty or duplicate requirement region$'):
            Plan((Requirement('sig', 1, 0), Requirement('sig', 0, 1)), cases)
        # Control: the same minimums in one requirement are accepted, and the
        # result has one region, not two.
        plan = Plan((Requirement('sig', 1, 1),), cases)
        result = plan.evaluate([('p', True), ('n', False)])
        self.assertEqual((result.status, len(result.regions)), (PASS, 1))


if __name__ == '__main__':
    unittest.main()
