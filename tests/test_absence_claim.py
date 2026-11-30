#!/usr/bin/env python3
"""
`tools/absence_claim.py` applies failure-request-observation R03 and its review.
These pin the three regimes, the boundary the review explicitly carves out, and
the exact arithmetic -- because the first version of this tool was wrong in two
of them and its own self-check is what found it.
"""
import pathlib, subprocess, sys, unittest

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


class Reporting(unittest.TestCase):

    def test_a_weak_search_is_refused_the_absence_sentence(self):
        r = ac.report(0, 0.6, 0.05)
        self.assertEqual(r["verdict"], "NO_FINITE_UPPER_LIMIT")
        self.assertIn("NOT FOUND IN THE SEARCHED SCOPE", r["claim_you_may_write"])
        self.assertIn("does not exist", r["claim_you_may_not_write"])

    def test_scope_is_always_demanded(self):
        for q in (0.6, 0.99):
            self.assertIn("was NOT searched", ac.report(0, q, 0.05)["always_also_state"])

    def test_the_research_is_cited_in_every_answer(self):
        self.assertIn("failure-request-observation", ac.report(3, 0.7, 0.05)["source"])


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


if __name__ == "__main__":
    unittest.main(verbosity=2)
