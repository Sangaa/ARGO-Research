# HERMUZ harness for the controls in attacks.txt (answers Codex P1 on Research #1019).
# usage: python3 -I -B attacks.py <ARGO-Research checkout> <ARGO-Library full-history checkout>
# Measured on Research b5d5a6cf / Library 667bd105, CPython 3 on Linux, one run per arm.
import glob, json, os, shutil, subprocess, sys, tempfile
R, L = map(os.path.abspath, sys.argv[1:3])
P = os.path.join(R, "reviews-cross-lane/maat_card_confirm_record_reader_20261229.py")
work = tempfile.mkdtemp()
BASE = "667bd105132fece203cf8dd43cd25c0f98459500"  # Library baseline the fixtures are built from (Codex P2 on #1020)
def sh(*a, **k): return subprocess.run(a, capture_output=True, text=True, **k)
def clone(name, rev=None):
    d = os.path.join(work, name); sh("git", "clone", "-q", L, d)
    if rev: sh("git", "-C", d, "checkout", "-q", rev)
    return d
# proposed fix, applied to a copy (MAAT's file is not edited)
src = open(P).read(); old = 'print(f"E cards read: {len(files)}")'
new = '''tree = subprocess.run(["git", "-C", LIB, "ls-files", "cards/*.json"], capture_output=True, text=True).stdout.split()
head = subprocess.run(["git", "-C", LIB, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
if len(tree) != len(files):
    print(f"E REFUSED: worktree cards={len(files)} != head tree cards={len(tree)}; census NOT MEASURED"); print("RESULT UNAVAILABLE"); sys.exit(4)
print(f"E library head: {head} cards in tree: {len(tree)}")
print(f"E cards read: {len(files)}")'''
assert src.count(old) == 1
FIX = os.path.join(work, "fixed.py"); open(FIX, "w").write(src.replace(old, new))
def run(probe, lib):
    p = sh(sys.executable, "-I", "-B", probe, R, lib, cwd=work)
    for l in p.stdout.splitlines():
        if l.startswith(("E ", "RESULT")): print("   ", l)
    print("    exit=%d" % p.returncode)
# D control: unmutated copy in a temp dir
t = os.path.join(work, "d"); shutil.copytree(os.path.join(R, "hermuz-e9-eligibility-rule"), t)
p = sh(sys.executable, "-I", "-B", os.path.join(t, "pool_v3.py"), os.path.join(R, "thoth-eligibility-study/eligibility_routes.py"), "selftest")
print("D-control: unmutated temp copy, pool_v3.py selftest exit=%d (want 0)" % p.returncode)
# E-truncated: keep the first 120 card files in sorted order, delete the rest
a = clone("trunc", BASE); fs = sorted(glob.glob(os.path.join(a, "cards", "*.json")))
for f in fs[120:]: os.remove(f)
# E-stale: Library checked out at 3383304a (110 cards in its tree)
b = clone("stale", "3383304a453f4a98f99419b09df8154a524d8925")
# E-planted: first card (sorted) gets a REFUTED line whose SCOPE holds an inner quote
c = clone("planted", BASE); f = sorted(glob.glob(os.path.join(c, "cards", "*.json")))[0]
card = json.load(open(f))
card["verifier"] = (card.get("verifier") or "") + '\nVERDICT=REFUTED SEAT=HORUS WITNESS=https://github.com/Sangaa/ARGO-Research/pull/812 SCOPE="ran "x.py" twice"'
json.dump(card, open(f, "w"))
for name, lib in (("E-truncated (120 of 314 files)", a), ("E-stale (3383304a)", b), ("E-planted (" + os.path.basename(f) + ")", c)):
    print("---", name); print("  original probe:"); run(P, lib); print("  probe with proposed fix:"); run(FIX, lib)
shutil.rmtree(work)
