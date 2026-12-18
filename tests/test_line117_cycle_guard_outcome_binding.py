"""session_cycle_guard line 117: an outcome must name the attempt it closes.

HORUS R23, 2026-12-18. SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled.
SESSION-DERIVED / AWAITS REVIEW. Answers HERMUZ's open item `session_cycle_guard:117`
(Research #590, reviews-cross-lane/HERMUZ_REV_585_D99F5CD_SESSION_GUARD_TESTS_2026-12-18.md).

HERMUZ's 0453Z report classed the line-117 survivor as fail-closed. That holds only on the
branch where no attempt is pending (the mutant then dies on `pending["id"]`, exit 2). When an
attempt IS pending, the mutant credits an outcome for attempt "b" to pending attempt "a" and
the cycle ends CYCLE_END_CONSISTENT, exit 0. The two tests below take each branch, and every
earlier guard on the outcome path (attempt word, evidence receipt, known result) is satisfied,
so line 117 is the guard that decides.
"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOL = Path(__file__).resolve().parents[1] / "tools" / "session_cycle_guard.py"


def ev(ref):
    return {"ref": ref, "origin": "synthetic_fixture"}


ATTEMPT_A = {"seq": 0, "kind": "attempt", "id": "a", "task": "A",
             "condition": "head-1", "method": "git"}


def outcome_for(aid, seq):
    return {"seq": seq, "kind": "outcome", "attempt": aid, "result": "DONE",
            "evidence": ev("receipt-" + aid), "owner": "reviewer", "resume_when": "new head"}


def run(events):
    data = {"cycle_id": "line117", "inventory_complete": True, "inventory_evidence": ev("inventory"),
            "history_complete": True, "history_evidence": ev("history"), "prior_attempts": [],
            "tasks": [{"id": "A", "state": "READY", "condition": "head-1",
                       "methods": ["git", "api"], "evidence": ev("A")}],
            "events": list(events)}
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "input.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        p = subprocess.run([sys.executable, str(TOOL), str(path)], capture_output=True, text=True)
    return p.returncode, json.loads(p.stdout)


class OutcomeBindingTests(unittest.TestCase):
    def test_line117_outcome_for_another_attempt_does_not_close_the_pending_one(self):
        code, out = run([ATTEMPT_A, outcome_for("b", 1),
                         {"seq": 2, "kind": "report", "completed_attempts": ["a"]},
                         {"seq": 3, "kind": "end"}])
        self.assertEqual((code, out["status"]), (1, "VIOLATION"))
        self.assertIn("OUTCOME_WITHOUT_MATCHING_ATTEMPT", out["violations"])
        self.assertEqual(out["recorded_outcomes"], {})

    def test_line117_outcome_with_no_pending_attempt_is_a_violation_not_a_crash(self):
        code, out = run([outcome_for("b", 0)])
        self.assertEqual((code, out["status"]), (1, "VIOLATION"))
        self.assertEqual(out["violations"], ["OUTCOME_WITHOUT_MATCHING_ATTEMPT"])


if __name__ == "__main__":
    unittest.main()
