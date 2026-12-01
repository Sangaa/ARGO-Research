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

    def test_a_non_bool_is_refused_not_coerced(self):
        # The first version coerced with bool(), so check("FAIL") recorded a
        # PASS and so did check({"ok": False}). HORUS, THOTH and the maintainer
        # review all flagged it the same day. A probe whose helper returns a
        # status string would have had its failures turned into successes by
        # the guard written to prevent that.
        for value in ("FAIL", "nonempty", {"ok": False}, 1, 0, None, []):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    Checker(require_discrimination=False).check("x", value)

    def test_real_bools_are_accepted(self):
        c = Checker(require_discrimination=False)
        c.check("a", 1 == 1); c.check("b", 1 == 2)
        self.assertEqual([r.ok for r in c.results], [True, False])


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


class CountsAreValidated(unittest.TestCase):
    """over() trusted whatever it was handed, so need=0 and need=None made the
    support requirement vacuous -- the hole the parameter exists to close."""

    def bad(self, **kw):
        args = {"agreements": 10, "total": 10, "positives": 3, "need": 2}
        args.update(kw)
        with self.assertRaises((ValueError, TypeError)):
            Checker().over("x", **args)

    def test_need_zero_or_none_or_above_total(self):
        self.bad(need=0); self.bad(need=None); self.bad(need=11)

    def test_counts_out_of_range(self):
        self.bad(positives=20); self.bad(positives=-1); self.bad(agreements=11)
        self.bad(total=0)

    def test_non_integers_including_bool(self):
        self.bad(positives=1.5); self.bad(total=True); self.bad(need="2")


class SupportMustBeWhereTheClaimIs(unittest.TestCase):
    """The defect all three reviewers found: pooled positives say nothing about
    WHERE the support sits. R24's claim ranged over t=1..6 and both its
    positives were at t=1, so any pooled need <= 2 passes the exact shape."""

    def test_pooled_need_still_passes_the_R24_shape(self):
        c = Checker()
        c.over("pooled", 94163, 94163, positives=2, need=2)
        self.assertEqual(run(c)[0], 0, "pooled counts cannot catch R24")

    def test_stratified_fails_it(self):
        c = Checker()
        c.across("W=0 iff diff=0",
                 {"t=1": (300, 300, 2),
                  **{f"t={t}": (15000, 15000, 0) for t in range(2, 7)}},
                 need_each=1)
        status, out = run(c)
        self.assertEqual(status, 1)
        self.assertIn("5 of 6 tested regions below 1 positives", out)

    def test_support_in_every_region_passes(self):
        c = Checker()
        c.across("holds", {f"t={t}": (100, 100, 7) for t in range(1, 6)}, need_each=5)
        self.assertEqual(run(c)[0], 0)

    def test_a_disagreement_in_one_region_fails(self):
        c = Checker()
        c.across("holds", {"a": (100, 100, 7), "b": (99, 100, 7)}, need_each=5)
        self.assertEqual(run(c)[0], 1)

    def test_omitting_the_breaking_region_does_not_pass(self):
        # The maintainer review's finding: the caller chooses `strata`, so
        # without a declared domain the check is satisfied by SILENCE. R24
        # would have passed by not mentioning t=2..6.
        only_supported = {"t=1": (300, 300, 2)}
        c = Checker()
        c.across("claim", only_supported, need_each=1)
        self.assertEqual(run(c)[0], 0, "without a domain, omission passes")

        c = Checker()
        c.across("claim", only_supported, need_each=1,
                 domain=[f"t={t}" for t in range(1, 7)])
        status, out = run(c)
        self.assertEqual(status, 1)
        self.assertIn("5 of 6 declared regions were NOT TESTED", out)

    def test_untested_and_unsupported_are_reported_apart(self):
        c = Checker()
        c.across("claim", {"a": (10, 10, 0), "b": (10, 10, 9)}, need_each=5,
                 domain=["a", "b", "c"])
        status, out = run(c)
        self.assertEqual(status, 1)
        self.assertIn("NOT TESTED", out)
        self.assertIn("below 5 positives", out)

    def test_a_stratum_outside_the_domain_is_refused(self):
        with self.assertRaises(ValueError):
            Checker().across("x", {"a": (1, 1, 1), "z": (1, 1, 1)}, need_each=1,
                             domain=["a", "b"])

    def test_a_complete_domain_passes(self):
        c = Checker()
        c.across("claim", {f"t={t}": (10, 10, 6) for t in range(1, 4)},
                 need_each=5, domain=[f"t={t}" for t in range(1, 4)])
        self.assertEqual(run(c)[0], 0)

    def test_empty_strata_and_bad_need_are_refused(self):
        with self.assertRaises(ValueError):
            Checker().across("x", {}, need_each=1)
        with self.assertRaises(ValueError):
            Checker().across("x", {"a": (1, 1, 1)}, need_each=0)


class BareChecksAreVisible(unittest.TestCase):
    """A deterministic assertion legitimately needs no sample, so it must not
    fail -- but a probe made only of them should say so rather than look like
    it measured a population."""

    def test_bare_checks_pass_but_are_counted(self):
        c = Checker()
        c.check("a deterministic fact", 2 + 2 == 4)
        status, out = run(c)
        self.assertEqual(status, 0)
        self.assertIn("without support data 1", out)
        self.assertIn("bare assertion", out)


class CommandLine(unittest.TestCase):

    def test_self_check_passes(self):
        r = subprocess.run([sys.executable, "-I", str(ROOT / "tools" / "claim_check.py"),
                            "--self-check"], capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("self-check: PASS", r.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
