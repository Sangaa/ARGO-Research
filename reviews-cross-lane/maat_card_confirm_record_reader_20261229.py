import ast, importlib.util, os, shutil, subprocess, sys, tempfile, json, glob
R = sys.argv[1]; LIB = sys.argv[2]
D = os.path.join(R, "hermuz-e9-eligibility-rule")
sys.path.insert(0, D)
import pool_v3, verdict_record as vr
spec = importlib.util.spec_from_file_location("er", os.path.join(R, "thoth-eligibility-study/eligibility_routes.py"))
er = importlib.util.module_from_spec(spec); spec.loader.exec_module(er); pool_v3.er = er
W = "https://github.com/Sangaa/ARGO-Research/pull/812"
def rec(v, seat="SEMER", scope="ran x"):
    return f'VERDICT={v} SEAT={seat} WITNESS={W} SCOPE="{scope}"'
def card(ver): return {"id": "probe", "author": "ARGO", "verifier": ver}
C = rec("CONFIRMED_BOUNDED")
cases = {
 "A inner quote": (card(C + "\n" + rec("REFUTED", "HORUS", 'ran "x.py" twice')), "T2"),
 "B ; tab CRLF":  (card(C + "\r\n" + rec("REFUTED", "HORUS", "ran x.py;\t2 failures") + "\r\n"), "T2_NEG"),
 "C lower seat":  (card(C + "\n" + rec("REFUTED", "horus")), "T2"),
}
bad = 0
for k, (c, want) in cases.items():
    got = pool_v3.tier(c); ok = got == want; bad += not ok
    print(f"{k:14} want {want:6} got {got:6} {'ok' if ok else 'MISMATCH'}")
# D: mutant inside the real reader, located by ast
src = open(os.path.join(D, "verdict_record.py")).read()
tree = ast.parse(src)
fn = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "records"][0]
old = 'text.split("\\n")'
seg = ast.get_source_segment(src, fn); assert seg.count(old) == 1
mut = src.replace(seg, seg.replace(old, '__import__("re").split(r"[\\n;]", text)')); ast.parse(mut)
tmp = tempfile.mkdtemp(); shutil.copytree(D, os.path.join(tmp, "d"))
open(os.path.join(tmp, "d", "verdict_record.py"), "w").write(mut)
sys.path.insert(0, os.path.join(tmp, "d"))
import importlib
spec2 = importlib.util.spec_from_file_location("vrm", os.path.join(tmp, "d", "verdict_record.py")); vrm = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(vrm)
changed = vrm.records(rec("REFUTED", scope="a; b")) != vr.records(rec("REFUTED", scope="a; b"))
p = subprocess.run([sys.executable, "-I", "-B", os.path.join(tmp, "d", "pool_v3.py"), os.path.join(R, "thoth-eligibility-study/eligibility_routes.py"), "selftest"], capture_output=True, text=True)
fails = [l for l in p.stdout.splitlines() if "MISMATCH" in l or "FAIL" in l or " BAD" in l]
print(f"D reader mutant parses=1 behaviour_changed={changed} selftest_exit={p.returncode} want 3 {'ok' if p.returncode == 3 else 'MISMATCH'}")
for l in fails[:6]: print("   ", l)
bad += p.returncode != 3
# E: live library population
n = 0; ids = []
files = sorted(glob.glob(os.path.join(LIB, "cards", "*.json")))
# Codex P1 on #1017: no cards read is UNAVAILABLE, never a clean census.
# WASL 8183354827 / HERMUZ 8186205243: bind the census to the checkout's own tree and head,
# not to a floor of 100; optional argv[3] = the library head the census must be taken at.
def _git(*a):
    try: return subprocess.run(["git", "-C", LIB, *a], capture_output=True, text=True, timeout=60)
    except Exception: return None
_h = _git("rev-parse", "HEAD"); head = _h.stdout.strip() if _h and _h.returncode == 0 else ""
# Codex P2 on #1023: ls-files reads the index; read HEAD's tree and compare names, not counts.
_t = _git("ls-tree", "-r", "--name-only", "HEAD", "--", "cards/")
tree_names = {n for n in _t.stdout.split("\n") if n.endswith(".json") and n.count("/") == 1} if _t and _t.returncode == 0 else None
tree = len(tree_names) if tree_names is not None else -1
disk_names = {"cards/" + os.path.basename(f) for f in files}
# Codex P2 on #1023 4897dc51: an edited, added or deleted card in the work tree is not HEAD's content.
_s = _git("status", "--porcelain", "--untracked-files=all", "--", "cards/"); dirty = (_s is None or _s.returncode != 0 or _s.stdout.strip() != "")
want_head = sys.argv[3] if len(sys.argv) > 3 else ""
why = ("not a git checkout" if not head else "tree lists no cards" if tree <= 0
       else "cards on disk != cards in HEAD tree" if disk_names != tree_names
       else "cards differ from HEAD in the work tree" if dirty
       else "head != requested head" if want_head and not head.startswith(want_head) else "")
if why:
    # refusal names the obstacle and counts only; no local path is printed
    print(f"E REFUSED: library input unavailable ({why}: disk={len(files)} tree={tree} head={head[:12] or 'NONE'}); census NOT MEASURED")
    print("RESULT UNAVAILABLE"); sys.exit(4)
print(f"E library head: {head} (tree cards={tree})")
print(f"E cards read: {len(files)}")
for f in files:
    c = json.load(open(f)); t = pool_v3.rtext(c); _, b = vr.records(t)
    hits = [l for l in b if l.lstrip().startswith(("VERDICT=REFUTED", "VERDICT=INCONCLUSIVE"))]
    if hits: n += 1; ids.append(os.path.basename(f))
print(f"E malformed refutation lines in live cards: {n} want 0 {'ok' if n == 0 else 'MISMATCH'} {ids[:5]}")
print("RESULT", "ALL_AS_PREDICTED" if bad == 0 and n == 0 else "MISMATCH"); sys.exit(1 if bad or n else 0)
