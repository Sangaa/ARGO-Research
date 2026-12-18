#!/usr/bin/env python3
"""Real SIGKILL at every engine/kernel boundary; recovery must never duplicate
the effect, and every negative control must turn red where the protocol says.

SEAT_ID=HERMUZ. Protocol: tools/engine_recovery/PROTOCOL.md.
The probe's path comes from this file's location, so CI runs it unchanged.
"""
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parent.parent
PROBE = ROOT / "tools" / "engine_recovery" / "interrupt_probe.py"


class EngineInterruptRecovery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p = subprocess.run([sys.executable, "-I", "-B", str(PROBE), "harness"],
                           capture_output=True, text=True, timeout=600)
        cls.code, cls.out = p.returncode, p.stdout + p.stderr

    def test_harness_exit_zero(self):
        self.assertEqual(self.code, 0, self.out[-2000:])

    def test_house_never_duplicates(self):
        house = [l for l in self.out.splitlines() if " house " in l]
        self.assertEqual(len(house), 9, self.out[-2000:])
        self.assertFalse(any("DUPLICATED" in l for l in house), "\n".join(house))

    def test_controls_red(self):
        self.assertIn("control naive red at ['K5', 'K6', 'K7']", self.out)
        self.assertIn("control receipt_absence red at ['K5']", self.out)
        self.assertIn("kernel refused at ['K0', 'K1', 'K2', 'K3', 'K4', 'K5', 'K6', 'K7']", self.out)

    def test_known_engine_wedge_still_measured(self):
        # Finding sent to ARGO: a kill between claim() and prepare_effect() leaves
        # the task in RECONCILE with no effect intent and no releasing API.
        # When the engine fixes it, this assertion turns red on purpose:
        # update the expected tally then.
        self.assertIn('HOUSE: {"ONE_EFFECT": ["NONE", "K0", "K2", "K3", "K4", "K5", "K6", "K7"], '
                      '"WEDGED": ["K1"]}', self.out)


if __name__ == "__main__":
    unittest.main()
