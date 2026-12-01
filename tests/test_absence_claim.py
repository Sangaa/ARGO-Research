#!/usr/bin/env python3
"""
`tools/absence_claim.py` applies failure-request-observation R03 and its review.
These pin the three regimes, the boundary the review explicitly carves out, and
the exact arithmetic -- because the first version of this tool was wrong in two
of them and its own self-check is what found it.
"""
import json, pathlib, subprocess, sys, unittest
from fractions import Fraction

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import absence_claim as ac  # noqa: E402


class UpperLimit(unittest.TestCase):

    def test_below_the_threshold_there_is_no_finite_limit_at_zero(self):
        # the result everyone already half-knew
        self.assertIsNone(ac.upper_limit(0, 0.6, 0.05))

    def test_below_the_threshold_there_is_no_finite_limit_at_ANY_count(self):
        # the part the review proved and the record did not state: not only x=0
        for x in (0, 1, 5, 50, 5000):
            self.assertIsNone(ac.upper_limit(x, 0.6, 0.05), f"x={x}")

    def test_the_exact_boundary_is_finite_only_at_zero(self):
        # q_L == 1 - alpha. The review excludes this point from the
        # impossibility claim; the first version of the tool treated the whole
        # boundary as infinite and the self-check caught it.
        self.assertEqual(ac.upper_limit(0, 0.95, 0.05), 0)
        self.assertEqual(ac.upper_limit(0, 0.8, 0.2), 0)
        self.assertIsNone(ac.upper_limit(1, 0.95, 0.05))
        self.assertIsNone(ac.upper_limit(50, 0.8, 0.2))

    def test_above_the_threshold_the_limit_is_finite(self):
        self.assertEqual(ac.upper_limit(0, 0.97, 0.05), 0)
        self.assertEqual(ac.upper_limit(5, 0.99, 0.05), 6)

    def test_the_limit_is_never_below_what_was_observed(self):
        for x in (0, 1, 7, 100):
            u = ac.upper_limit(x, 0.999, 0.05)
            self.assertIsNotNone(u)
            self.assertGreaterEqual(u, x, f"x={x}")

    def test_exact_arithmetic_at_a_tie(self):
        # 1 - 0.95 is 0.050000000000000044 in binary floats, which flips this
        # comparison. Decimal-exact Fractions are the whole reason it does not.
        self.assertEqual(ac.upper_limit(1, 0.95, 0.1), 1)
        self.assertEqual(ac.upper_limit(50, 0.95, 0.1), 99)

    def test_monotone_in_capture(self):
        prev = None
        for q in (0.951, 0.96, 0.98, 0.999):
            u = ac.upper_limit(10, q, 0.05)
            self.assertIsNotNone(u)
            if prev is not None:
                self.assertLessEqual(u, prev, "a better search cannot widen the limit")
            prev = u

    def test_rejects_impossible_inputs(self):
        for bad in (lambda: ac.upper_limit(0, 1.4, 0.05),
                    lambda: ac.upper_limit(0, -0.1, 0.05),
                    lambda: ac.upper_limit(0, 0.6, 0.0),
                    lambda: ac.upper_limit(0, 0.6, 1.0),
                    lambda: ac.upper_limit(-1, 0.6, 0.05)):
            with self.assertRaises(ValueError):
                bad()


class TotalVersusAdditional(unittest.TestCase):
    """The defect that shipped. `upper_limit` is the limit on the TOTAL count,
    and the report printed it in a sentence reading "beyond what was observed".
    At x=5, q=0.99 that said SIX when the answer is ONE. Thirteen tests passed,
    because all thirteen tested the formula and none tested the sentence."""

    def test_additional_is_total_minus_observed(self):
        for x, q in ((0, 0.99), (5, 0.99), (2, 0.99), (50, 0.999)):
            u, e = ac.upper_limit(x, q, 0.05), ac.additional_limit(x, q, 0.05)
            self.assertEqual(e, u - x, f"x={x} q={q}")

    def test_the_six_versus_one_case(self):
        self.assertEqual(ac.upper_limit(5, 0.99, 0.05), 6)
        self.assertEqual(ac.additional_limit(5, 0.99, 0.05), 1)

    def test_perfect_capture_admits_nothing_unseen(self):
        self.assertEqual(ac.additional_limit(1, 1, 0.05), 0)
        self.assertEqual(ac.upper_limit(1, 1, 0.05), 1)

    def test_the_sentence_says_which_quantity_is_which(self):
        w = ac.report(5, 0.99, 0.05)["claim_you_may_write"]
        self.assertIn("6 exist IN TOTAL", w)
        self.assertIn("at most 1 beyond the 5 observed", w)

    def test_the_old_wrong_sentence_is_named_as_forbidden(self):
        r = ac.report(5, 0.99, 0.05)
        self.assertIn("BEYOND what was observed", r["claim_you_may_not_write"])
        self.assertIn("is the TOTAL", r["claim_you_may_not_write"])

    def test_both_numbers_are_reported_separately(self):
        r = ac.report(5, 0.99, 0.05)
        self.assertEqual(r["upper_limit_total"], 6)
        self.assertEqual(r["upper_limit_additional"], 1)


class EqualityBoundaryWording(unittest.TestCase):
    """At q_L exactly 1-alpha the limit is finite at x=0 and infinite at every
    x>0, so neither strict-inequality sentence is true there. The first version
    said "exceeds" when it equals, and "no finite limit at ANY observed count"
    when x=0 is finite."""

    def test_regime_is_named(self):
        self.assertEqual(ac.regime(0.6, 0.05), "BELOW")
        self.assertEqual(ac.regime(0.95, 0.05), "EQUAL")
        self.assertEqual(ac.regime(0.99, 0.05), "ABOVE")

    def test_equality_at_zero_is_finite_and_does_not_claim_exceeds(self):
        r = ac.report(0, 0.95, 0.05)
        self.assertEqual(r["verdict"], "FINITE_UPPER_LIMIT")
        self.assertEqual(r["regime"], "EQUAL")
        self.assertIn("EXACTLY the threshold", r["why"])
        self.assertNotIn("exceeds", r["why"])
        self.assertNotIn("above", r["why"].split("not above it")[0])

    def test_equality_above_zero_is_infinite_and_does_not_say_ANY_count(self):
        r = ac.report(1, 0.95, 0.05)
        self.assertEqual(r["verdict"], "NO_FINITE_UPPER_LIMIT")
        self.assertIn("EXACTLY the threshold", r["why"])
        self.assertNotIn("ANY observed count", r["why"])
        self.assertIn("at x = 0 this same capture", r["why"])

    def test_strictly_below_may_say_ANY_count_because_it_is_true_there(self):
        r = ac.report(1, 0.6, 0.05)
        self.assertIn("ANY observed count", r["why"])
        self.assertIn("strictly below", r["why"])


class UnknownCapture(unittest.TestCase):
    """A deterministic repository search does not supply a calibrated per-item
    capture probability. Forcing a number invents the precision the tool exists
    to prevent."""

    def test_no_numeric_inference_is_offered(self):
        r = ac.report_unknown_capture(0)
        self.assertEqual(r["verdict"], "NO_NUMERIC_INFERENCE_POSSIBLE")
        self.assertIsNone(r["upper_limit_total"])
        self.assertIsNone(r["upper_limit_additional"])
        self.assertNotIn("confidence", r)

    def test_it_still_gives_a_sentence_that_is_true(self):
        self.assertIn("ROUTES SEARCHED", ac.report_unknown_capture(0)["claim_you_may_write"])

    def test_confidence_language_is_explicitly_forbidden(self):
        self.assertIn("confidence level",
                      ac.report_unknown_capture(0)["claim_you_may_not_write"])

    def test_rank_and_no_hit_are_named_as_not_probabilities(self):
        why = ac.report_unknown_capture(0)["why"]
        self.assertIn("rank is not recall", why)
        self.assertIn("no-hit is not a probability", why)


class Reporting(unittest.TestCase):

    def test_a_weak_search_is_refused_the_absence_sentence(self):
        r = ac.report(0, 0.6, 0.05)
        self.assertEqual(r["verdict"], "NO_FINITE_UPPER_LIMIT")
        self.assertIn("NOT FOUND IN THE SEARCHED SCOPE", r["claim_you_may_write"])
        self.assertIn("does not exist", r["claim_you_may_not_write"])

    def test_scope_is_always_demanded(self):
        for q in (0.6, 0.99):
            self.assertIn("was NOT searched", ac.report(0, q, 0.05)["always_also_state"])

    def test_confidence_is_exact_not_rounded(self):
        # 2dp rounding misstates an arbitrary alpha; 1/3 must not print as 0.67
        self.assertEqual(ac.report(0, 0.99, Fraction(1, 3))["confidence"], "2/3")

    def test_the_conditions_the_number_depends_on_are_stated(self):
        conds = " ".join(ac.report(2, 0.99, 0.05)
                         ["also_required_for_this_number_to_mean_anything"])
        for needed in ("distinct", "false positives", "fixed true count"):
            self.assertIn(needed, conds)

    def test_the_research_is_cited_in_every_answer(self):
        self.assertIn("failure-request-observation", ac.report(3, 0.7, 0.05)["source"])
        self.assertIn("failure-request-observation",
                      ac.report_unknown_capture(0)["source"])


class CommandLine(unittest.TestCase):

    def run_tool(self, *args):
        return subprocess.run([sys.executable, "-I", str(ROOT / "tools" / "absence_claim.py"),
                               *args], capture_output=True, text=True, timeout=300)

    def test_self_check_passes(self):
        r = self.run_tool("--self-check")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("PASS", r.stdout)

    def test_capture_has_no_default(self):
        # a default would become the assumption nobody states
        r = self.run_tool("--found", "0")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("--capture is required", r.stderr)

    def test_decimal_text_survives_the_cli_unrounded(self):
        # argparse type=float collapsed this to 0.95 and flipped the verdict.
        # Exactness that stops at the front door is decoration.
        r = self.run_tool("--found", "0", "--capture", "0.94999999999999999999",
                          "--json")
        self.assertEqual(r.returncode, 0, r.stderr)
        d = json.loads(r.stdout)
        self.assertEqual(d["verdict"], "NO_FINITE_UPPER_LIMIT")
        self.assertNotEqual(d["assumed_capture_lower_bound"], "19/20")

    def test_just_above_the_boundary_is_finite_through_the_cli(self):
        r = self.run_tool("--found", "0", "--capture", "0.95000000000000000001",
                          "--json")
        d = json.loads(r.stdout)
        self.assertEqual(d["verdict"], "FINITE_UPPER_LIMIT")

    def test_a_fraction_is_accepted(self):
        d = json.loads(self.run_tool("--found", "0", "--capture", "19/20",
                                     "--json").stdout)
        self.assertEqual(d["regime"], "EQUAL")

    def test_unknown_capture_through_the_cli(self):
        d = json.loads(self.run_tool("--found", "0", "--capture", "unknown",
                                     "--json").stdout)
        self.assertEqual(d["verdict"], "NO_NUMERIC_INFERENCE_POSSIBLE")
        self.assertIsNone(d["upper_limit_total"])

    def test_garbage_capture_is_refused_not_coerced(self):
        r = self.run_tool("--found", "0", "--capture", "probably high", "--json")
        self.assertNotEqual(r.returncode, 0)

    def test_the_printed_output_distinguishes_total_from_additional(self):
        out = self.run_tool("--found", "5", "--capture", "0.99").stdout
        self.assertIn("limit on the TOTAL", out)
        self.assertIn("limit BEYOND observed", out)
        self.assertIn("at most 1 beyond the 5 observed", out)


if __name__ == "__main__":
    unittest.main(verbosity=2)
