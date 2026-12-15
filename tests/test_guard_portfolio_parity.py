#!/usr/bin/env python3
"""Separate controls for the recovered portfolio's nonmonotone parity oracle.

The recovered portfolio.py remains byte-identical. This test distinguishes
individual solver failure from the two-solver race, which exits when direct
returns and therefore does not itself call implicit on this fixture.
"""
from pathlib import Path
import runpy
import unittest

ROOT = Path(__file__).resolve().parents[1]
module = runpy.run_path(str(ROOT / "active-perception" / "guard-portfolio-r01" / "portfolio.py"))
direct = module["direct"]
implicit = module["implicit"]
race = module["race"]


class ParityOracleControls(unittest.TestCase):
    def setUp(self):
        self.bad = lambda s: s.bit_count() % 2
        self.order = list(range(16))

    def test_direct_alone_fails_on_shared_nonmonotone_assumption(self):
        self.assertEqual(race(self.bad, [direct(4, self.order)]), (0, 1, 0))

    def test_implicit_alone_fails_on_shared_nonmonotone_assumption(self):
        self.assertEqual(race(self.bad, [implicit(4, self.order)]), (0, 1, 0))

    def test_pair_race_exits_after_direct_and_does_not_call_implicit(self):
        self.assertEqual(
            race(self.bad, [direct(4, self.order), implicit(4, self.order)]),
            (0, 1, 0),
        )


if __name__ == "__main__":
    unittest.main()
