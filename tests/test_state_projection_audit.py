import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "tools" / "state_projection_audit.py"
FIX = ROOT / "tests" / "fixtures"


def run(path, keep, timeout=None):
    return subprocess.run([sys.executable, "-I", str(TOOL), str(path), "--keep", keep], text=True, capture_output=True,
                          timeout=timeout)


def run_rows(rows, keep="x", timeout=None):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "input.json"
        path.write_text(json.dumps({"schema": 1, "rows": rows}), encoding="utf-8")
        return run(path, keep, timeout)


def row(row_id, value, actions, x=1):
    return {"id": row_id, "state": {"x": x}, "value": value, "optimal_actions": actions}


class ProjectionAuditTests(unittest.TestCase):
    def test_omitting_time_finds_value_and_action_conflict(self):
        result = run(FIX / "state_projection_expiry_r03.json", "belief,resolved,remaining")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        payload = json.loads(result.stdout)
        self.assertFalse(payload["sufficient_on_supplied_rows"])
        self.assertEqual(payload["decision_effect"], "NO_AUTHORIZATION")
        self.assertEqual({r["id"] for r in payload["conflicts"][0]["rows"]}, {"ready", "expired"})

    def test_retaining_time_removes_conflict_on_supplied_rows(self):
        result = run(FIX / "state_projection_expiry_r03.json", "belief,resolved,remaining,time_left")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue(json.loads(result.stdout)["sufficient_on_supplied_rows"])

    def test_negative_control_has_no_conflict(self):
        result = run(FIX / "state_projection_expiry_negative_r03.json", "belief,resolved,remaining")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_inexact_json_float_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "input.json"
            path.write_text('{"schema":1,"rows":[{"id":"a","state":{"x":1},"value":0.5,"optimal_actions":["STOP"]}]}', encoding="utf-8")
            result = run(path, "x")
        self.assertEqual(result.returncode, 2)
        self.assertIn("inexact JSON number", result.stdout)

    def test_missing_projection_field_is_invalid(self):
        result = run(FIX / "state_projection_expiry_r03.json", "belief,unknown")
        self.assertEqual(result.returncode, 2)
        self.assertIn("missing projection fields", result.stdout)

    def test_nonstandard_json_constant_in_state_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "input.json"
            path.write_text('{"schema":1,"rows":[{"id":"a","state":{"x":NaN},"value":1,"optimal_actions":["STOP"]}]}', encoding="utf-8")
            result = run(path, "x")
        self.assertEqual(result.returncode, 2)
        self.assertIn("non-standard JSON constant", result.stdout)

    def test_duplicate_json_object_keys_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "input.json"
            path.write_text('{"schema":1,"rows":[{"id":"a","state":{"x":1,"x":2},"value":1,"optimal_actions":["STOP"]}]}', encoding="utf-8")
            result = run(path, "x")
        self.assertEqual(result.returncode, 2)
        self.assertIn("duplicate JSON object key", result.stdout)

    def test_boolean_schema_is_not_integer_version_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "input.json"
            path.write_text('{"schema":true,"rows":[{"id":"a","state":{"x":1},"value":1,"optimal_actions":["STOP"]}]}', encoding="utf-8")
            result = run(path, "x")
        self.assertEqual(result.returncode, 2)
        self.assertIn("schema=1", result.stdout)

    # Added by HORUS r27 for SEMER's tool test (Research #639): each test pins one part.
    def test_same_actions_different_value_conflicts(self):
        result = run_rows([row("a", 1, ["STOP"]), row("b", 2, ["STOP"])])
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertEqual({r["id"] for r in json.loads(result.stdout)["conflicts"][0]["rows"]}, {"a", "b"})

    def test_same_value_different_actions_conflicts(self):
        result = run_rows([row("a", 1, ["STOP"]), row("b", 1, ["GO"])])
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertEqual({r["id"] for r in json.loads(result.stdout)["conflicts"][0]["rows"]}, {"a", "b"})

    def test_boolean_value_is_rejected(self):
        result = run_rows([row("a", True, ["STOP"])])
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("value must be an integer or rational string", result.stdout)

    def test_duplicate_row_id_is_rejected(self):
        result = run_rows([row("a", 1, ["STOP"]), row("a", 1, ["STOP"], x=2)])
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("missing or duplicate id", result.stdout)

    def test_huge_positive_exponent_is_refused_quickly(self):
        result = run_rows([row("a", "1e999999999", ["STOP"])], timeout=10)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("decimal exponent beyond", result.stdout)

    def test_huge_negative_exponent_is_refused_quickly(self):
        result = run_rows([row("a", "1e-999999999", ["STOP"])], timeout=10)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("decimal exponent beyond", result.stdout)

    def test_exponent_at_limit_is_accepted(self):
        result = run_rows([row("a", "1e1000", ["STOP"]), row("b", "1e-1000", ["STOP"], x=2)], timeout=10)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_exponent_above_limit_is_refused(self):
        result = run_rows([row("a", "1e1001", ["STOP"])], timeout=10)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("decimal exponent beyond", result.stdout)


if __name__ == "__main__":
    unittest.main()
