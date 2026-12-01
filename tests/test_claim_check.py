#!/usr/bin/env python3
"""
tools/claim_check.py exists because the same defect appeared four times in two
days and a written lesson did not stop the next one. These tests pin it against
the four historical shapes and against the ways a guard like this quietly stops
guarding.
"""
import io, contextlib, pathlib, subprocess, sys, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from claim_check import Checker  # noqa: E402


def run(c):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        status = c.verdict()
    return status, buf.getvalue()


class VerdictCannotBeAsserted(unittest.TestCase):

    def test_there_is_no_way_to_set_a_verdict(self):
        c = Checker()
        for forbidden in ("fail", "conclude", "set_verdict", "passed", "ok"):
            self.assertFalse(hasattr(c, forbidden),
                             f"Checker.{forbidden} would let a probe assert its own result")

    def test_a_probe_with_no_checks_does_not_pass(self):
        status, out = run(Checker())
        self.assertEqual(status, 1)
        self.assertIn("NO CHECKS RECORDED", out)

    def test_the_verdict_follows_the_results(self):
        c = Checker(require_discrimination=False)
        c.check("a", True); c.check("b", False)
        status, out = run(c)
        self.assertEqual(status, 1)
        self.assertIn("VERDICT: FAIL", out)
        self.assertNotIn("VERDICT: PASS", out)

    def test_truthy_is_coerced_to_bool(self):
        # an `and` chain returns a truthy string; recording that as a pass is
        # how a probe starts agreeing with itself
        c = Checker(require_discrimination=False)
        c.check("chain", True and "nonempty")
        self.assertIs(c.results[0].ok, True)
        c2 = Checker(require_discrimination=False)
        c2.check("chain", "" or 0)
        self.assertIs(c2.results[0].ok, False)


class DiscriminationIsRequired(unittest.TestCase):

    def test_the_R24_shape_fails(self):
        # 94163 cases agreeing, 2 positives, both at t=1 -- and the conclusion
        # it was used for was false
        c = Checker()
        c.over("W=0 iff diff=0", 94163, 94163, positives=2, need=20)
        status, out = run(c)
        self.assertEqual(status, 1)
        self.assertIn("TOO LITTLE SUPPORT", out)
        self.assertIn("2 of 94163", out)

    def test_the_R17_shape_fails(self):
        # a detector never once seen to fire, its silence used as evidence
        c = Checker()
        c.over("detector finds every root", 500, 500, positives=0, need=1)
        status, out = run(c)
        self.assertEqual(status, 1)
        self.assertIn("CANNOT COME OUT DIFFERENTLY", out)

    def test_an_all_positive_sample_also_fails(self):
        c = Checker()
        c.over("always true", 80, 80, positives=80, need=5)
        self.assertEqual(run(c)[0], 1)

    def test_real_support_passes(self):
        c = Checker()
        c.over("predicates agree", 100, 100, positives=37, need=20)
        status, out = run(c)
        self.assertEqual(status, 0)
        self.assertIn("VERDICT: PASS", out)

    def test_need_has_no_default(self):
        # a default would become the assumption nobody states -- the same rule
        # absence_claim.py applies to --capture
        with self.assertRaises(TypeError):
            Checker().over("x", 10, 10, positives=3)

    def test_disagreement_fails_even_with_good_support(self):
        c = Checker()
        c.over("agree", 97, 100, positives=40, need=20)
        self.assertEqual(run(c)[0], 1)

    def test_the_requirement_can_be_waived_only_explicitly(self):
        c = Checker(require_discrimination=False)
        c.over("weak", 1000, 1000, positives=1, need=50)
        status, out = run(c)
        self.assertEqual(status, 0)
        # it still SAYS so, even when it does not fail the run
        self.assertIn("TOO LITTLE SUPPORT", out)


class CommandLine(unittest.TestCase):

    def test_self_check_passes(self):
        r = subprocess.run([sys.executable, "-I", str(ROOT / "tools" / "claim_check.py"),
                            "--self-check"], capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("self-check: PASS", r.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
