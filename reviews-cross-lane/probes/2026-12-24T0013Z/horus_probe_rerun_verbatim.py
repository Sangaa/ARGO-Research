"""HORUS probe, batch 2 rank 19. Usage: python3 -I probe.py <library_root>. Exit 0/1/2."""
import importlib.util, sys, subprocess
from pathlib import Path
LIB = Path(sys.argv[1]).resolve(); HERE = Path(__file__).resolve().parent
FIX = LIB / "tests" / "fixture_corpus_R01"
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
try:
    old = load("old_search", HERE / "old_search.py")
    sys.path.insert(0, str(LIB / "tools")); new = load("new_search", LIB / "tools" / "search.py")
    nfix = len(list((FIX / "cards").glob("*.json")))
except Exception as e:
    print("SETUP_ERROR", e); sys.exit(2)
if nfix != 3: print("SETUP_ERROR fixture count", nfix); sys.exit(2)
def run(m, q): return [(s, c["id"]) for s, c, *_ in m.search(q, root=FIX, limit=10)]
ok = True
def check(tag, cond, detail):
    global ok; ok &= bool(cond); print(f"{tag} {'PASS' if cond else 'FAIL'} {detail}")
for tag, q, want in [("X1","the a of is not an",3),("X2","and the of to a in that it is not",3),("X3","the xqzzy wobble flurb",3),
                     ("X4","xqzzy wobble flurb",0),("X5","music composition",0),("X6","the music composition",3)]:
    r = run(old, q); check(tag, len(r) == want, f"OLD {q!r} -> n={len(r)} scores={[s for s,_ in r]}")
a = run(old, "the a instead of is not an itself thing"); b = run(old, "measured a proxy instead of the thing itself")
check("X7", a and b and a[0][0] > b[0][0], f"OLD funcwords={[s for s,_ in a]} meaningful={[s for s,_ in b]}")
for q in ["the a of is not an","and the of to a in that it is not","the xqzzy wobble flurb","the music composition"]:
    r = run(new, q); check("X8", len(r) == 0, f"NEW {q!r} -> n={len(r)}")
p = subprocess.run([sys.executable, "-I", "tests/retrieval_soundness_R01.py"], cwd=LIB, capture_output=True, text=True)
check("X9", p.returncode == 0, f"suite exit={p.returncode} tail={p.stdout.strip().splitlines()[-1] if p.stdout.strip() else ''!r}")
print("RESULT", "ALL_HOLD" if ok else "SOME_FAIL"); sys.exit(0 if ok else 1)
