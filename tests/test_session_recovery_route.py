"""Actual diagnostic CLI, synthetic inventory; no dispatch."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOL = Path(__file__).resolve().parents[1] / "tools" / "session_recovery_route.py"


def ev(ref):
    return {"origin": "synthetic", "ref": ref}


def task(tid, resource, deps=None):
    return {"id": tid, "state": "READY", "condition": "h1",
            "methods": ["api"], "evidence": ev(tid),
            "resources": [resource], "depends_on": deps or []}


def ledger(cid, tasks, events=()):
    return {"cycle_id": cid, "inventory_complete": True, "inventory_evidence": ev(cid),
            "history_complete": True, "history_evidence": ev("history"),
            "prior_attempts": [], "tasks": tasks, "events": list(events)}


class Routing(unittest.TestCase):
    def run_case(self, tasks, fresh_tasks=None, **updates):
        a = {"seq": 0, "kind": "attempt", "id": "a", "task": "A",
             "condition": "h1", "method": "api"}
        old = ledger("old", tasks, [a])
        fresh = ledger("new", fresh_tasks if fresh_tasks is not None else tasks)
        digest = hashlib.sha256(json.dumps(old, sort_keys=True, ensure_ascii=False,
                                           separators=(",", ":")).encode()).hexdigest()
        data = dict(checkpoint=old, fresh=fresh, checkpoint_digest=digest)
        data.update(updates)
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "input.json"
            f.write_text(json.dumps(data), encoding="utf-8")
            p = subprocess.run([sys.executable, "-I", str(TOOL), str(f)],
                               capture_output=True, text=True)
            return p.returncode, json.loads(p.stdout)

    def test_disjoint_task_remains_candidate(self):
        code, out = self.run_case([task("A", "repo-A"), task("B", "repo-B")])
        self.assertEqual((code, out["status"]), (0, "INDEPENDENT_CANDIDATES_IDENTIFIED"))
        self.assertEqual([x["task"] for x in out["independent_candidates"]], ["B"])
        self.assertIsNone(out["reconciliation"]["ledger"])
        self.assertEqual(out["authority"], "NONE")

    def test_shared_resource_and_transitive_dependency(self):
        code, out = self.run_case([task("A", "repo-A"), task("B", "repo-A"),
                                   task("C", "repo-C", ["B"]), task("D", "repo-D")])
        self.assertEqual(code, 0)
        self.assertEqual(out["quarantined_tasks"], ["A", "B", "C"])
        self.assertEqual([x["task"] for x in out["independent_candidates"]], ["D"])

    def test_missing_footprint_fails_closed(self):
        b = task("B", "repo-B")
        del b["depends_on"]
        code, out = self.run_case([task("A", "repo-A"), b])
        self.assertEqual((code, out["status"]), (1, "INDEPENDENCE_UNESTABLISHED"))

    def test_changed_footprint_not_independence(self):
        old = [task("A", "repo-A"), task("B", "repo-B")]
        new = [task("A", "repo-A"), task("B", "repo-C")]
        code, out = self.run_case(old, new)
        self.assertEqual((code, out["status"]), (1, "INDEPENDENCE_UNESTABLISHED"))

    def test_no_alternative_and_stop(self):
        code, out = self.run_case([task("A", "repo-A")])
        self.assertEqual((code, out["status"]), (1, "NO_DECLARED_INDEPENDENT_CANDIDATE"))
        code, out = self.run_case([task("A", "repo-A"), task("B", "repo-B")],
                                  stop={"reason": "OWNER_STOP", "evidence": ev("stop")})
        self.assertEqual((code, out["status"], out["independent_candidates"]),
                         (0, "STOP_RECORDED", []))


if __name__ == "__main__":
    unittest.main()
