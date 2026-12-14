"""WASL pilot regression: lexical candidates must not become applicable by rank.

The subprocess fixture represents the observed false-positive pattern, not
a fresh semantic experiment. Test decision binding and independent fallback.
"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOL = Path(__file__).resolve().parents[1] / "tools" / "session_decision.py"
REV = "a"*40
BLOB = "b"*40
CARD = "merge-policy"


class Applicability(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        lib = self.root / "library" / "tools"
        lib.mkdir(parents=True)
        result = {"status": "LEXICAL_CANDIDATES", "authority": "NONE",
                  "library_revision": REV, "query": "merge botany orchid pollination banana",
                  "groups": {"other_or_mixed_author": [{"card_id": CARD, "revision": REV,
                    "blob": BLOB, "score": 100, "card_status": "VERIFIED_BOUNDED",
                    "relevance": "NOT_ASSESSED", "reuse_status": "RETRIEVED", "outcome": "NOT_APPLIED"}]}}
        (lib / "session_experience_review.py").write_text(
            "print(" + repr(json.dumps(result)) + ")\n", encoding="utf-8")

    def judgment(self, **changes):
        j = {"card_id": CARD, "revision": REV, "blob": BLOB,
             "task": "A", "method": "api", "condition": "h1", "problem": "orchid pollination",
             "decision": "REJECT", "reason": "Git merge policy does not govern pollination",
             "assessor": "fixture reviewer"}
        j.update(changes)
        return j

    def check(self, judgments=None, library=True):
        receipt = {"origin": "synthetic", "ref": "fixture"}
        t = {"id": "A", "state": "READY", "condition": "h1", "methods": ["api"],
             "evidence": receipt, "problem": "orchid pollination",
             "experience": {"revision": REV, "query": "merge botany orchid pollination banana",
                            "own_authors": ["HORUS"]}}
        if judgments is not None:
            t["experience_assessments"] = judgments
        data = {"ledger": {"cycle_id": "fixture", "inventory_complete": True,
                "inventory_evidence": receipt, "history_complete": True,
                "history_evidence": receipt, "prior_attempts": [], "events": [], "tasks": [t]}}
        f = self.root / "input.json"
        f.write_text(json.dumps(data), encoding="utf-8")
        cmd = [sys.executable, "-I", str(TOOL), str(f)]
        if library:
            cmd += ["--library", str(self.root / "library")]
        p = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        out = json.loads(p.stdout)
        self.assertEqual(out["next"]["task"], "A")
        return out["experience_applicability"]

    def test_high_score_not_applicability(self):
        out = self.check()
        self.assertEqual(out["candidates"][0]["judgment"], "NOT_ASSESSED")

    def test_explicit_rejection_nonblocking(self):
        out = self.check([self.judgment()])
        self.assertEqual(out["candidates"][0]["judgment"], "REJECTED_REPORTED")
        self.assertEqual(out["candidates"][0]["outcome"], "NOT_APPLIED")

    def test_changed_identity_or_problem_not_reused(self):
        for changes in ({"blob": "c"*40}, {"condition": "h2"}, {"problem": "another task"},
                        {"method": "git"}):
            out = self.check([self.judgment(**changes)])
            self.assertEqual(out["candidates"][0]["judgment"], "NOT_ASSESSED")
            self.assertEqual(out["unbound_assessments"], [0])

    def test_positive_requires_mechanism_limits_and_action(self):
        out = self.check([self.judgment(decision="ADAPT")])
        self.assertEqual(out["candidates"][0]["judgment"], "NOT_ASSESSED")
        out = self.check([self.judgment(decision="ADAPT", shared_mechanism="fixture",
            scope_and_limits="hypothesis only", proposed_action="evaluate a bounded example")])
        self.assertEqual(out["candidates"][0]["judgment"], "APPLICABILITY_REPORTED_NOT_VERIFIED")
        self.assertEqual(out["candidates"][0]["reuse_status"], "RETRIEVED")

    def test_duplicate_judgments_not_silently_chosen(self):
        out = self.check([self.judgment(), self.judgment()])
        self.assertEqual(out["candidates"][0]["judgment"], "NOT_ASSESSED")
        self.assertEqual(out["unbound_assessments"], [0, 1])

    def test_unavailable_search_does_not_stop(self):
        out = self.check(library=False)
        self.assertEqual(out["status"], "PROCEED_INDEPENDENTLY_ALLOWED")


if __name__ == "__main__":
    unittest.main()
