"""Tests for conditional binary paired-outcome bounds."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest

MODULE_PATH = Path(__file__).resolve().parents[1] / "tools" / "paired_binary_bounds.py"
SPEC = importlib.util.spec_from_file_location("paired_binary_bounds", MODULE_PATH)
paired_binary_bounds = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = paired_binary_bounds
SPEC.loader.exec_module(paired_binary_bounds)


class MarginalBoundsTests(unittest.TestCase):
    def bounds(self, n, a, b):
        return paired_binary_bounds.marginal_bounds(
            population_size_a=n,
            successes_a=a,
            population_id_a="lookup-block-7",
            population_size_b=n,
            successes_b=b,
            population_id_b="lookup-block-7",
        )

    def test_equal_margins_allow_full_turnover_at_half(self):
        result = self.bounds(6, 3, 3)
        self.assertEqual(result.gains, (0, 3))
        self.assertEqual(result.losses, (0, 3))
        self.assertEqual(result.discordant, (0, 6))

    def test_unequal_margins_keep_gain_loss_coupled(self):
        result = self.bounds(6, 2, 4)
        self.assertEqual(result.gains, (0, 2))
        self.assertEqual(result.losses, (2, 4))
        self.assertEqual(result.discordant, (2, 6))
        # The two counts share one overlap parameter; they cannot vary freely.
        self.assertEqual(result.gain_loss_pairs, ((0, 2), (1, 3), (2, 4)))

    def test_exhaustive_small_populations_match_all_joint_tables(self):
        for n in range(1, 7):
            tables = []
            for n00 in range(n + 1):
                for n01 in range(n - n00 + 1):
                    for n10 in range(n - n00 - n01 + 1):
                        n11 = n - n00 - n01 - n10
                        a = n10 + n11
                        b = n01 + n11
                        tables.append((a, b, n10, n01, n10 + n01))
            for a in range(n + 1):
                for b in range(n + 1):
                    attainable = [row[2:] for row in tables if row[0:2] == (a, b)]
                    result = self.bounds(n, a, b)
                    self.assertEqual(result.gains, (min(x[0] for x in attainable), max(x[0] for x in attainable)))
                    self.assertEqual(result.losses, (min(x[1] for x in attainable), max(x[1] for x in attainable)))
                    self.assertEqual(result.discordant, (min(x[2] for x in attainable), max(x[2] for x in attainable)))
                    self.assertEqual(set(result.gain_loss_pairs), {(x[0], x[1]) for x in attainable})

    def test_rejects_different_population_labels(self):
        with self.assertRaises(ValueError):
            paired_binary_bounds.marginal_bounds(6, 2, "batch-a", 6, 4, "batch-b")

    def test_rejects_different_denominators_and_invalid_counts(self):
        cases = (
            (6, 2, "same", 5, 2, "same"),
            (0, 0, "same", 0, 0, "same"),
            (6, -1, "same", 6, 2, "same"),
            (6, 7, "same", 6, 2, "same"),
            (True, 1, "same", True, 1, "same"),
        )
        for args in cases:
            with self.subTest(args=args), self.assertRaises(ValueError):
                paired_binary_bounds.marginal_bounds(*args)


class PairedCountsTests(unittest.TestCase):
    def test_matched_ids_are_counted_directly(self):
        result = paired_binary_bounds.paired_counts(
            {"task-1": 1, "task-2": 0, "task-3": 1},
            {"task-1": 0, "task-2": 0, "task-3": 1},
        )
        self.assertEqual((result.population_size, result.gains, result.losses, result.ties), (3, 1, 0, 2))
        self.assertEqual(result.mode, "observed_pairs")

    def test_single_item_direction_is_explicit(self):
        output = paired_binary_bounds._run_payload({
            "mode": "paired", "a": {"item": 0}, "b": {"item": 1},
        })
        self.assertEqual(output["gains_a_over_b"], 0)
        self.assertEqual(output["losses_a_under_b"], 1)
        self.assertEqual(output["direction_convention"], "gains=A-only (A=1,B=0); losses=B-only (A=0,B=1)")

    def test_rejects_mismatched_ids_and_nonbinary_values(self):
        with self.assertRaises(ValueError):
            paired_binary_bounds.paired_counts({"task-1": 1}, {"task-2": 0})
        with self.assertRaises(ValueError):
            paired_binary_bounds.paired_counts({"task-1": 2}, {"task-1": 0})
        with self.assertRaises(ValueError):
            paired_binary_bounds.paired_counts({"task-1": True}, {"task-1": 0})
        with self.assertRaises(ValueError):
            paired_binary_bounds.paired_counts({}, {})


class CommandLineTests(unittest.TestCase):
    def run_cli(self, payload):
        return subprocess.run(
            [sys.executable, "-I", str(MODULE_PATH)],
            input=json.dumps(payload), text=True, capture_output=True, check=False,
        )

    def test_marginal_cli_labels_conditional_bounds(self):
        result = self.run_cli({
            "mode": "marginal",
            "a": {"population_id": "lookup-7", "population_size": 6, "successes": 2},
            "b": {"population_id": "lookup-7", "population_size": 6, "successes": 4},
        })
        self.assertEqual(result.returncode, 0, result.stderr)
        output = json.loads(result.stdout)
        self.assertEqual(output["gain_count_bounds"], [0, 2])
        self.assertEqual(output["loss_count_bounds"], [2, 4])
        self.assertEqual(output["discordant_count_bounds"], [2, 6])
        self.assertIn("not inferred", output["interpretation"])
        self.assertEqual(output["direction_convention"], "gains=A-only (A=1,B=0); losses=B-only (A=0,B=1)")

    def test_cli_rejects_incompatible_populations(self):
        result = self.run_cli({
            "mode": "marginal",
            "a": {"population_id": "lookup-7", "population_size": 6, "successes": 2},
            "b": {"population_id": "lookup-8", "population_size": 6, "successes": 4},
        })
        self.assertEqual(result.returncode, 2)
        self.assertIn("population labels differ", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_paired_cli_reports_observed_counts(self):
        result = self.run_cli({
            "mode": "paired",
            "a": {"task-1": 1, "task-2": 0, "task-3": 1},
            "b": {"task-1": 0, "task-2": 0, "task-3": 1},
        })
        self.assertEqual(result.returncode, 0, result.stderr)
        output = json.loads(result.stdout)
        self.assertEqual((output["gains_a_over_b"], output["losses_a_under_b"], output["ties"]), (1, 0, 2))
        self.assertEqual(output["mode"], "observed_pairs")


if __name__ == "__main__":
    unittest.main()
