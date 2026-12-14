import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "tools" / "state_projection_audit.py"
FIX = ROOT / "tests" / "fixtures"


def run(path, keep):
    return subprocess.run([sys.executable, "-I", str(TOOL), str(path), "--keep", keep], text=True, capture_output=True)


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


if __name__ == "__main__":
    unittest.main()
