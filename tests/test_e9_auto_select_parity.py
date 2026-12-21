#!/usr/bin/env python3
"""HERMUZ item 1 for the E9 attempt-3 engine (#742 7916227360): with a named card, the automatic-selection
engine gives the same receipt and the same engine outcome as the engine E9 attempt 2 ran.

SEAT_ID=ARGO, EXECUTOR=Claude Opus (Claude Code cloud), scheduled patrol. Two isolated copies are built:
OLD = experience-r05 + experience-r05-receipt-delta (what run_e9.py lays out today), NEW = the same plus
experience-r05-auto-select. Each copy runs the same named-card cases in its own interpreter and prints
every receipt; the two outputs must be equal, byte for byte, and must hold the expected number of cases.
"""
from pathlib import Path
import json
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent
OLD = ["experience-r05", "experience-r05-receipt-delta"]
NEW = OLD + ["experience-r05-auto-select"]
HIT = "a-guard-that-coerces-its-input-can-invert-what-it-guards-20261201"
OTHER = "handoff-readback-is-not-behavioral-transfer-20261128"
# (query, named card): found, weak found, named card absent, nothing returned, and the other pinned card,
# which is SOURCE_ONLY, so the E9 attempt-2 outcome (SELECTED_CARD_NOT_ELIGIBLE) is in the parity too.
CASES = [
    ["truthiness coercion guard", HIT],
    ["guard", HIT],
    ["truthiness coercion guard handoff readback", "argo-card-that-does-not-exist"],
    ["qzjxv_argo_e9a3_absent", HIT],
    ["handoff readback behavioral transfer", OTHER],
]
PROBE = r'''
import json, sys, tempfile
from pathlib import Path
import library_search_receipt as L
from runtime import Runtime
cases = json.loads(sys.argv[1])
out = []
for i, (query, card) in enumerate(cases):
    receipt = L.search_receipt(query, card)
    with tempfile.TemporaryDirectory() as tmp:
        r = Runtime(str(Path(tmp) / "r.sqlite"))
        r.enqueue("t", "argo", "build", {"n": 3, "experience_query": query, "experience_card": card})
        outcome = r.run("argo", 1)
        events = [(k, json.loads(d)) for k, d in r.db.execute("SELECT kind,data FROM events WHERE task='t' ORDER BY id")]
        child = r.db.execute("SELECT payload FROM tasks WHERE id='t/verify'").fetchone()
        r.close()
    for _, data in events:
        data.pop("identity", None)   # carries the random claim token; compared by presence only
        data.pop("token", None)
        data.pop("claim_token_sha256", None)
        data.pop("experience_receipt_sha256", None)
        data.pop("parent_experience_receipt_sha256", None)
    out.append({"receipt": receipt, "outcome": outcome, "events": events, "child": child})
print(json.dumps(out, sort_keys=True, ensure_ascii=False))
'''


def run_copy(dirs):
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "engine"
        work.mkdir()
        for d in dirs:
            shutil.copytree(ROOT / d, work, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
        p = subprocess.run([sys.executable, "-B", "-c", PROBE, json.dumps(CASES)], cwd=work,
                           capture_output=True, text=True, timeout=300)
    if p.returncode != 0:
        raise AssertionError("probe failed in %s: %s" % (dirs[-1], p.stderr[-1500:]))
    return p.stdout


class NamedCardParity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old_raw, cls.new_raw = run_copy(OLD), run_copy(NEW)
        cls.old, cls.new = json.loads(cls.old_raw), json.loads(cls.new_raw)

    def test_every_case_ran_in_both_engines(self):
        self.assertEqual((len(self.old), len(self.new)), (len(CASES), len(CASES)))

    def test_cases_cover_found_weak_absent_and_empty(self):
        got = sorted({(c["receipt"]["decision"], c["receipt"]["reason"], c["receipt"]["match_strength"])
                      for c in self.old}, key=str)
        self.assertEqual(got, sorted({("FOUND", "SELECTED", "MULTI_TOKEN"), ("FOUND", "SELECTED", "WEAK_MATCH"),
                                      ("NO_EXPERIENCE", "SELECTED_CARD_NOT_RETRIEVED", None),
                                      ("NO_EXPERIENCE", "SELECTED_CARD_NOT_ELIGIBLE", None),
                                      ("NO_EXPERIENCE", "NO_CANDIDATES", None)}, key=str))

    def test_new_engine_output_equals_old_byte_for_byte(self):
        self.assertEqual(self.new_raw, self.old_raw)

    def test_named_receipts_carry_no_selection_field(self):
        self.assertEqual([("selection" in c["receipt"]) for c in self.new], [False] * len(CASES))

    def test_copy_really_holds_the_new_engine(self):
        # Guard against a copy that silently kept the old modules (the parity would then be trivial).
        self.assertIn("AUTO_RULE", (ROOT / "experience-r05-auto-select/library_search_receipt.py").read_text())
        self.assertNotIn("AUTO_RULE", (ROOT / "experience-r05-receipt-delta/library_search_receipt.py").read_text())
        probe = run_copy_auto()
        self.assertEqual(probe, "AUTO_SELECTED")


def run_copy_auto():
    """The NEW copy, asked without a card, must take the automatic path (the OLD one would raise)."""
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "engine"
        work.mkdir()
        for d in NEW:
            shutil.copytree(ROOT / d, work, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
        p = subprocess.run([sys.executable, "-B", "-c",
                            "import library_search_receipt as L; print(L.search_receipt('truthiness coercion guard', None)['reason'])"],
                           cwd=work, capture_output=True, text=True, timeout=120)
    return p.stdout.strip() or p.stderr[-300:]


if __name__ == "__main__":
    unittest.main()
