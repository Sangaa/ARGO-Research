"""Adversarial fixture checks on the CLI, including real nonzero exits."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOL = Path(__file__).resolve().parents[1] / "tools" / "session_cycle_guard.py"


def ev(ref):
    return {"ref": ref, "origin": "synthetic_fixture"}


def task(tid="A", methods=None):
    return {"id": tid, "state": "READY", "condition": "head-1",
            "methods": methods if methods is not None else ["git", "api"], "evidence": ev(tid)}


def attempt(seq=0, method="git", aid="a", tid="A"):
    return {"seq": seq, "kind": "attempt", "id": aid, "task": tid,
            "condition": "head-1", "method": method}


def outcome(seq=1, result="DONE", aid="a", ref="receipt-a"):
    return {"seq": seq, "kind": "outcome", "attempt": aid, "result": result,
            "evidence": ev(ref), "owner": "reviewer", "resume_when": "new head"}


class CycleTests(unittest.TestCase):
    def check(self, events=(), tasks=None, **updates):
        data = {"cycle_id": "test", "inventory_complete": True, "inventory_evidence": ev("inventory"),
                "history_complete": True, "history_evidence": ev("history"), "prior_attempts": [],
                "tasks": [task()] if tasks is None else tasks, "events": list(events)}
        data.update(updates)
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "input.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            p = subprocess.run([sys.executable, str(TOOL), str(path)], capture_output=True, text=True)
        return p.returncode, json.loads(p.stdout)

    def test_report_not_stop(self):
        code, out = self.check([{"seq": 0, "kind": "report", "completed_attempts": []}])
        self.assertEqual((code, out["status"]), (0, "CONTINUE_ELIGIBLE_WORK"))
        code, out = self.check([{"seq": 0, "kind": "report", "completed_attempts": []},
                                {"seq": 1, "kind": "end"}])
        self.assertEqual(code, 1)
        self.assertIn("END_WITH_ELIGIBLE_WORK", out["violations"])

    def test_report_without_effect(self):
        code, out = self.check([{"seq": 0, "kind": "report", "completed_attempts": ["a"]}])
        self.assertEqual(code, 1)
        self.assertIn("COMPLETION_CLAIM_WITHOUT_DONE_OUTCOME", out["violations"])

    def test_done_and_end(self):
        code, out = self.check([attempt(), outcome(),
                                {"seq": 2, "kind": "report", "completed_attempts": ["a"]},
                                {"seq": 3, "kind": "end"}])
        self.assertEqual((code, out["status"], out["authority"]), (0, "CYCLE_END_CONSISTENT", "NONE"))

    def test_blocked_try_alternative(self):
        code, out = self.check([attempt(), outcome(result="BLOCKED")])
        self.assertEqual(out["next_actions"], [{"task": "A", "method": "api", "condition": "head-1"}])
        code, out = self.check([attempt(), outcome(result="BLOCKED"), attempt(2, aid="b")])
        self.assertEqual(code, 1)
        self.assertIn("REPEAT_WITHOUT_CONDITION_OR_METHOD_CHANGE", out["violations"])

    def test_cross_cycle_retry(self):
        prior = [{"id": "old", "task": "A", "condition": "head-1", "method": "git",
                  "evidence": ev("old-failure")}]
        code, out = self.check([attempt()], prior_attempts=prior)
        self.assertEqual(code, 1)
        changed = task()
        changed["condition"] = "head-2"
        code, out = self.check(tasks=[changed], prior_attempts=prior)
        self.assertEqual(len(out["next_actions"]), 2)

    def test_blocked_continue_other_task(self):
        code, out = self.check([attempt(), outcome(result="BLOCKED")],
                               tasks=[task(methods=["git"]), task("B", ["api"])])
        self.assertEqual(out["next_actions"], [{"task": "B", "method": "api", "condition": "head-1"}])
        self.assertEqual(out["waiting"][0]["owner"], "reviewer")

    def test_progress_not_done(self):
        code, out = self.check([attempt(), outcome(result="PROGRESS")])
        self.assertEqual((code, out["status"]), (0, "REFRESH_TASK_OBSERVATION"))
        code, out = self.check([attempt(), outcome(result="PROGRESS"), {"seq": 2, "kind": "end"}])
        self.assertEqual(code, 1)

    def test_unresolved_attempt(self):
        code, out = self.check([attempt(), {"seq": 1, "kind": "end"}])
        self.assertEqual(code, 1)
        self.assertIn("END_WITH_UNRESOLVED_OUTCOME", out["violations"])

    def test_stop_precedence(self):
        code, out = self.check([{"seq": 0, "kind": "stop", "reason": "OWNER_STOP", "evidence": ev("stop")}])
        self.assertEqual((code, out["status"], out["next_actions"]), (0, "STOP_RECORDED", []))

    def test_unknown_data(self):
        for updates in ({"inventory_complete": False}, {"history_complete": False},
                        {"inventory_evidence": {}}, {"tasks": [{"id": "A"}]}):
            code, out = self.check(**updates)
            self.assertEqual((code, out["status"]), (2, "UNVERIFIED"))

    def test_reused_receipt(self):
        code, out = self.check([attempt(), outcome(), attempt(2, "api", "b", "B"),
                                outcome(3, aid="b")], tasks=[task(), task("B", ["api"])])
        self.assertEqual(code, 1)
        self.assertIn("REUSED_OUTCOME_REFERENCE", out["violations"])

    def test_wait_after_all_alternatives(self):
        code, out = self.check([attempt(), outcome(result="BLOCKED"),
                                attempt(2, "api", "b"), outcome(3, "BLOCKED", "b", "receipt-b"),
                                {"seq": 4, "kind": "end"}])
        self.assertEqual((code, out["status"]), (0, "CYCLE_END_CONSISTENT"))
        self.assertEqual(out["waiting"][0]["task"], "A")


if __name__ == "__main__":
    unittest.main()
