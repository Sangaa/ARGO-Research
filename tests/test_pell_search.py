#!/usr/bin/env python3
"""
tools/pell_search.py is a general Pell-form search. R24 motivated applying it
to a Singmaster binomial condition, but that proposed equivalence was retracted.
These checks test the general Pell machinery against results known independently
of this repository --
Lucas/Fibonacci, the classical D=61 case, a residue obstruction mod 5 -- and
against the two things a tool like this most easily gets wrong: claiming an
absence it has not earned, and silently mishandling a square D.
"""
import pathlib, subprocess, sys, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import pell_search as ps  # noqa: E402


class Automorphism(unittest.TestCase):

    def test_it_is_actually_an_automorphism(self):
        for D in (2, 3, 5, 6, 7, 13, 29, 61, 109):
            t, u = ps.fundamental_automorphism(D)
            self.assertEqual(t * t - D * u * u, 1, f"D={D}")

    def test_the_classical_hard_case(self):
        # D=61 is the standard example of a huge fundamental solution
        self.assertEqual(ps.fundamental_automorphism(61), (1766319049, 226153980))

    def test_squares_and_nonpositive_have_none(self):
        for D in (-3, 0, 1, 4, 9, 100):
            self.assertIsNone(ps.fundamental_automorphism(D))


class Solutions(unittest.TestCase):

    def test_lucas_fibonacci(self):
        got = set(ps.solutions(5, 4, y_max=2000, steps=8)["solutions"])
        for pair in ((2, 0), (3, 1), (7, 3), (18, 8), (47, 21), (123, 55), (322, 144)):
            self.assertIn(pair, got)

    def test_every_returned_pair_satisfies_the_equation(self):
        for D, N in ((5, 4), (2, 1), (13, 3), (7, -3), (61, 1)):
            for x, y in ps.solutions(D, N, y_max=3000, steps=6)["solutions"]:
                self.assertEqual(x * x - D * y * y, N, f"D={D} N={N} ({x},{y})")

    def test_a_residue_obstruction_returns_nothing(self):
        # squares mod 5 are {0,1,4}, so x^2 - 5y^2 = 3 is impossible
        self.assertEqual(ps.solutions(5, 3, y_max=5000)["solutions"], [])

    def test_a_square_D_is_refused_not_mishandled(self):
        for D in (0, 1, 4, 36):
            r = ps.solutions(D, 3)
            self.assertIn("error", r)
            self.assertEqual(r["solutions"], [])

    def test_a_negative_D_is_refused_by_solutions_too(self):
        # SEMER, tooltest of 2026-12-18 (PR #682): every D above is a square, so
        # `_is_square(D)` alone refuses all of them and the `D <= 0` disjunct in
        # solutions() was never the guard under test. Dropping that disjunct let
        # solutions(-3, 3) return [(0, 1)] with no error -- the elliptic form
        # x^2 + 3y^2 = 3 answered as if it were a Pell equation.
        # _is_square() returns False for every negative, so for these D the
        # `D <= 0` disjunct is the only thing that can refuse them.
        for D in (-3, -1, -4, -25):
            r = ps.solutions(D, 3)
            self.assertIn("error", r, f"D={D} was not refused")
            self.assertEqual(r["solutions"], [], f"D={D} returned pairs")

    def test_the_returned_solutions_carry_no_duplicates(self):
        # SEMER, same tooltest: the other tests compare results as sets, so a
        # solutions() that stopped de-duplicating still passed them all. The
        # orbits of distinct base solutions overlap, and the count is published
        # as total_found on the command line, so the list itself must be unique.
        s = ps.solutions(5, 4, y_max=2000, steps=8)["solutions"]
        self.assertEqual(len(s), len(set(s)),
                         f"{len(s)} returned for {len(set(s))} distinct pairs")
        self.assertEqual(len(s), 33)

    def test_the_limits_travel_with_the_answer(self):
        r = ps.solutions(5, 4, y_max=10, steps=3)
        self.assertEqual(r["limits"]["y_max_for_base_search"], 10)
        self.assertEqual(r["limits"]["orbit_steps"], 3)

    def test_an_empty_result_is_labelled_a_bounded_negative(self):
        r = ps.solutions(5, 3, y_max=50)
        self.assertEqual(r["solutions"], [])
        self.assertIn("NOT an absence", r["negative_result_means"])
        self.assertIn("absence_claim", r["negative_result_means"])

    def test_it_reaches_far_past_what_a_scan_could(self):
        # the point of the tool: enumeration, not walking
        big = max(y for _, y in ps.solutions(5, 4, y_max=10, steps=40)["solutions"])
        self.assertGreater(big, 10 ** 15)


class IntegralityScreen(unittest.TestCase):

    def test_it_screens_integrality_of_the_pell_rhs(self):
        scr = ps.integrality_screen(lambda t: 25 * t * t - 1, 6, range(1, 61))
        self.assertEqual(set(scr["possible"]),
                         {t for t in range(1, 61) if t % 6 in (1, 5)})

    def test_the_impossible_ones_are_named_as_needing_no_search(self):
        scr = ps.integrality_screen(lambda t: 25 * t * t - 1, 6, range(1, 13))
        self.assertIn(6, scr["impossible_without_search"])
        self.assertIn(2, scr["impossible_without_search"])
        self.assertNotIn(7, scr["impossible_without_search"])


class CommandLine(unittest.TestCase):

    def run_tool(self, *args):
        return subprocess.run([sys.executable, "-I", str(ROOT / "tools" / "pell_search.py"),
                               *args], capture_output=True, text=True, timeout=600)

    def test_self_check_passes(self):
        r = self.run_tool("--self-check")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("PASS", r.stdout)

    def test_square_D_exits_nonzero_with_a_reason(self):
        r = self.run_tool("--D", "9", "--N", "1")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("not a Pell form", r.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
