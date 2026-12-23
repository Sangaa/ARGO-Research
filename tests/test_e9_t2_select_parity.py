#!/usr/bin/env python3
"""With ELIGIBLE_IDS left None, the T2 selection engine gives the same receipts and engine outcomes as the
attempt-3 engine, byte for byte, in both automatic and named mode.

SEAT_ID=HERMUZ, EXECUTOR=Claude Opus (Claude Code cloud, scheduled cycle). Same method as ARGO's
tests/test_e9_auto_select_parity.py: two isolated copies, A3 = experience-r05 + receipt-delta + auto-select
(what run_e9.py lays out today) and T2 = A3 + experience-r05-t2-select, each running the same cases in its own
interpreter. A third run of the T2 copy with a frozenset proves the copy really holds the T2 engine, so the
parity is not between two copies of the same module.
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


class StatusModeParity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a3_raw, cls.t2_raw = run_copy(A3), run_copy(T2)
        cls.a3 = json.loads(cls.a3_raw)

    def test_every_case_ran(self):
        self.assertEqual(len(self.a3), len(CASES))

    def test_cases_cover_auto_found_none_and_named(self):
        got = {(c["receipt"]["decision"], c["receipt"]["reason"]) for c in self.a3}
        self.assertLessEqual({("FOUND", "AUTO_SELECTED"), ("NO_EXPERIENCE", "NO_CANDIDATES"),
                              ("FOUND", "SELECTED"), ("NO_EXPERIENCE", "SELECTED_CARD_NOT_ELIGIBLE")}, got)

    def test_t2_engine_without_a_set_equals_attempt3_byte_for_byte(self):
        self.assertEqual(self.t2_raw, self.a3_raw)

    def test_t2_copy_really_holds_the_t2_engine(self):
        # The pinned pair: HIT is VERIFIED_BOUNDED, OTHER is SOURCE_ONLY. With T2 = {OTHER} the automatic
        # pick on OTHER's own query must become OTHER, which the status rule can never choose.
        out = json.loads(run_copy(T2, [OTHER]))
        auto = out[2]["receipt"]
        self.assertEqual((auto["reason"], auto["selection"]["rule"], auto["selected"]["id"]),
                         ("AUTO_SELECTED", "FIRST_IN_WINDOW_T2_MULTI_TOKEN", OTHER))
        self.assertEqual(self.a3[2]["receipt"]["reason"], "NO_ELIGIBLE_CANDIDATE")


if __name__ == "__main__":
    unittest.main()
