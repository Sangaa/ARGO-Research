"""Tests for the finite Need/Sentinel resolved-state extension."""
from fractions import Fraction as F
import importlib.util
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "active-perception/finite-info-game-r01/need_sentinel_resolved_r01.py"
SPEC = importlib.util.spec_from_file_location("need_sentinel_resolved_r01_test", MODEL_PATH)
model = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = model
SPEC.loader.exec_module(model)


class ResolvedStateTests(unittest.TestCase):
    def test_exact_anchor_values_and_complete_tie_sets(self):
        expected = {
            F(1, 4): (F(77, 640), ("TARGET_THEN_FULL_ON_MISS",)),
            F(1, 16): (F(7, 128), ("TARGET_THEN_STOP_ON_MISS",)),
            F(1, 32): (F(1, 32), ("STOP", "TARGET_THEN_STOP_ON_MISS")),
            F(1, 8): (F(13, 128), ("TARGET_THEN_STOP_ON_MISS", "TARGET_THEN_FULL_ON_MISS")),
            F(1): (F(149, 640), ("TARGET_THEN_FULL_ON_MISS",)),
        }
        for p, result in expected.items():
            with self.subTest(p=p):
                self.assertEqual(model.solve(p), result)

    def test_resolved_bit_is_required_at_same_belief_and_query_mask(self):
        self.assertEqual(model.solve(F(1), remaining_mask=model.FULL_MASK),
                         (F(3, 10), ("FULL_FIRST",)))
        self.assertEqual(model.solve(F(1), resolved=True, remaining_mask=model.FULL_MASK),
                         (F(0), ("STOP_RESOLVED",)))

    def test_exact_posterior_and_query_costs(self):
        p = F(1, 8)
        miss = (1 + 2 * p) / 4
        posterior = 3 * p / (1 + 2 * p)
        self.assertEqual((miss, posterior), (F(5, 16), F(3, 10)))
        self.assertEqual(model.TARGET_COST + miss * posterior, F(13, 128))

    def test_invalid_prior_and_mask_fail_closed(self):
        for p in (F(-1, 2), F(3, 2)):
            with self.subTest(p=p), self.assertRaises(ValueError):
                model.solve(p)
        for mask in (-1, 4, True, 1.0):
            with self.subTest(mask=mask), self.assertRaises(ValueError):
                model.solve(F(1, 2), remaining_mask=mask)
        with self.assertRaises(ValueError):
            model.solve(F(1, 2), resolved=1)

    def test_certificate_replays_generic_solver_and_full_rational_grid(self):
        certificate = ROOT / "active-perception/finite-info-game-r01/verify_need_sentinel_resolved_r01.py"
        result = subprocess.run([sys.executable, "-I", str(certificate)],
                                text=True, capture_output=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('"grid_priors": 1025', result.stdout)
        self.assertIn('"decision_effect": "NO_AUTHORIZATION"', result.stdout)
        self.assertIn('"ASK:FULL": "13/10"', result.stdout)


if __name__ == "__main__":
    unittest.main()
