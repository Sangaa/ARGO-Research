import importlib.util
import io
import itertools
import json
import pathlib
import tempfile
import unittest
from contextlib import redirect_stdout


MODULE = pathlib.Path(__file__).parents[1] / "tools/need_sentinel/history_gate.py"
SPEC = importlib.util.spec_from_file_location("need_sentinel_history", MODULE)
history_gate = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(history_gate)

QUERY_MODULE = pathlib.Path(__file__).parents[1] / "tools/need_sentinel/query_choice_r01.py"
QUERY_SPEC = importlib.util.spec_from_file_location("need_sentinel_query_choice", QUERY_MODULE)
query_choice = importlib.util.module_from_spec(QUERY_SPEC)
QUERY_SPEC.loader.exec_module(query_choice)


def case(order, *, digest="tree-A", complete=True):
    events = [
        {"kind": kind, "seq": n, "subject_digest": digest, "attempt_id": "attempt-A", "checkpoint_id": "checkpoint-A"}
        for n, kind in enumerate(order, start=1)
    ]
    return {"decision_sensitive": True, "tree_digest": "tree-A", "attempt_id": "attempt-A", "latest_checkpoint": "checkpoint-A", "history_complete": complete, "events": events}


class HistoryGateTests(unittest.TestCase):
    def test_all_six_orders_have_one_toy_rule_ready_order(self):
        outcomes = {
            order: history_gate.evaluate(case(order))["status"]
            for order in itertools.permutations(("matrix", "review", "target"))
        }
        self.assertEqual(sum(status == "READY" for status in outcomes.values()), 1)
        self.assertEqual(outcomes[("matrix", "review", "target")], "READY")
        self.assertEqual(sum(status == "HOLD" for status in outcomes.values()), 5)

    def test_equal_tree_with_review_before_matrix_is_hold(self):
        result = history_gate.evaluate(case(("review", "matrix", "target")))
        self.assertEqual(result["status"], "HOLD")
        self.assertFalse(result["decision_signature"]["matrix_before_review"])

    def test_wrong_review_binding_is_hold(self):
        request = case(("matrix", "review", "target"))
        request["events"][1]["subject_digest"] = "tree-other"
        self.assertEqual(history_gate.evaluate(request)["status"], "HOLD")

    def test_wrong_target_binding_is_hold(self):
        request = case(("matrix", "review", "target"))
        request["events"][2]["subject_digest"] = "tree-other"
        result = history_gate.evaluate(request)
        self.assertEqual(result["status"], "HOLD")
        self.assertFalse(result["decision_signature"]["same_tree_binding"])

    def test_missing_or_incomplete_history_is_unknown(self):
        missing = case(("matrix", "target"))
        incomplete = case(("matrix", "review", "target"), complete=False)
        self.assertEqual(history_gate.evaluate(missing)["status"], "UNKNOWN")
        self.assertEqual(history_gate.evaluate(incomplete)["status"], "UNKNOWN")

    def test_duplicate_kind_and_duplicate_order_are_unknown(self):
        duplicate_kind = case(("matrix", "review", "target"))
        duplicate_kind["events"][2]["kind"] = "review"
        duplicate_order = case(("matrix", "review", "target"))
        duplicate_order["events"][2]["seq"] = 2
        self.assertEqual(history_gate.evaluate(duplicate_kind)["status"], "UNKNOWN")
        duplicate_order_result = history_gate.evaluate(duplicate_order)
        self.assertEqual(duplicate_order_result["status"], "UNKNOWN")
        self.assertEqual(duplicate_order_result["reason"], "EVENT_ORDER_AMBIGUOUS")

    def test_missing_required_event_kind_has_specific_reason(self):
        request = case(("matrix", "review", "target"))
        request["events"] = [
            event for event in request["events"] if event["kind"] != "review"
        ]
        result = history_gate.evaluate(request)
        self.assertEqual(result["status"], "UNKNOWN")
        self.assertEqual(result["reason"], "REQUIRED_EVENT_MISSING")
        self.assertEqual(result["retrieve"], "event_order_and_binding")
        self.assertEqual(result["decision_effect"], "NO_AUTHORIZATION")

    def test_invalid_tree_digest_is_unknown(self):
        self.assertEqual(history_gate.evaluate({})["status"], "UNKNOWN")

    def test_consistent_caller_supplied_old_checkpoint_is_not_authenticated(self):
        request = case(("matrix", "review", "target"))
        request["latest_checkpoint"] = "checkpoint-old"
        for event in request["events"]:
            event["checkpoint_id"] = "checkpoint-old"
        result = history_gate.evaluate(request)
        self.assertEqual(result["status"], "READY")
        self.assertEqual(result["decision_effect"], "NO_AUTHORIZATION")

    def test_state_dependent_query_model_exactly_enumerates_policies(self):
        results = query_choice.evaluate_all()
        self.assertEqual(results["1/4"]["posterior_good_after_miss"], "1/2")
        self.assertEqual(results["1/4"]["optimal_policy"], "target_then_full_on_miss")
        self.assertEqual(results["1/4"]["policy_costs"]["target_then_full_on_miss"], "77/640")
        self.assertEqual(results["1/16"]["posterior_good_after_miss"], "1/6")
        self.assertEqual(results["1/16"]["optimal_policy"], "target_then_stop_on_miss")
        self.assertEqual(results["1/16"]["policy_costs"]["target_then_stop_on_miss"], "7/128")

    def test_state_dependent_query_model_reports_exact_ties(self):
        results = query_choice.evaluate_all()
        self.assertEqual(results["1/32"]["optimal_policy"], "tie")
        self.assertEqual(results["1/32"]["optimal_policies"], [
            "stop", "target_then_stop_on_miss"
        ])
        self.assertEqual(results["1/32"]["minimum_cost"], "1/32")
        self.assertEqual(results["1/8"]["optimal_policy"], "tie")
        self.assertEqual(results["1/8"]["optimal_policies"], [
            "target_then_stop_on_miss", "target_then_full_on_miss"
        ])
        self.assertEqual(results["1/8"]["minimum_cost"], "13/128")

    def test_complete_gate_outcomes_remain_advisory_under_query_model(self):
        good = history_gate.evaluate(case(("matrix", "review", "target")))
        bad = history_gate.evaluate(case(("review", "matrix", "target")))
        self.assertEqual(good["status"], "READY")
        self.assertEqual(bad["status"], "HOLD")
        self.assertEqual(good["decision_effect"], "NO_AUTHORIZATION")
        self.assertEqual(bad["decision_effect"], "NO_AUTHORIZATION")

    def test_decision_insensitive_task_does_not_request_history(self):
        result = history_gate.evaluate({"decision_sensitive": False})
        self.assertEqual(result["status"], "NOT_APPLICABLE")
        self.assertNotIn("retrieve", result)
        self.assertEqual(result["decision_effect"], "NO_AUTHORIZATION")

    def test_stale_or_foreign_attempt_is_unknown_even_with_same_tree(self):
        request = case(("matrix", "review", "target"))
        request["events"][1]["attempt_id"] = "attempt-previous"
        result = history_gate.evaluate(request)
        self.assertEqual(result["status"], "UNKNOWN")
        self.assertEqual(result["reason"], "STALE_OR_FOREIGN_ATTEMPT")

    def test_stale_checkpoint_is_unknown_even_with_same_tree_and_attempt(self):
        request = case(("matrix", "review", "target"))
        request["events"][1]["checkpoint_id"] = "checkpoint-old"
        result = history_gate.evaluate(request)
        self.assertEqual(result["status"], "UNKNOWN")
        self.assertEqual(result["reason"], "STALE_OR_FOREIGN_CHECKPOINT")

    def test_empty_digest_is_unknown_not_hold(self):
        request = case(("matrix", "review", "target"))
        request["events"][1]["subject_digest"] = ""
        self.assertEqual(history_gate.evaluate(request)["status"], "UNKNOWN")

    def test_invalid_cli_request_still_has_no_authorization_marker(self):
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8") as request_file:
            request_file.write("[]")
            request_file.flush()
            output = io.StringIO()
            with redirect_stdout(output):
                exit_code = history_gate.main([request_file.name])
        result = json.loads(output.getvalue())
        self.assertEqual(exit_code, 2)
        self.assertEqual(result["status"], "UNKNOWN")
        self.assertEqual(result["decision_effect"], "NO_AUTHORIZATION")


if __name__ == "__main__":
    unittest.main()
