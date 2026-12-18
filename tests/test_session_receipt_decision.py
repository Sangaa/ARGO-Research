"""Actual command receipt + decision CLI; no live task completion inference."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOLS = Path(__file__).resolve().parents[1] / "tools"


def ev(ref):
    return {"origin": "fixture", "ref": ref}


class ReceiptDecision(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.receipts = self.root / "receipts"
        self.receipts.mkdir()
        self.dest = self.receipts / "a1"
        self.ledger = {"cycle_id": "c1", "inventory_complete": True,
                       "inventory_evidence": ev("inventory"), "history_complete": True,
                       "history_evidence": ev("history"), "prior_attempts": [],
                       "tasks": [{"id": "A", "state": "READY", "condition": "h1",
                                  "methods": ["python", "api"], "evidence": ev("A")},
                                 {"id": "B", "state": "READY", "condition": "h2",
                                  "methods": ["api"], "evidence": ev("B")}],
                       "events": [{"seq": 0, "kind": "attempt", "id": "a1",
                                   "task": "A", "condition": "h1", "method": "python"}]}

    def call(self, tool, *args):
        p = subprocess.run([sys.executable, "-I", str(TOOLS / tool), *map(str, args)],
                           cwd=self.root, capture_output=True, text=True)
        return p.returncode, json.loads(p.stdout)

    def command(self, code, timeout=30):
        _, out = self.call("session_command_receipt.py", "run", "--dest", self.dest,
                           "--cwd", self.root, "--cycle", "c1", "--attempt", "a1",
                           "--task", "A", "--method", "python", "--condition", "h1",
                           "--timeout", timeout, "--", sys.executable, "-I", "-c", code)
        return out["receipt_sha256"]

    def outcome(self, result):
        self.ledger["events"].append({"seq": 1, "kind": "outcome", "attempt": "a1",
             "result": result, "evidence": ev("reported-effect"),
             "owner": "integrator", "resume_when": "changed condition"})

    def decision(self, claims=None, **extra):
        data = {"ledger": self.ledger}
        if claims is not None:
            data["command_receipts"] = claims
        data.update(extra)
        f = self.root / "input.json"
        f.write_text(json.dumps(data), encoding="utf-8")
        return self.call("session_decision.py", f, "--receipt-root", self.receipts)

    def test_zero_exit_not_done_evidence(self):
        sha = self.command("print('actual')")
        self.outcome("DONE")
        code, out = self.decision({"a1": sha})
        self.assertEqual((code, out["next"]["task"]), (0, "B"))
        self.assertEqual(out["command_receipts"][0]["task_effect"], "NOT_VERIFIED")
        self.assertEqual(out["completion_evidence"][0]["status"], "REPORTED_ONLY")
        self.assertEqual(out["unverified_completion_attempts"], ["a1"])
        self.assertNotIn("argv", json.dumps(out["command_receipts"]))

    def test_nonzero_with_reported_blocker(self):
        sha = self.command("raise SystemExit(7)")
        self.outcome("BLOCKED")
        code, out = self.decision({"a1": sha})
        self.assertEqual((code, out["next"]["method"]), (0, "api"))
        self.assertEqual(out["command_receipts"][0]["exit"], 7)

    def test_timeout_does_not_justify_retry(self):
        sha = self.command("import time; time.sleep(5)", timeout=1)
        self.outcome("BLOCKED")
        code, out = self.decision({"a1": sha})
        self.assertEqual((code, out["status"]), (1, "RECONCILE_COMMAND_RECEIPTS"))
        self.assertIsNone(out["next"])
        self.assertEqual([x["task"] for x in out["other_candidates_unverified"]], ["B"])

    def test_missing_or_altered_receipt(self):
        sha = self.command("print(1)")
        self.outcome("BLOCKED")
        (self.dest / "stdout.bin").write_bytes(b"altered")
        code, out = self.decision({"a1": sha})
        self.assertEqual((code, out["command_receipts"][0]["status"]), (1, "UNVERIFIED"))
        (self.dest / "receipt.json").unlink()
        code, out = self.decision({"a1": sha})
        self.assertEqual((code, out["command_receipts"][0]["status"]),
                         (1, "ATTEMPT_EFFECT_UNRESOLVED"))

    def test_open_attempt_and_stop(self):
        sha = self.command("print(1)")
        code, out = self.decision({"a1": sha})
        self.assertEqual((out["status"], out["next"]), ("RESOLVE_OUTCOME", None))
        self.assertEqual(out["receipt_reconciliation"], ["a1"])
        code, out = self.decision({"invalid": "x"}, stop={
            "reason": "OWNER_STOP", "evidence": ev("stop")})
        self.assertEqual((code, out["status"]), (0, "STOP_RECORDED"))
        self.assertNotIn("command_receipts", out)

    def test_wrong_attempt_not_silently_ignored(self):
        self.assertEqual(self.decision({"unknown": "a"*64})[0], 2)
        self.assertEqual(self.decision()[1]["status"], "RESOLVE_OUTCOME")


    # HERMUZ tool test C (Research #571): three guards in session_decision
    # whose removal no test noticed. Each case holds every other input valid
    # and pins the exact status, exit code and next_decision.
    def blocked_single_method(self):
        self.ledger["tasks"] = [{"id": "A", "state": "READY", "condition": "h1",
                                 "methods": ["python"], "evidence": ev("A")}]
        self.outcome("BLOCKED")

    def test_unverified_receipt_with_no_next_action_is_not_end(self):
        # guard at session_decision.py:163 (`if out.get("receipt_reconciliation")`)
        self.blocked_single_method()
        code, out = self.decision({"a1": "0" * 64})
        self.assertEqual(out["receipt_reconciliation"], ["a1"])
        self.assertEqual(out["next_decision"], "RECONCILE_COMMAND_RECEIPTS_AND_TASK_EFFECT")
        self.assertEqual((code, out["next"]), (1, None))

    def test_unverified_receipt_status_is_reconcile_not_end(self):
        # guard at session_decision.py:165 (`if out["status"] != "RESOLVE_OUTCOME"`):
        # next_decision alone is set above it, so the status is pinned on its own.
        self.blocked_single_method()
        code, out = self.decision({"a1": "0" * 64})
        self.assertEqual(out["status"], "RECONCILE_COMMAND_RECEIPTS")
        self.assertNotEqual(out["status"], "END_OR_WAIT_CONSISTENT")
        self.assertEqual(code, 1)

    def test_violation_is_not_masked_by_a_done_outcome(self):
        # guard at session_decision.py:120 (early return on VIOLATION/STOP_RECORDED)
        self.outcome("DONE")
        self.ledger["events"].append({"seq": 2, "kind": "attempt", "id": "a9",
                                      "task": "ZZZ", "condition": "h1", "method": "python"})
        code, out = self.decision()
        self.assertEqual((code, out["status"]), (1, "VIOLATION"))
        self.assertEqual(out["completion_evidence"], [])
        self.assertNotIn("unverified_completion_attempts", out)

if __name__ == "__main__":
    unittest.main()
