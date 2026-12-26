#!/usr/bin/env python3
"""With TRAIL left None, the ask-look-ask-again engine gives the same receipts, events and outcomes as the T2 engine,
byte for byte, for automatic and named cards, with ELIGIBLE_IDS None and with a set.

SEAT_ID=ARGO, EXECUTOR=Claude Opus 5.6 (Claude Code cloud). Same method as HERMUZ's tests/test_e9_t2_select_parity.py:
two isolated copies, each running the same cases in its own interpreter. A last case shows that the second copy really
holds the new engine, so the parity is not between two copies of one module.
"""
from pathlib import Path
import json
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent
A3 = ["experience-r05", "experience-r05-receipt-delta", "experience-r05-auto-select"]
T2 = A3 + ["experience-r05-t2-select"]
AL = T2 + ["experience-r05-ask-look"]
HIT = "a-guard-that-coerces-its-input-can-invert-what-it-guards-20261201"
OTHER = "handoff-readback-is-not-behavioral-transfer-20261128"
# (query, named card or None). None = automatic selection, the mode E9 runs in.
CASES = [
    ["truthiness coercion guard", None],
    ["guard", None],
    ["handoff readback behavioral transfer", None],
    ["qzjxv_hermuz_t2_absent", None],
    ["truthiness coercion guard", HIT],
    ["handoff readback behavioral transfer", OTHER],
]
PROBE = r'''
import json, sys, tempfile
from pathlib import Path
import library_search_receipt as L
from runtime import Runtime
cases, ids = json.loads(sys.argv[1]), json.loads(sys.argv[2])
if ids is not None:
    L.ELIGIBLE_IDS = frozenset(ids)
out = []
for query, card in cases:
    receipt = L.search_receipt(query, card)
    payload = {"n": 3, "experience_query": query}
    if card is not None:
        payload["experience_card"] = card
    with tempfile.TemporaryDirectory() as tmp:
        r = Runtime(str(Path(tmp) / "r.sqlite"))
        r.enqueue("t", "argo", "build", payload)
        outcome = r.run("argo", 1)
        events = [(k, json.loads(d)) for k, d in r.db.execute("SELECT kind,data FROM events WHERE task='t' ORDER BY id")]
        child = r.db.execute("SELECT payload FROM tasks WHERE id='t/verify'").fetchone()
        r.close()
    for _, data in events:
        for k in ("identity", "token", "claim_token_sha256", "experience_receipt_sha256",
                  "parent_experience_receipt_sha256"):
            data.pop(k, None)   # random claim token and hashes over it
    out.append({"receipt": receipt, "outcome": outcome, "events": events, "child": child})
print(json.dumps(out, sort_keys=True, ensure_ascii=False))
'''


def run_copy(dirs, ids=None):
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "engine"
        work.mkdir()
        for d in dirs:
            shutil.copytree(ROOT / d, work, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
        p = subprocess.run([sys.executable, "-B", "-c", PROBE, json.dumps(CASES), json.dumps(ids)], cwd=work,
                           capture_output=True, text=True, timeout=300)
    if p.returncode != 0:
        raise AssertionError("probe failed in %s: %s" % (dirs[-1], p.stderr[-1500:]))
    return p.stdout


HAS_TRAIL = "import library_search_receipt as L; print(hasattr(L, 'TRAIL') and L.TRAIL is None)"


class ParityWithoutATrail(unittest.TestCase):
    def test_same_bytes_under_the_status_rule_and_under_a_set(self):
        for ids in (None, [OTHER], []):
            with self.subTest(ids=ids):
                old, new = run_copy(T2, ids), run_copy(AL, ids)
                self.assertEqual(len(json.loads(old)), len(CASES))
                self.assertEqual(new, old)

    def test_the_cases_choose_something_and_nothing(self):
        got = {(c["receipt"]["decision"], c["receipt"]["reason"]) for ids in (None, [OTHER]) for c in json.loads(run_copy(AL, ids))}
        self.assertLessEqual({("FOUND", "AUTO_SELECTED"), ("NO_EXPERIENCE", "NO_CANDIDATES"), ("NO_EXPERIENCE", "NO_ELIGIBLE_CANDIDATE"),
                              ("FOUND", "SELECTED"), ("NO_EXPERIENCE", "SELECTED_CARD_NOT_ELIGIBLE")}, got)

    def test_the_new_copy_really_holds_the_new_engine(self):
        for dirs, want in ((T2, "False"), (AL, "True")):
            with tempfile.TemporaryDirectory() as tmp:
                for d in dirs:
                    shutil.copytree(ROOT / d, Path(tmp) / "e", dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
                p = subprocess.run([sys.executable, "-B", "-c", HAS_TRAIL], cwd=Path(tmp) / "e", capture_output=True, text=True, timeout=60)
            self.assertEqual(p.stdout.strip(), want, p.stderr)


if __name__ == "__main__":
    unittest.main()
