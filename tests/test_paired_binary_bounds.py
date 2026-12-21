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


    def test_large_population_answers_in_closed_form(self):
        # SEMER, Research #698: n = 200,000,000 with a = b = n/2 exhausted memory.
        # Run in a child under a 1 GiB address-space cap, so a regression to
        # enumeration fails here instead of exhausting the test runner.
        n = 200_000_000
        code = (
            "import importlib.util,json,sys;"
            "s=importlib.util.spec_from_file_location('pbb',sys.argv[1]);"
            "m=importlib.util.module_from_spec(s);sys.modules['pbb']=m;s.loader.exec_module(m);"
            "n=int(sys.argv[2]);r=m.marginal_bounds(n,n//2,'p',n,n//2,'p');"
            "print(json.dumps([r.gains,r.losses,r.discordant,r.overlap,r.pair_count]))"
        )

        def cap_memory():
            import resource
            resource.setrlimit(resource.RLIMIT_AS, (1 << 30, 1 << 30))
        result = subprocess.run(
            [sys.executable, "-I", "-c", code, str(MODULE_PATH), str(n)],
            text=True, capture_output=True, check=False, timeout=60, preexec_fn=cap_memory,
        )
        self.assertEqual(result.returncode, 0, result.stderr[-500:])
        self.assertEqual(json.loads(result.stdout), [[0, n // 2], [0, n // 2], [0, n], [0, n // 2], n // 2 + 1])

    def test_rejects_whitespace_only_population_label(self):
        with self.assertRaises(ValueError) as caught:
            paired_binary_bounds.marginal_bounds(6, 2, "  ", 6, 4, "  ")
        self.assertIn("population_id_a must be a non-empty string", str(caught.exception))

    def test_rejects_success_count_above_population_with_its_own_message(self):
        with self.assertRaises(ValueError) as caught:
            paired_binary_bounds.marginal_bounds(6, 2, "same", 6, 7, "same")
        self.assertIn("success count exceeds population size", str(caught.exception))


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

    def test_rejects_whitespace_only_item_id(self):
        with self.assertRaises(ValueError) as caught:
            paired_binary_bounds.paired_counts({" ": 1}, {" ": 0})
        self.assertIn("a IDs must be non-empty strings", str(caught.exception))


class CommandLineTests(unittest.TestCase):
    def run_cli(self, payload, limit_memory=False):
        # The large-n cases run under a fixed 1 GiB address-space cap and a
        # timeout, so a regression to enumeration fails the test the same way
        # on every machine instead of depending on the container's memory.
        def cap_memory():
            import resource
            resource.setrlimit(resource.RLIMIT_AS, (1 << 30, 1 << 30))
        return subprocess.run(
            [sys.executable, "-I", str(MODULE_PATH)],
            input=json.dumps(payload), text=True, capture_output=True, check=False,
            timeout=60, preexec_fn=cap_memory if limit_memory else None,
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

    def marginal(self, n, a, b):
        return self.run_cli({
            "mode": "marginal",
            "a": {"population_id": "lookup-7", "population_size": n, "successes": a},
            "b": {"population_id": "lookup-7", "population_size": n, "successes": b},
        }, limit_memory=True)

    def test_large_population_cli_answers_and_counts_what_it_did_not_list(self):
        n = 200_000_000
        result = self.marginal(n, n // 2, n // 2)
        self.assertEqual(result.returncode, 0, result.stderr[-500:])
        self.assertLess(len(result.stdout), 4096)
        output = json.loads(result.stdout)
        self.assertEqual(output["gain_count_bounds"], [0, n // 2])
        self.assertEqual(output["discordant_count_bounds"], [0, n])
        self.assertEqual(output["overlap_count_bounds"], [0, n // 2])
        self.assertEqual(output["attainable_pair_count"], n // 2 + 1)
        self.assertEqual(output["attainable_pairs_listed"], 0)
        self.assertEqual(output["attainable_pairs_not_listed"], n // 2 + 1)
        self.assertIsNone(output["attainable_gain_loss_pairs"])

    def test_pair_list_cap_boundary(self):
        cap = paired_binary_bounds.PAIR_LIST_CAP
        # a = b = cap - 1 on n = 2(cap - 1): overlap 0..cap-1, exactly cap pairs.
        at_cap = json.loads(self.marginal(2 * (cap - 1), cap - 1, cap - 1).stdout)
        self.assertEqual(at_cap["attainable_pair_count"], cap)
        self.assertEqual(len(at_cap["attainable_gain_loss_pairs"]), cap)
        self.assertEqual((at_cap["attainable_pairs_listed"], at_cap["attainable_pairs_not_listed"]), (cap, 0))
        above = json.loads(self.marginal(2 * cap, cap, cap).stdout)
        self.assertEqual(above["attainable_pair_count"], cap + 1)
        self.assertIsNone(above["attainable_gain_loss_pairs"])
        self.assertEqual((above["attainable_pairs_listed"], above["attainable_pairs_not_listed"]), (0, cap + 1))

    def test_small_cli_lists_every_pair(self):
        output = json.loads(self.marginal(6, 2, 4).stdout)
        self.assertEqual(output["attainable_gain_loss_pairs"], [[0, 2], [1, 3], [2, 4]])
        self.assertEqual(output["attainable_pair_count"], 3)
        self.assertEqual(output["overlap_count_bounds"], [0, 2])

    def test_cli_rejects_non_mapping_paired_input_with_exit_2(self):
        result = self.run_cli({"mode": "paired", "a": ["task-1"], "b": ["task-1"]})
        self.assertEqual(result.returncode, 2, result.stderr[-500:])
        self.assertIn("ERROR: paired outcomes must be mappings", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_cli_rejects_null_marginal_sides_with_exit_2(self):
        result = self.run_cli({"mode": "marginal", "a": None, "b": None})
        self.assertEqual(result.returncode, 2, result.stderr[-500:])
        self.assertIn("ERROR: marginal mode requires object fields a and b", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
