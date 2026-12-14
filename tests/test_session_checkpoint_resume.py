"""Checkpoint replay controls, including actual CLI nonzero paths."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOL = Path(__file__).resolve().parents[1] / "tools" / "session_checkpoint_resume.py"


def receipt(ref):
    return {"origin": "synthetic", "ref": ref}


def task(tid="A", state="READY", condition="head-1"):
    t = {"id": tid, "state": state, "condition": condition,
         "methods": ["git", "api"] if state == "READY" else [], "evidence": receipt(tid)}
    if state == "WAITING":
        t.update(owner="reviewer", resume_when="new head")
    return t


def attempt():
    return {"seq": 0, "kind": "attempt", "id": "a", "task": "A",
            "method": "git", "condition": "head-1"}


def outcome(result="BLOCKED"):
    return {"seq": 1, "kind": "outcome", "attempt": "a", "result": result,
            "evidence": receipt("effect"), "owner": "reviewer", "resume_when": "new head"}


def ledger(cid, tasks, events=()):
    return {"cycle_id": cid, "inventory_complete": True, "inventory_evidence": receipt(cid),
            "history_complete": True, "history_evidence": receipt("history"),
            "prior_attempts": [], "tasks": tasks, "events": list(events)}


class Resume(unittest.TestCase):
    def check(self, old=None, fresh=None, **updates):
        old = old if old is not None else ledger("old", [task()], [attempt(), outcome()])
        fresh = fresh if fresh is not None else ledger("new", [task()])
        data = {"checkpoint": old, "fresh": fresh,
                "checkpoint_digest": hashlib.sha256(json.dumps(
                    old, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()}
        data.update(updates)
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "input.json"
            f.write_text(json.dumps(data), encoding="utf-8")
            p = subprocess.run([sys.executable, "-I", str(TOOL), str(f)],
                               capture_output=True, text=True)
            return p.returncode, json.loads(p.stdout)

    def test_failed_method_carried_and_alternative_remains(self):
        code, out = self.check()
        self.assertEqual((code, out["status"]), (0, "RESUME_LEDGER_PREPARED"))
        self.assertEqual(out["ledger"]["prior_attempts"][0]["id"], "a")
        self.assertEqual(out["guard"]["next_actions"],
                         [{"task": "A", "method": "api", "condition": "head-1"}])

    def test_changed_condition_allows_new_attempt(self):
        code, out = self.check(fresh=ledger("new", [task(condition="head-2")]))
        self.assertEqual(code, 0)
        self.assertEqual(len(out["guard"]["next_actions"]), 2)

    def test_unresolved_write_never_replayed(self):
        code, out = self.check(old=ledger("old", [task()], [attempt()]))
        self.assertEqual((code, out["status"], out["ledger"]),
                         (1, "RECONCILE_UNRESOLVED_ATTEMPTS", None))

    def test_disappearance_not_completion(self):
        code, out = self.check(fresh=ledger("new", [task("B")]))
        self.assertEqual(code, 1)
        self.assertEqual(out["issues"][0]["reason"], "NOT_OBSERVED_VERIFY_DISPOSITION")

    def test_done_cannot_be_silently_reopened(self):
        code, out = self.check(old=ledger("old", [task()], [attempt(), outcome("DONE")]))
        self.assertEqual(code, 1)
        self.assertEqual(out["issues"][0]["reason"], "PRIOR_DONE_DISPOSITION_CHANGED")

    def test_waiting_same_condition(self):
        code, out = self.check(old=ledger("old", [task(state="WAITING")]))
        self.assertEqual(code, 1)
        self.assertEqual(out["issues"][0]["reason"], "WAITING_CONDITION_UNCHANGED")

    def test_progress_requires_new_condition(self):
        code, out = self.check(old=ledger("old", [task()], [attempt(), outcome("PROGRESS")]))
        self.assertEqual(code, 1)
        self.assertEqual(out["issues"][0]["reason"], "PROGRESS_NEEDS_CHANGED_OBSERVATION")

    def test_prior_stop_and_new_stop(self):
        old = ledger("old", [task()], [{"seq": 0, "kind": "stop", "reason": "OWNER_STOP",
                                       "evidence": receipt("stop")}])
        code, out = self.check(old=old)
        self.assertEqual((code, out["status"]), (1, "PRIOR_STOP_REQUIRES_AUTHORIZED_RESOLUTION"))
        code, out = self.check(stop={"reason": "OWNER_STOP", "evidence": receipt("stop")},
                               checkpoint=None)
        self.assertEqual((code, out["status"]), (0, "STOP_RECORDED"))

    def test_hash_and_history_injection(self):
        code, out = self.check(checkpoint_digest="a"*64)
        self.assertEqual((code, out["status"]), (2, "UNVERIFIED"))
        fresh = ledger("new", [task()])
        fresh["prior_attempts"] = [{"id": "fabricated"}]
        code, out = self.check(fresh=fresh)
        self.assertEqual((code, out["status"]), (2, "UNVERIFIED"))

if __name__ == "__main__":
    unittest.main()
