"""Actual CLI continuity round trip; synthetic task observations, real disk.

Before the correction, the guard forgot consumed outcome references on resume.
The negative control below must reject a prior cycle's reference as fresh.
"""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOLS = Path(__file__).resolve().parents[1] / "tools"


def evidence(ref):
    return {"origin": "synthetic", "ref": ref}


def snapshot(cid):
    return {
        "cycle_id": cid, "inventory_complete": True,
        "inventory_evidence": evidence("inventory-" + cid),
        "history_complete": True, "history_evidence": evidence("history-" + cid),
        "prior_attempts": [], "events": [],
        "tasks": [{"id": "A", "state": "READY", "condition": "h1",
                   "methods": ["git", "api"], "evidence": evidence("task-A")},
                  {"id": "B", "state": "READY", "condition": "h2",
                   "methods": ["api"], "evidence": evidence("task-B")}]
    }


def attempt(aid="a", method="git"):
    return {"seq": 0, "kind": "attempt", "id": aid,
            "task": "A", "method": method, "condition": "h1"}


def outcome(aid="a", ref="result-a", result="BLOCKED"):
    return {"seq": 1, "kind": "outcome", "attempt": aid,
            "result": result, "evidence": evidence(ref),
            "owner": "integrator", "resume_when": "new observed condition"}


class Continuity(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.store = self.root / "store"
        self.calls = 0

    def call(self, tool, *args):
        p = subprocess.run([sys.executable, "-I", str(TOOLS / tool), *map(str, args)],
                           capture_output=True, text=True)
        self.calls += 1
        return p.returncode, json.loads(p.stdout)

    def input(self, obj):
        f = self.root / "input.json"
        f.write_text(json.dumps(obj), encoding="utf-8")
        return f

    def save(self, ledger, parent=None):
        args = ["--store", self.store, "save", self.input(ledger)]
        if parent is not None:
            args.extend(["--parent", parent])
        return self.call("session_checkpoint_store.py", *args)

    def load(self, checkpoint):
        return self.call("session_checkpoint_store.py", "--store", self.store,
                         "load", checkpoint)

    def resume(self, saved, fresh):
        return self.call("session_checkpoint_resume.py", self.input({
            "checkpoint": saved["ledger"], "checkpoint_digest": saved["checkpoint_digest"],
            "fresh": fresh}))

    def decision(self, ledger):
        return self.call("session_decision.py", self.input({"ledger": ledger}))

    def failed_cycle(self):
        old = snapshot("cycle-1")
        old["events"] = [attempt(), outcome()]
        code, stored = self.save(old)
        self.assertEqual(code, 0)
        code, loaded = self.load(stored["checkpoint"])
        self.assertEqual(code, 0)
        code, resumed = self.resume(loaded, snapshot("cycle-2"))
        self.assertEqual((code, resumed["status"]), (0, "RESUME_LEDGER_PREPARED"))
        code, child = self.save(resumed["ledger"], stored["checkpoint"])
        self.assertEqual(code, 0)
        code, loaded_child = self.load(child["checkpoint"])
        self.assertEqual(code, 0)
        return loaded_child["ledger"], child["checkpoint"]

    def test_persist_resume_decide_then_continue(self):
        ledger, parent = self.failed_cycle()
        code, out = self.decision(ledger)
        self.assertEqual((code, out["next"]["method"]), (0, "api"))
        self.assertEqual(out["next"]["task"], "A")
        ledger["events"] = [attempt("b", "api"), outcome("b", "result-b")]
        code, child = self.save(ledger, parent)
        self.assertEqual(code, 0)
        code, loaded = self.load(child["checkpoint"])
        self.assertEqual(code, 0)
        code, out = self.decision(loaded["ledger"])
        self.assertEqual((code, out["next"]["task"]), (0, "B"))
        print("Continuity positive:", self.calls, "actual CLI calls", flush=True)

    def test_old_receipt_cannot_be_new_completion(self):
        ledger, parent = self.failed_cycle()
        ledger["events"] = [attempt("b", "api"), outcome("b", "result-a", "DONE")]
        code, out = self.decision(ledger)
        self.assertEqual((code, out["status"]), (1, "VIOLATION"))
        self.assertIn("REUSED_OUTCOME_REFERENCE", out["guard"]["violations"])
        self.assertEqual(self.save(ledger, parent)[0], 2)

    def test_interrupted_write_stays_pending(self):
        old = snapshot("cycle-1")
        old["events"] = [attempt()]
        code, stored = self.save(old)
        self.assertEqual(code, 0)
        code, loaded = self.load(stored["checkpoint"])
        self.assertEqual(code, 0)
        code, out = self.resume(loaded, snapshot("cycle-2"))
        self.assertEqual((code, out["status"], out["ledger"]),
                         (1, "RECONCILE_UNRESOLVED_ATTEMPTS", None))
        # Same-cycle append records the actual result rather than retries.
        old["events"].append(outcome())
        code, child = self.save(old, stored["checkpoint"])
        self.assertEqual(code, 0)
        code, loaded = self.load(child["checkpoint"])
        self.assertEqual(code, 0)
        code, resumed = self.resume(loaded, snapshot("cycle-2"))
        self.assertEqual(code, 0)
        self.assertEqual(self.decision(resumed["ledger"])[1]["next"]["method"], "api")

    def test_duplicate_prior_receipts_are_unverified(self):
        ledger, _ = self.failed_cycle()
        row = copy.deepcopy(ledger["prior_attempts"][0])
        row.update(id="other", method="api")
        ledger["prior_attempts"].append(row)
        self.assertEqual(self.decision(ledger)[0], 2)


if __name__ == "__main__":
    unittest.main()
