import importlib.util
import json
import pathlib
import sys
import unittest
from fractions import Fraction


ROOT = pathlib.Path(__file__).parents[1]
TOOLS = ROOT / "active-perception/finite-info-game-r01"


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


solver = load_module("finite_info_game_solver", TOOLS / "solver.py")
generator = load_module("finite_info_game_generator", TOOLS / "generate_examples.py")
verifier = load_module("finite_info_game_verifier", TOOLS / "verify_examples.py")


class FiniteInfoGameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.suite = json.loads((TOOLS / "examples.json").read_text(encoding="utf-8"))
        cls.examples = cls.suite["examples"]

    def test_seeded_generator_reproduces_committed_examples(self):
        self.assertEqual(generator.generate(9276, 10), self.suite)

    def test_insufficient_evidence_control_abstains(self):
        first = self.examples[0]
        cert = first["certificate"]
        self.assertEqual(cert["first_action_kind"], "stop")
        self.assertEqual(cert["optimal_first_action"], "abstain")
        self.assertEqual(cert["value"], "1/10")
        self.assertGreater(Fraction(cert["baselines"]["greedy_regret_exact"]), 0)

    def test_same_world_different_goal_changes_unique_optimal_first_question(self):
        by_world = {}
        for row in self.examples:
            by_world.setdefault(row["puzzle"]["world_id"], []).append(row)
        pairs = [rows for rows in by_world.values() if len(rows) > 1]
        self.assertTrue(pairs)
        pair = pairs[0]
        self.assertEqual(pair[0]["puzzle"]["prior"], pair[1]["puzzle"]["prior"])
        self.assertEqual(pair[0]["puzzle"]["questions"], pair[1]["puzzle"]["questions"])
        self.assertNotEqual(pair[0]["puzzle"]["goal"], pair[1]["puzzle"]["goal"])
        self.assertNotEqual(pair[0]["certificate"]["optimal_first_action"],
                            pair[1]["certificate"]["optimal_first_action"])
        self.assertGreater(Fraction(pair[0]["certificate"]["uniqueness_margin"]), 0)
        self.assertGreater(Fraction(pair[1]["certificate"]["uniqueness_margin"]), 0)

    def test_suite_includes_cost_and_entropy_counterexamples(self):
        self.assertGreaterEqual(self.suite["optimal_first_question_count"], 3)
        self.assertTrue(self.suite["has_entropy_greedy_counterexample"])
        self.assertTrue(self.suite["has_cheapest_first_counterexample"])
        self.assertTrue(any(Fraction(row["certificate"]["baselines"]["greedy_regret_exact"]) > 0
                            for row in self.examples if row["certificate"]["baselines"]["greedy_regret_exact"]))
        self.assertTrue(any(Fraction(row["certificate"]["baselines"]["cheapest_regret_exact"]) > 0
                            for row in self.examples if row["certificate"]["baselines"]["cheapest_regret_exact"]))

    def test_every_certificate_decomposes_exact_expected_cost(self):
        for row in self.examples:
            cert = row["certificate"]
            self.assertEqual(Fraction(cert["value"]),
                             Fraction(cert["expected_question_cost"]) +
                             Fraction(cert["expected_terminal_loss"]))
            self.assertEqual(cert["objective"], "expected_question_cost_plus_terminal_loss")

    def test_unavailable_questions_are_never_in_policy_search(self):
        row = self.examples[0]
        puzzle = solver.load_puzzle(row["puzzle"])
        cert = solver.solve(puzzle)
        self.assertEqual(cert["available_questions"], ["uninformative"])
        self.assertNotIn("ASK:unavailable_precise", [x["choice"] for x in cert["root_options"]])

    def test_policy_never_repeats_a_question_and_root_certificate_matches(self):
        for row in self.examples:
            cert = row["certificate"]
            root_values = [Fraction(option["value"]) for option in cert["root_options"]]
            self.assertEqual(Fraction(cert["value"]), min(root_values))
            def check(policy, asked):
                if policy["kind"] == "stop":
                    return
                question = policy["question"]
                self.assertNotIn(question, asked)
                for branch in policy["branches"]:
                    check(branch["policy"], asked | {question})
            check(cert["policy"], set())

    def test_non_boolean_availability_is_rejected(self):
        data = json.loads(json.dumps(self.examples[0]["puzzle"]))
        data["questions"][0]["available"] = "false"
        with self.assertRaisesRegex(ValueError, "availability must be a boolean"):
            solver.load_puzzle(data)

    def test_solver_rejects_malformed_optional_belief_and_question_mask(self):
        puzzle = solver.load_puzzle(self.examples[0]["puzzle"])
        with self.assertRaisesRegex(ValueError, "belief length"):
            solver.solve(puzzle, belief=(Fraction(1),))
        with self.assertRaisesRegex(ValueError, "belief must be a probability vector"):
            solver.solve(puzzle, belief=tuple(Fraction(1) for _ in puzzle.states))
        unavailable_i = next(i for i, q in enumerate(puzzle.questions) if not q.available)
        with self.assertRaisesRegex(ValueError, "remaining_mask"):
            solver.solve(puzzle, remaining_mask=(1 << unavailable_i))
        with self.assertRaisesRegex(ValueError, "remaining_mask"):
            solver.solve(puzzle, remaining_mask=-1)
        with self.assertRaisesRegex(ValueError, "remaining_mask"):
            solver.solve(puzzle, remaining_mask=(1 << len(puzzle.questions)))

    def test_independent_verifier_checks_all_policy_nodes_and_root_options(self):
        checked = verifier.verify_suite(self.suite)
        self.assertEqual(len(checked), 10)
        self.assertEqual(sum(row["policy_nodes"] for row in checked), 40)

    def test_independent_verifier_rejects_corrupted_certificate(self):
        import copy
        broken = copy.deepcopy(self.suite)
        broken["examples"][1]["certificate"]["root_options"][0]["value"] = "0"
        broken["examples"] = [broken["examples"][1]]
        broken["count"] = 1
        with self.assertRaisesRegex(ValueError, "root option values"):
            verifier.verify_suite(broken)

    def test_independent_verifier_rejects_inconsistent_child_value(self):
        import copy
        broken = copy.deepcopy(self.suite)
        branch = broken["examples"][1]["certificate"]["policy"]["branches"][0]
        branch["child_value"] = "999"
        with self.assertRaisesRegex(ValueError, "wrong child value"):
            verifier.verify_suite(broken)

    def test_independent_verifier_rejects_extra_posterior_state(self):
        import copy
        broken = copy.deepcopy(self.suite)
        branch = broken["examples"][1]["certificate"]["policy"]["branches"][0]
        branch["posterior"]["ghost"] = "0"
        with self.assertRaisesRegex(ValueError, "posterior state keys"):
            verifier.verify_suite(broken)

    def test_independent_verifier_rejects_extra_certificate_prior_state(self):
        import copy
        broken = copy.deepcopy(self.suite)
        broken["examples"][1]["certificate"]["prior"]["ghost"] = "1"
        with self.assertRaisesRegex(ValueError, "certificate prior keys"):
            verifier.verify_suite(broken)

    def test_independent_verifier_rejects_extra_model_prior_state(self):
        import copy
        broken = copy.deepcopy(self.suite)
        broken["examples"][1]["puzzle"]["prior"]["ghost"] = "1"
        with self.assertRaisesRegex(ValueError, "prior must define exactly"):
            verifier.verify_suite(broken)

    def test_independent_verifier_rejects_mismatched_puzzle_name(self):
        import copy
        broken = copy.deepcopy(self.suite)
        broken["examples"][1]["certificate"]["puzzle"] = "insufficient-evidence-control"
        with self.assertRaisesRegex(ValueError, "puzzle name does not match"):
            verifier.verify_suite(broken)

    def test_independent_verifier_accepts_solver_certificate_for_numeric_name(self):
        import copy
        puzzle_data = copy.deepcopy(self.examples[1]["puzzle"])
        puzzle_data["name"] = 7
        puzzle = solver.load_puzzle(puzzle_data)
        certificate = solver.solve(puzzle)
        self.assertEqual(certificate["puzzle"], "7")
        checked = verifier.verify_one(puzzle_data, certificate)
        self.assertEqual(checked["puzzle"], "7")

    def test_independent_verifier_rejects_empty_suite_and_parser_mismatches(self):
        import copy
        empty = copy.deepcopy(self.suite)
        empty["examples"] = []
        with self.assertRaisesRegex(ValueError, "at least one example"):
            verifier.verify_suite(empty)

        extra_state = copy.deepcopy(self.suite)
        puzzle = extra_state["examples"][0]["puzzle"]
        question = puzzle["questions"][0]
        question["likelihoods"]["ghost"] = dict(question["likelihoods"]["s0"])
        with self.assertRaisesRegex(ValueError, "exactly the declared states"):
            verifier.verify_suite({**extra_state, "examples": [extra_state["examples"][0]], "count": 1})

        extra_action = copy.deepcopy(self.suite)
        puzzle = extra_action["examples"][0]["puzzle"]
        puzzle["losses"]["ghost"] = dict(puzzle["losses"]["abstain"])
        with self.assertRaisesRegex(ValueError, "losses must define exactly"):
            verifier.verify_suite({**extra_action, "examples": [extra_action["examples"][0]], "count": 1})

    def test_verifier_cli_handles_zero_denominator_without_traceback(self):
        import contextlib
        import copy
        import io
        import tempfile
        from unittest.mock import patch

        broken = copy.deepcopy(self.suite)
        branch = broken["examples"][1]["certificate"]["policy"]["branches"][0]
        branch["child_value"] = "1/0"
        with tempfile.TemporaryDirectory() as tempdir:
            examples_path = pathlib.Path(tempdir) / "examples.json"
            examples_path.write_text(json.dumps(broken), encoding="utf-8")
            output = io.StringIO()
            with patch.object(sys, "argv", ["verify_examples.py", "--examples", str(examples_path)]), \
                 contextlib.redirect_stdout(output):
                exit_code = verifier.main()
        self.assertEqual(exit_code, 2)
        self.assertIn("INVALID:", output.getvalue())
        self.assertNotIn("Traceback", output.getvalue())

    def test_invalid_probability_mass_is_rejected(self):
        data = dict(self.examples[0]["puzzle"])
        data["prior"] = dict(data["prior"])
        data["prior"]["s0"] = "1/3"
        with self.assertRaises(ValueError):
            solver.load_puzzle(data)


if __name__ == "__main__":
    unittest.main()
