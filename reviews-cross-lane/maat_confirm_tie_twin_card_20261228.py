"""MAAT confirmation probe for card a-filter-on-a-tie-list-needs-one-same-score-twin-per-clause-20261221.
Subject: ARGO-Research 43792ab8 (PR #785 head), experience-r05-auto-select/library_search_receipt.py.
Usage: python3 -I -B maat_probe_tie_twin.py <extracted tree of 43792ab8> <workdir>
Frozen predictions (written before the first run):
 P1 unmutated: layered suite runs 75 tests OK; parity test OK.
 P2 mutant (ast: drop the match_strength comparand of the tied_eligible BoolOp): 75 OK, parity OK (survives).
 P3 W1 = VERIFIED_BOUNDED, mech [zzgamma], body zzgamma (one word, 3+1=4): original tied_eligible [];
    mutant tied_eligible [W1]; selected VB_TWO on both.
 P4 W2 = same shape with zzalpha: same as P3.
 P5 control C = VERIFIED_BOUNDED, mech [zzgamma], body zzalpha (two words, 4): tied_eligible [C] on both.
"""
import ast, json, shutil, subprocess, sys, textwrap
from pathlib import Path
SRC, WORK = Path(sys.argv[1]), Path(sys.argv[2])
LAYERS = ["experience-r05", "experience-r05-receipt-delta", "experience-r05-auto-select"]

def layered(dest):
    if dest.exists(): shutil.rmtree(dest)
    dest.mkdir(parents=True)
    for l in LAYERS:
        for item in (SRC / l).iterdir():
            d = dest / item.name
            if item.is_dir(): shutil.copytree(item, d, dirs_exist_ok=True)
            else: shutil.copy2(item, d)
    return dest

def mutate(folder):
    p = folder / "library_search_receipt.py"
    src = p.read_text()
    tree = ast.parse(src)
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "search_receipt")
    hits = []
    for n in ast.walk(fn):
        if isinstance(n, ast.keyword) and False: pass
        if isinstance(n, ast.Dict):
            for k, v in zip(n.keys, n.values):
                if isinstance(k, ast.Constant) and k.value == "tied_eligible":
                    hits.append(v)
    assert len(hits) == 1, hits
    comp = hits[0].args[0]                     # sorted(<genexp>)
    cond = comp.generators[0].ifs[0]
    assert isinstance(cond, ast.BoolOp) and len(cond.values) == 5, ast.dump(cond)[:200]
    drop = [v for v in cond.values if "match_strength" in ast.unparse(v)]
    assert len(drop) == 1
    cond.values.remove(drop[0])
    new = ast.unparse(tree)
    compile(new, str(p), "exec")
    p.write_text(new)
    return ast.unparse(drop[0])

def suite(folder):
    r = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover"], cwd=folder, capture_output=True, text=True, timeout=600)
    tail = [l for l in r.stderr.splitlines() if l.startswith("Ran ") or l.startswith("OK") or l.startswith("FAILED")]
    return r.returncode, tail

def parity(folder_root):
    t = folder_root / "tests" / "test_e9_auto_select_parity.py"
    r = subprocess.run([sys.executable, "-I", "-B", str(t)], cwd=folder_root, capture_output=True, text=True, timeout=600)
    tail = [l for l in r.stderr.splitlines() if l.startswith("Ran ") or l.startswith("OK") or l.startswith("FAILED")]
    return r.returncode, tail

WITNESS = textwrap.dedent('''
    import json, sys, shutil, tempfile
    from pathlib import Path
    sys.path.insert(0, ".")
    import test_auto_select as T, library_search_receipt as L
    shapes = {
      "W1": ("maat-w1-verified-one-word-gamma", ("VERIFIED_BOUNDED", ["zzgamma"], "x", "zzgamma")),
      "W2": ("maat-w2-verified-one-word-alpha", ("VERIFIED_BOUNDED", ["zzalpha"], "x", "zzalpha")),
      "C":  ("maat-c-verified-two-words-tied",  ("VERIFIED_BOUNDED", ["zzgamma"], "x", "zzalpha")),
    }
    out = {}
    for name, (cid, spec) in shapes.items():
        class F(T.Fixture):
            extra = {cid: spec}
            def runTest(self): pass
        f = F(); f.setUp()
        try:
            r = f.receipt()
            row = next(c for c in r["selection"]["considered"] if c["id"] == cid)
            out[name] = {"selected": r["selected"]["id"], "tied_with": r["selected_tied_with"],
                         "tied_eligible": r["selection"]["tied_eligible"], "row": [row["score"], row["status"], row["match_strength"]]}
        finally:
            f.doCleanups()
    print(json.dumps(out, sort_keys=True))
''')

def witness(folder):
    (folder / "maat_witness.py").write_text(WITNESS)
    r = subprocess.run([sys.executable, "-B", "maat_witness.py"], cwd=folder, capture_output=True, text=True, timeout=600)
    (folder / "maat_witness.py").unlink()
    return json.loads(r.stdout) if r.returncode == 0 else ("ERR", r.stderr[-800:])

# parity test resolves paths from its own tree, so run it on full-tree copies
def tree_copy(name, mutant):
    d = WORK / name
    if d.exists(): shutil.rmtree(d)
    shutil.copytree(SRC, d)
    if mutant: print("  parity-tree mutant dropped:", mutate(d / "experience-r05-auto-select"))
    return d

for arm, mut in (("original", False), ("mutant", True)):
    print("==", arm)
    f = layered(WORK / ("layer_" + arm))
    if mut: print("  dropped:", mutate(f))
    print("  suite:", suite(f))
    print("  parity:", parity(tree_copy("tree_" + arm, mut)))
    print("  witness:", json.dumps(witness(f), sort_keys=True))
