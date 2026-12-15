"""Exercise actual recovery + decision interface; no live dispatch."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOL = Path(__file__).resolve().parents[1] / "tools" / "session_decision.py"


def ev(ref):
    return {"origin": "fixture", "ref": ref}


def ledger(cid, events=(), overlap=False):
    return {"cycle_id": cid, "inventory_complete": True,
            "inventory_evidence": ev(cid), "history_complete": True,
            "history_evidence": ev("history"), "prior_attempts": [],
            "events": list(events), "tasks": [
                {"id": "A", "state": "READY", "condition": "h1",
                 "methods": ["git", "api"], "evidence": ev("A"),
                 "resources": ["repo-A"], "depends_on": []},
                {"id": "B", "state": "READY", "condition": "h2",
                 "methods": ["api"], "evidence": ev("B"),
                 "resources": ["repo-A" if overlap else "repo-B"], "depends_on": []}]}


def request(resolved=False, overlap=False):
    events = [{"seq": 0, "kind": "attempt", "id": "a", "task": "A",
               "condition": "h1", "method": "git"}]
    if resolved:
        events.append({"seq": 1, "kind": "outcome", "attempt": "a",
                       "result": "BLOCKED", "evidence": ev("failure"),
                       "owner": "integrator", "resume_when": "condition changed"})
    old = ledger("old", events, overlap)
    return {"checkpoint": old, "fresh": ledger("new", overlap=overlap),
            "checkpoint_digest": hashlib.sha256(json.dumps(
                old, ensure_ascii=False, sort_keys=True, separators=(",", ":")
            ).encode()).hexdigest()}


class DecisionRecovery(unittest.TestCase):
    def check(self, data):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "input.json"
            f.write_text(json.dumps(data), encoding="utf-8")
            p = subprocess.run([sys.executable, "-I", str(TOOL), str(f)],
                               text=True, capture_output=True)
        return p.returncode, json.loads(p.stdout)

    def test_prepared_resume_uses_decision(self):
        code, out = self.check({"resume_request": request(resolved=True)})
        self.assertEqual((code, out["status"]), (0, "CONTINUE_ELIGIBLE_WORK"))
        self.assertEqual(out["next"]["method"], "api")
        self.assertEqual(out["recovery"]["status"], "RESUME_LEDGER_PREPARED")

    def test_ambiguous_write_exposes_candidate_not_authorization(self):
        code, out = self.check({"resume_request": request()})
        self.assertEqual((code, out["status"]), (1, "INDEPENDENT_CANDIDATES_IDENTIFIED"))
        self.assertIsNone(out["next"])
        self.assertIsNone(out["recovery"]["reconciliation"]["ledger"])
        self.assertEqual(out["authority"], "NONE")
        self.assertEqual([x["task"] for x in out["recovery"]["independent_candidates"]], ["B"])

    def test_overlap_no_candidate(self):
        code, out = self.check({"resume_request": request(overlap=True)})
        self.assertEqual((code, out["status"]), (1, "NO_DECLARED_INDEPENDENT_CANDIDATE"))

    def test_stop_precedes_resume(self):
        code, out = self.check({"resume_request": None, "stop":
                                {"reason": "OWNER_STOP", "evidence": ev("stop")}})
        self.assertEqual((code, out["status"]), (0, "STOP_RECORDED"))
        self.assertIsNone(out["next"])

    def test_two_input_modes_rejected(self):
        code, out = self.check({"resume_request": request(), "ledger": ledger("x")})
        self.assertEqual((code, out["status"]), (2, "UNVERIFIED"))


if __name__ == "__main__":
    unittest.main()
