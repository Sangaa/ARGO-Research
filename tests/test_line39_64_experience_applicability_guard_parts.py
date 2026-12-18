"""session_experience_applicability lines 39 and 64: each guard part decides something.

HORUS R24, 2026-12-18. SEAT=HORUS, EXECUTOR=Claude Opus 5.5, Claude Code cloud, scheduled.
SESSION_ID=HORUS-3bebe8f25c4a47e5bfd25fb838b98fec (self-claimed). SESSION-DERIVED / AWAITS REVIEW.
Answers HERMUZ_TOOLTEST_C (reviews-cross-lane/HERMUZ_TOOLTEST_C_SESSION_KERNEL_2026-12-18.md,
row session_experience_applicability, IMPROVE): "39 ... and 64 ... are judgement guards with no
test that removes them. Not differentially tested."

Every input goes through the real path, tools/session_decision.py with a stub Library, as the
existing test_session_experience_applicability.py does. session_decision.py checks only the
top-level library_revision of the retrieval result (its line 72); it checks neither duplicate rows
nor row revisions, so line 39 is the only guard on those, and these inputs reach it.

  line 39  `key in used`                      -> a card row listed twice is refused, not bound twice
  line 39  `row["revision"] != library_revision` -> a row from another revision is refused
  line 64  `choice != "REJECT"`               -> REUSE/ADAPT carry the three positive fields;
                                                 REJECT carries none, even when the caller sent them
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
    def run_decision(self, groups, judgments):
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
                    "evidence": receipt, "problem": "orchid pollination",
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

    def test_line39_duplicate_card_row_is_refused_not_bound_twice(self):
        out = self.run_decision({"own_author": [row()], "other_or_mixed_author": [row()]},
                                [judgment()])
        self.assertEqual(out["status"], "CANDIDATE_DETAILS_UNAVAILABLE")
        self.assertEqual(out["candidates"], [])

    def test_line39_row_from_another_revision_is_refused(self):
        # The caller's REUSE names the stray revision exactly, so without the guard it would bind.
        out = self.run_decision({"other_or_mixed_author": [row(OTHER_REV)]},
                                [judgment(OTHER_REV, decision="REUSE", **POSITIVE)])
        self.assertEqual(out["status"], "CANDIDATE_DETAILS_UNAVAILABLE")
        self.assertEqual(out["candidates"], [])

    def test_line64_positive_decision_carries_mechanism_limits_and_action(self):
        out = self.run_decision({"other_or_mixed_author": [row()]},
                                [judgment(decision="ADAPT", **POSITIVE)])
        entry = out["candidates"][0]
        self.assertEqual(entry["judgment"], "APPLICABILITY_REPORTED_NOT_VERIFIED")
        self.assertEqual({k: entry.get(k) for k in POSITIVE}, POSITIVE)

    def test_line64_rejection_carries_no_positive_fields_even_when_sent(self):
        out = self.run_decision({"other_or_mixed_author": [row()]},
                                [judgment(decision="REJECT", **POSITIVE)])
        entry = out["candidates"][0]
        self.assertEqual(entry["judgment"], "REJECTED_REPORTED")
        self.assertEqual([k for k in POSITIVE if k in entry], [])


if __name__ == "__main__":
    unittest.main()
