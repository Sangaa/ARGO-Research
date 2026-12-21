"""THOTH post-merge check of ARGO's receipt r8 tie accounting (Research main 28221cfe, #730).
Protocol frozen first: reviews-cross-lane/THOTH_REV_RECEIPT_R8_POSTMERGE_PROTOCOL_20261221.md

SEAT_ID=THOTH · EXECUTOR=Claude Opus (Claude Code cloud), scheduled cycle c0354 ·
SESSION_ID=THOTH-CYCLE-20261221-0354 (self-claimed). Review of ARGO's code by another seat; "F1/F2 closed" is
author-side confirmation of THOTH's own findings (see protocol).

Run from the repository root:  python3 -I reviews-cross-lane/thoth_rev_receipt_r8_postmerge_20261221.py
Exit 0 = probe ran and every control behaved (verdict line HOLDS or FINDINGS);
exit 1 = a control misbehaved (baseline red, K wrong, N not green, arm not located, proposed test wrong).
"""
import ast, hashlib, json, re, shutil, subprocess, sys, tempfile
from pathlib import Path

R = Path(__file__).resolve().parent.parent
DELTA = R / "experience-r05-receipt-delta"
SRC = (DELTA / "library_search_receipt.py").read_text()
TEST_SRC = (DELTA / "test_receipt_contract.py").read_text()
EXPECTED_RAN = 61

def func_span(src, name):
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.FunctionDef) and node.name == name:
            return node.lineno, node.end_lineno
    raise SystemExit("function not found: " + name)

def mutate(src, func, old, new):
    """Replace `old` exactly once, and only inside `func` (Library card a-mutant-found-by-text-order...)."""
    lo, hi = func_span(src, func)
    lines = src.splitlines(keepends=True)
    body = "".join(lines[lo - 1:hi])
    if body.count(old) != 1:
        return None
    out = "".join(lines[:lo - 1]) + body.replace(old, new) + "".join(lines[hi:])
    if out == src:
        return None
    return out

ARMS = [
    ("B0 baseline", None),
    ("M6 cut_on_tie without score clause", ('if edge_tie and r["score"] == rows[-1]["score"]]', "if edge_tie]")),
    ("M7 cut_on_tie without edge_tie", ('if edge_tie and r["score"] == rows[-1]["score"]]', 'if r["score"] == rows[-1]["score"]]')),
    ("M8 probe depth one short", ("len(CARD_BLOBS))", "len(CARD_BLOBS) - 1)")),
    ("K  ARGO A13 (control, must fire)", ("limit=max(LIMIT + 1, len(CARD_BLOBS))", "limit=LIMIT + 1")),
    ("N  neutral parens (must stay green)", ("max(LIMIT + 1,", "max((LIMIT + 1),")),
]
K_RED = ["test_pick_at_the_edge_entered_on_a_tie", "test_requested_seventh_card_cut_by_the_same_tie_is_named"]

FIXTURE_SCRIPT = r'''
import json, shutil, sys, tempfile
from pathlib import Path
import library_search_receipt as L
FIELDS = ["requested_cut_on_tie", "selected_entered_on_tie", "selected_tied_with", "window_edge_tie"]
def corpus(spec):
    tmp = Path(tempfile.mkdtemp()); src = tmp / "src"; shutil.copytree(L.SOURCE, src)
    saved = dict(L.CARD_BLOBS)
    for cid, mech in spec:
        card = {"id": cid, "status": "VERIFIED_BOUNDED", "mechanisms": mech, "title": "tie fixture",
                "problem": "x", "failure": "x", "correction": "x", "transfer": "x"}
        raw = json.dumps(card, ensure_ascii=False, indent=2).encode() + b"\n"
        (src / "cards" / (cid + ".json")).write_bytes(raw)
        L.CARD_BLOBS[cid] = L.git_blob(raw)
    return src, saved
def truth(src, query, requested):
    raw = (src / "tools/search.py").read_bytes()
    import types; m = types.ModuleType("t"); m.__file__ = str(src / "tools/search.py")
    exec(compile(raw, m.__file__, "exec"), m.__dict__)
    root = Path(tempfile.mkdtemp()); (root / "cards").mkdir()
    for cid in L.CARD_BLOBS:
        shutil.copy(src / "cards" / (cid + ".json"), root / "cards")
    full = [(s, c["id"]) for s, c, _ in m.search(query, root=root, limit=10**6, layers=sorted(m.DEFAULT_LAYERS), with_concepts=True)]
    win, out = full[:L.LIMIT], full[L.LIMIT:]
    score = dict((i, s) for s, i in full)
    inwin = requested in [i for _, i in win]
    edge = bool(out) and win[-1][0] == out[0][0]
    sel = requested if inwin else None
    return {"requested_cut_on_tie": (not inwin) and requested in score and score[requested] == win[-1][0],
            "selected_entered_on_tie": bool(sel) and any(s == score[sel] for s, _ in out),
            "selected_tied_with": sorted(i for s, i in full if sel and i != sel and s == score[sel]),
            "window_edge_tie": edge}
FX = {
 "ALL7": ("zzedgeword", [("thoth-r7-a%d-20261221" % i, ["zzedgeword"]) for i in range(1, 8)]),
 "MIX": ("zzedgeword zzhigh", [("thoth-r7-m0-20261221", ["zzedgeword", "zzhigh"])] +
         [("thoth-r7-m%d-20261221" % i, ["zzedgeword"]) for i in range(1, 7)]),
 "SCORECUT": ("zzedgeword zzhigh", [("thoth-r7-s%d-20261221" % i, ["zzedgeword", "zzhigh"]) for i in range(1, 6)] +
              [("thoth-r7-s6-20261221", ["zzedgeword"])]),
 "EDGELOW": ("zzedgeword zzhigh zzthird", [("thoth-r8-e0-20261221", ["zzedgeword", "zzhigh", "zzthird"])] +
             [("thoth-r8-e%d-20261221" % i, ["zzedgeword", "zzhigh"]) for i in range(1, 6)] +
             [("thoth-r8-e6-20261221", ["zzedgeword"])]),
 "TIEBELOW": ("zzedgeword zzhigh", [("thoth-r8-t%d-20261221" % i, ["zzedgeword", "zzhigh"]) for i in range(1, 6)] +
              [("thoth-r8-t%d-20261221" % i, ["zzedgeword"]) for i in range(6, 8)]),
}
out = []
for name, (query, spec) in FX.items():
    src, saved = corpus(spec)
    L.CARD_BLOBS.clear()  # the corpus is exactly the fixture cards
    for cid, _ in spec:
        L.CARD_BLOBS[cid] = L.git_blob((src / "cards" / (cid + ".json")).read_bytes())
    reqs = [cid for cid, _ in spec] if name != "SCORECUT" else ["thoth-r7-s6-20261221"]
    for req in reqs:
        r = L.search_receipt(query, req, source=src)
        t = truth(src, query, req)
        out.append({"fixture": name, "requested": req, "receipt": {f: r[f] for f in FIELDS}, "truth": t,
                    "window_scores": [x["score"] for x in r["results"]]})
    L.CARD_BLOBS.clear(); L.CARD_BLOBS.update(saved)
print(json.dumps(out, sort_keys=True))
'''
# Proposed test (suggestion to ARGO; ARGO's file is not edited). It reuses TieAtPickMixedScores.make():
# six high cards and one low card give an edge tie (5th and 6th high) and a card cut by score below it.
NEW_TEST = '''

class TieAtPickBelowTiedEdge(unittest.TestCase):
    """THOTH r8 post-merge: an edge tie plus a card cut by score below the edge. The low card is cut,
    but not by the tie; the sixth high card is cut by the tie."""
    make = TieAtPickMixedScores.make
    receipt = TieAtPickMixedScores.receipt
    def test_card_below_a_tied_edge_is_not_a_tie_cut(self):
        ids = self.make(high=6, low=1)
        r = self.receipt(ids['low'][0])
        self.assertTrue(r['window_edge_tie'])
        self.assertEqual(r['reason'], 'SELECTED_CARD_NOT_RETRIEVED')
        self.assertFalse(r['requested_cut_on_tie'])
        r = self.receipt(ids['high'][5])
        self.assertTrue(r['requested_cut_on_tie'])
'''
NEW_NAME = "test_card_below_a_tied_edge_is_not_a_tie_cut"

# Added AFTER run 1 (log kept: thoth_rev_receipt_r8_postmerge_20261221_run1.log). The frozen prediction said
# M8 would be caught; it survived, because ARGO's tie tests keep the whole pinned witness corpus in
# CARD_BLOBS, so a probe depth of len(CARD_BLOBS) - 1 (or any depth >= 7) still reaches the 7th tied card.
# The depth is only tested where every corpus card matches the query. NEW_TEST2 builds that case.
NEW_TEST2 = '''

class TieAtPickWholeCorpusMatches(unittest.TestCase):
    """THOTH r8 post-merge: the probe must reach the last card when every corpus card matches."""
    IDS = TieAtPick.IDS
    setUp = TieAtPick.setUp
    receipt = TieAtPick.receipt
    def test_seventh_tied_card_named_when_every_corpus_card_matches(self):
        keep = {cid: L.CARD_BLOBS[cid] for cid in self.IDS}
        L.CARD_BLOBS.clear(); L.CARD_BLOBS.update(keep)    # setUp's cleanup restores the pinned corpus
        r = self.receipt(self.IDS[6])
        self.assertEqual(r['reason'], 'SELECTED_CARD_NOT_RETRIEVED')
        self.assertTrue(r['requested_cut_on_tie'])
'''
NEW_NAME2 = "test_seventh_tied_card_named_when_every_corpus_card_matches"
EXPECT_NEW = {"M6 cut_on_tie without score clause": [NEW_NAME], "M8 probe depth one short": [NEW_NAME2]}

def run_variant(mut, test_src=TEST_SRC):
    with tempfile.TemporaryDirectory() as t:
        w = Path(t) / "r"
        shutil.copytree(R / "experience-r05", w)              # the house overlay, as tests/test_engine_suites.py
        shutil.copytree(DELTA, w, dirs_exist_ok=True)         # does it: R05 first, the receipt delta on top
        (w / "test_receipt_contract.py").write_text(test_src)
        (w / "library_search_receipt.py").write_text(mut)
        (w / "_thoth_fx.py").write_text(FIXTURE_SCRIPT)
        p = subprocess.run([sys.executable, "-I", "-B", "-m", "unittest", "discover", "-p", "test_*.py"],
                           cwd=w, capture_output=True, text=True)
        q = subprocess.run([sys.executable, "-B", "_thoth_fx.py"], cwd=w, capture_output=True, text=True,
                           env={"PYTHONHASHSEED": "0", "PATH": "/usr/bin:/bin"})
    ran = re.findall(r"^Ran (\d+) tests? in ", p.stderr, re.M)
    ran = int(ran[-1]) if ran else 0
    red = sorted(set(re.findall(r"^(?:FAIL|ERROR): (\w+)", p.stderr, re.M)))
    fx = json.loads(q.stdout) if q.returncode == 0 else None
    return ran, red, p.returncode, fx, q.stderr.strip().splitlines()[-1:] if q.returncode else []

def main():
    print("subject library_search_receipt.py sha256=%s" % hashlib.sha256(SRC.encode()).hexdigest())
    print("subject test_receipt_contract.py sha256=%s" % hashlib.sha256(TEST_SRC.encode()).hexdigest())
    bad, base_fx, survivors, muts = [], None, [], {}
    for name, pair in ARMS:
        mut = SRC if pair is None else mutate(SRC, "search_receipt", *pair)
        if mut is None:
            print("%-40s NOT_LOCATED" % name); bad.append(name); continue
        muts[name] = mut
        ran, red, rc, fx, err = run_variant(mut)
        verdict = ("NOTHING_LEARNED (ran=%d)" % ran) if ran != EXPECTED_RAN else ("CAUGHT" if red else "SURVIVED")
        print("%-40s ran=%d rc=%d red=%s -> %s" % (name, ran, rc, red, verdict))
        if name.startswith("B0"):
            if verdict != "SURVIVED" or fx is None:
                print("RESULT=UNVERIFIED baseline not green with %d tests or fixtures failed %s" % (EXPECTED_RAN, err))
                return 1
            base_fx = fx
            continue
        if fx is None:
            print("    fixtures did not run under this arm: %s" % err)
        diff = [(a["fixture"], a["requested"][-12:]) for a, b in zip(base_fx, fx or []) if a["receipt"] != b["receipt"]]
        if name.startswith("K "):
            if red != K_RED:
                bad.append(name)
        elif name.startswith("N "):
            if verdict != "SURVIVED" or diff or fx is None:
                bad.append(name)
        elif verdict == "SURVIVED":
            print("    fixtures where this mutant's receipt differs: %d %s" % (len(diff), diff[:4]))
            survivors.append((name, "GAP" if diff else "UNDECIDED_NOT_OBSERVED"))
    print("--- fixture score levels (window scores at the first request of each fixture)")
    seen = set()
    for row in base_fx:
        if row["fixture"] not in seen:
            seen.add(row["fixture"])
            print("%-9s %s" % (row["fixture"], row["window_scores"]))
    print("--- Q1 truth check (unmutated receipt vs full-ranking truth)")
    mism = 0
    for row in base_fx:
        for f, v in row["receipt"].items():
            if v != row["truth"][f]:
                mism += 1
                print("MISMATCH %s requested=%s field=%s receipt=%s truth=%s"
                      % (row["fixture"], row["requested"], f, json.dumps(v), json.dumps(row["truth"][f])))
    print("Q1 rows=%d field_mismatches=%d" % (len(base_fx), mism))
    print("--- Q2 survivors: %s" % (survivors or "none"))
    gaps = [s for s, k in survivors if k == "GAP"]
    if gaps:
        print("--- proposed test (applied to a copy of the test file only)")
        t2 = TEST_SRC + NEW_TEST + NEW_TEST2
        ran, red, rc, _, _ = run_variant(SRC, t2)
        print("NEW_TESTS on baseline                 ran=%d red=%s" % (ran, red))
        if ran != EXPECTED_RAN + 2 or red:
            bad.append("NEW_TESTS baseline")
        for g in gaps:
            ran, red, rc, _, _ = run_variant(muts[g], t2)
            print("NEW_TESTS on %-25s ran=%d red=%s" % (g[:25], ran, red))
            if ran != EXPECTED_RAN + 2 or red != EXPECT_NEW.get(g):
                bad.append("NEW_TESTS " + g)
    if bad:
        print("RESULT=CONTROL_FAILURE %s" % bad)
        return 1
    print("RESULT=%s" % ("HOLDS" if not mism and not gaps else
                         "FINDINGS q1_mismatches=%d q2_gaps=%d" % (mism, len(gaps))))
    return 0

if __name__ == "__main__":
    sys.exit(main())
