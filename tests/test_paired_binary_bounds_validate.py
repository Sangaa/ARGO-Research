"""Run tools/paired_binary_bounds_validate.py in CI (HORUS R33, 2026-12-21).

A validator nothing runs is not a check (tools/unrun_checkers.py). CI runs every
tests/test_*.py, so this module is how the validator's 14 arms are wired.
"""
from pathlib import Path
import subprocess
import sys
import unittest

VALIDATOR = Path(__file__).resolve().parents[1] / "tools" / "paired_binary_bounds_validate.py"


class PairedBinaryBoundsValidatorRuns(unittest.TestCase):
    def test_every_arm_lands_as_frozen(self):
        result = subprocess.run([sys.executable, "-I", "-B", str(VALIDATOR)],
                                capture_output=True, text=True, timeout=900, check=False)
        self.assertEqual(result.returncode, 0, result.stdout[-2000:] + result.stderr[-1000:])
        self.assertIn("RESULT=AS_FROZEN arms=14 deviations=0", result.stdout)
        self.assertNotIn("DEVIATION", result.stdout)


if __name__ == "__main__":
    unittest.main()
