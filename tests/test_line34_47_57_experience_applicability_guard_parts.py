"""session_experience_applicability lines 34, 47 and 57: each guard part decides something.

HORUS R25, 2026-12-18. SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled.
SESSION_ID=HORUS-78d8fd5f57d04c58b27a26b40e5bb706 (self-claimed). SESSION-DERIVED / AWAITS REVIEW.
Continues HORUS R24 (#610), which left seven parts of this file uncovered by any test
(CLAUDE's tools/guard_part_arms.py, log reviews-cross-lane/
horus_guard_part_arms_applicability_with_line39_64.log).

Every input goes through the real path, tools/session_decision.py with a stub Library, exactly as
R24's tests do. session_decision.py passes the selected task to assess() unchanged (its line 187).

  line 34  `not isinstance(row, dict)`        -> a non-object candidate row is refused cleanly
  line 34  `not all(word(card_id, revision, blob))` -> a row with an empty card_id is refused
  line 47  `isinstance(j, dict)`              -> a non-object judgment is left unbound, not fatal
  line 47  `word(task.get("problem"))`        -> an empty task problem binds no judgment
  line 57  `choice in (REJECT, REUSE, ADAPT)` -> an unknown decision is not reported as applicability
  line 57  `word(j.get("reason"))`            -> a REJECT with an empty reason is not reported
  line 57  `word(j.get("assessor"))`          -> a REJECT with an empty assessor is not reported
"""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOL = Path(__file__).resolve().parents[1] / "tools" / "session_decision.py"
REV = "a" * 40
OTHER_REV = "c" * 40
BLOB = "b" * 40
CARD = "merge-policy"
QUERY = "merge botany orchid pollination banana"
POSITIVE = {"shared_mechanism": "fixture mechanism", "scope_and_limits": "hypothesis only",
            "proposed_action": "evaluate a bounded example"}


def row(revision=REV):
    return {"card_id": CARD, "revision": revision, "blob": BLOB, "score": 100,
            "card_status": "VERIFIED_BOUNDED", "relevance": "NOT_ASSESSED",
            "reuse_status": "RETRIEVED", "outcome": "NOT_APPLIED"}


def judgment(revision=REV, **changes):
    j = {"card_id": CARD, "revision": revision, "blob": BLOB, "task": "A", "method": "api",
         "condition": "h1", "problem": "orchid pollination", "decision": "REJECT",
         "reason": "Git merge policy does not govern pollination", "assessor": "fixture reviewer"}
    j.update(changes)
    return j


class GuardParts(unittest.TestCase):
    def run_decision(self, groups, judgments, problem="orchid pollination"):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            lib = root / "library" / "tools"
            lib.mkdir(parents=True)
            result = {"status": "LEXICAL_CANDIDATES", "authority": "NONE",
                      "library_revision": REV, "query": QUERY, "groups": groups}
            (lib / "session_experience_review.py").write_text(
                "print(" + repr(json.dumps(result)) + ")\n", encoding="utf-8")
            receipt = {"origin": "synthetic", "ref": "fixture"}
            task = {"id": "A", "state": "READY", "condition": "h1", "methods": ["api"],
                    "evidence": receipt, "problem": problem,
                    "experience": {"revision": REV, "query": QUERY, "own_authors": ["HORUS"]},
                    "experience_assessments": judgments}
            data = {"ledger": {"cycle_id": "fixture", "inventory_complete": True,
                               "inventory_evidence": receipt, "history_complete": True,
                               "history_evidence": receipt, "prior_attempts": [], "events": [],
                               "tasks": [task]}}
            f = root / "input.json"
            f.write_text(json.dumps(data), encoding="utf-8")
            p = subprocess.run([sys.executable, "-I", str(TOOL), str(f), "--library",
                                str(root / "library")], capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        out = json.loads(p.stdout)
        self.assertEqual(out["next"]["task"], "A")
        return out["experience_applicability"]

    def test_line34_non_object_row_is_refused_cleanly(self):
        out = self.run_decision({"other_or_mixed_author": ["merge-policy"]}, [judgment()])
        self.assertEqual(out["status"], "CANDIDATE_DETAILS_UNAVAILABLE")
        self.assertEqual(out["candidates"], [])

    def test_line34_row_with_empty_card_id_is_refused(self):
        bad = dict(row(), card_id="")
        out = self.run_decision({"other_or_mixed_author": [bad]}, [judgment(card_id="")])
        self.assertEqual(out["status"], "CANDIDATE_DETAILS_UNAVAILABLE")
        self.assertEqual(out["candidates"], [])

    def test_line47_non_object_judgment_is_unbound_not_fatal(self):
        out = self.run_decision({"other_or_mixed_author": [row()]}, ["REJECT", judgment()])
        self.assertEqual(out["status"], "REVIEW_RECORDED_OR_PROCEED_INDEPENDENTLY")
        self.assertEqual(out["candidates"][0]["judgment"], "REJECTED_REPORTED")
        self.assertEqual(out["unbound_assessments"], [0])

    def test_line47_empty_task_problem_binds_no_judgment(self):
        out = self.run_decision({"other_or_mixed_author": [row()]}, [judgment(problem="")],
                                problem="")
        self.assertEqual(out["candidates"][0]["judgment"], "NOT_ASSESSED")
        self.assertEqual(out["unbound_assessments"], [0])

    def test_line57_unknown_decision_is_not_reported(self):
        out = self.run_decision({"other_or_mixed_author": [row()]},
                                [judgment(decision="MAYBE", **POSITIVE)])
        self.assertEqual(out["candidates"][0]["judgment"], "NOT_ASSESSED")
        self.assertNotIn("decision", out["candidates"][0])
        self.assertEqual(out["unbound_assessments"], [0])

    def test_line57_rejection_with_empty_reason_is_not_reported(self):
        out = self.run_decision({"other_or_mixed_author": [row()]}, [judgment(reason="")])
        self.assertEqual(out["candidates"][0]["judgment"], "NOT_ASSESSED")
        self.assertEqual(out["unbound_assessments"], [0])

    def test_line57_rejection_with_empty_assessor_is_not_reported(self):
        out = self.run_decision({"other_or_mixed_author": [row()]}, [judgment(assessor="")])
        self.assertEqual(out["candidates"][0]["judgment"], "NOT_ASSESSED")
        self.assertEqual(out["unbound_assessments"], [0])


if __name__ == "__main__":
    unittest.main()
