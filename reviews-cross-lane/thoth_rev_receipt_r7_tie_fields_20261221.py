"""THOTH review of ARGO's receipt r7 tie fields (Research main, #717). Protocol frozen first:
reviews-cross-lane/THOTH_REV_RECEIPT_R7_TIE_FIELDS_PROTOCOL_20261221.md

SEAT_ID=THOTH · EXECUTOR=Claude Opus (Claude Code cloud), scheduled cycle c0254 ·
SESSION_ID=THOTH-CYCLE-20261221-0254 (self-claimed). Review by another seat, not independent validation.

Run from the repository root:  python3 -I reviews-cross-lane/thoth_rev_receipt_r7_tie_fields_20261221.py
Exit 0 = probe ran and every control behaved (the verdict line says HOLDS or FINDINGS);
exit 1 = a control misbehaved (baseline red, K did not fire, N not green, arm not located).
"""
import ast, hashlib, json, re, shutil, subprocess, sys, tempfile
from pathlib import Path

R = Path(__file__).resolve().parent.parent
DELTA = R / "experience-r05-receipt-delta"
SRC = (DELTA / "library_search_receipt.py").read_text()
EXPECTED_RAN = 57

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
    ("M1 entered_on_tie score clause -> True", ('selected["score"] == beyond["score"]', "True")),
    ("M2 cut_on_tie id clause -> True", ('edge_tie and beyond["id"] == requested', "edge_tie and True")),
    ("M3 cut_on_tie without edge_tie", ('"requested_cut_on_tie":edge_tie and beyond["id"] == requested',
                                        '"requested_cut_on_tie":beyond is not None and beyond["id"] == requested')),
    ("M4 edge tie on rows[0]", ('rows[-1]["score"] == beyond["score"]', 'rows[0]["score"] == beyond["score"]')),
    ("M5 next_score from the row itself", ('rows[i+1]["score"] if i + 1', 'rows[i]["score"] if i + 1')),
    ("K  ARGO A12 (control, must fire)", ("for r in rows + ([beyond] if beyond else [])", "for r in rows")),
    ("N  neutral parens (must stay green)", ("limit=LIMIT + 1", "limit=(LIMIT + 1)")),
]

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
        out.append({"fixture": name, "requested": req, "receipt": {f: r[f] for f in FIELDS}, "truth": t})
    L.CARD_BLOBS.clear(); L.CARD_BLOBS.update(saved)
print(json.dumps(out, sort_keys=True))
'''

# Checked fix for F1/F2 (suggestion to ARGO; ARGO's file is not edited): fetch the whole local corpus for
# tie accounting, keep the window and beyond_window exactly as before, and judge the ties on every cut row.
FIX = [
    ("limit=LIMIT + 1,", "limit=max(LIMIT + 1, len(CARD_BLOBS)),"),
    ("        rows = rows[:LIMIT]\n", "        rows, cut_rows = rows[:LIMIT], rows[LIMIT:]\n"),
    ("for r in rows + ([beyond] if beyond else [])", "for r in rows + cut_rows"),
    ('"requested_cut_on_tie":edge_tie and beyond["id"] == requested',
     '"requested_cut_on_tie":edge_tie and any(c["id"] == requested and c["score"] == rows[-1]["score"] for c in cut_rows)'),
]

def apply_fix(src):
    for old, new in FIX:
        if src.count(old) != 1:
            return None
        src = src.replace(old, new)
    return src

TEST_SRC = (DELTA / "test_receipt_contract.py").read_text()
TEST_OLD = "sorted(self.IDS[:4] + [self.IDS[5]])"
TEST_NEW = "sorted(self.IDS[:4] + self.IDS[5:])"

def run_variant(mut, test_src=TEST_SRC):
    with tempfile.TemporaryDirectory() as t:
        w = Path(t) / "r"
        shutil.copytree(R / "experience-r05", w)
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
    print("subject test_receipt_contract.py sha256=%s" % hashlib.sha256((DELTA / "test_receipt_contract.py").read_bytes()).hexdigest())
    bad, base_fx, survivors, results = [], None, [], {}
    for name, pair in ARMS:
        if pair is None:
            mut = SRC
        else:
            mut = mutate(SRC, "search_receipt", *pair)
            if mut is None:
                print("%-40s NOT_LOCATED (anchor not exactly once inside search_receipt, or no change)" % name)
                bad.append(name); continue
        ran, red, rc, fx, err = run_variant(mut)
        results[name] = fx
        if ran != EXPECTED_RAN:
            verdict = "NOTHING_LEARNED (ran=%d)" % ran
        elif red:
            verdict = "CAUGHT"
        else:
            verdict = "SURVIVED"
        print("%-40s ran=%d rc=%d red=%s -> %s" % (name, ran, rc, red, verdict))
        if name.startswith("B0"):
            if verdict != "SURVIVED" or fx is None:
                print("RESULT=UNVERIFIED -- baseline not green with %d tests or fixtures failed %s" % (EXPECTED_RAN, err)); return 1
            base_fx = fx
        elif name.startswith("K "):
            if red != ["test_pick_at_the_edge_entered_on_a_tie"]:
                bad.append(name)
        elif name.startswith("N "):
            if verdict != "SURVIVED":
                bad.append(name)
        elif verdict == "SURVIVED":
            diff = [(a["fixture"], a["requested"][-12:]) for a, b in zip(base_fx, fx or []) if a["receipt"] != b["receipt"]]
            print("    fixtures where this mutant's receipt differs from the unmutated one: %d %s"
                  % (len(diff), diff[:3]))
            survivors.append((name, "GAP" if diff else "UNDECIDED_NOT_OBSERVED"))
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
    print("    note: the fixtures observe the four tie fields only, not next_score, so a survivor with no differing fixture is undecided, not equivalent")
    print("--- checked fix for the Q1 mismatches (applied to a copy only)")
    fixed = apply_fix(SRC)
    if fixed is None:
        print("RESULT=CONTROL_FAILURE fix anchors not found once"); return 1
    ran, red, rc, ffx, err = run_variant(fixed)
    fmism = sum(1 for row in (ffx or []) for f, v in row["receipt"].items() if v != row["truth"][f])
    print("FIX alone            ran=%d red=%s fixture_rows=%d field_mismatches=%d" % (ran, red, len(ffx or []), fmism))
    if ran != EXPECTED_RAN or red != ["test_pick_at_the_edge_entered_on_a_tie"] or ffx is None or fmism:
        bad.append("FIX alone (expected: only the test that pins the truncated tie list goes red)")
    if TEST_SRC.count(TEST_OLD) != 1:
        print("RESULT=CONTROL_FAILURE test anchor not found once"); return 1
    ran, red, rc, ffx, err = run_variant(fixed, TEST_SRC.replace(TEST_OLD, TEST_NEW))
    fmism = sum(1 for row in (ffx or []) for f, v in row["receipt"].items() if v != row["truth"][f])
    print("FIX + test line      ran=%d red=%s fixture_rows=%d field_mismatches=%d" % (ran, red, len(ffx or []), fmism))
    if ran != EXPECTED_RAN or red or ffx is None or fmism:
        bad.append("FIX + test line")
    if bad:
        print("RESULT=CONTROL_FAILURE %s" % bad); return 1
    gaps = [s for s, k in survivors if k == "GAP"]
    print("RESULT=%s" % ("HOLDS" if not mism and not gaps else "FINDINGS q1_mismatches=%d q2_gaps=%d" % (mism, len(gaps))))
    return 0

if __name__ == "__main__":
    sys.exit(main())
