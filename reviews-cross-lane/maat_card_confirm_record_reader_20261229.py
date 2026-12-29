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
if not os.path.isdir(os.path.join(LIB, "cards")) or len(files) < 100 or not os.path.exists(os.path.join(LIB, ".git")):
    print(f"E REFUSED: library input unavailable ({LIB}: cards={len(files)}, git={os.path.exists(os.path.join(LIB, '.git'))}); census NOT MEASURED")
    print("RESULT UNAVAILABLE"); sys.exit(4)
print(f"E cards read: {len(files)}")
for f in files:
    c = json.load(open(f)); t = pool_v3.rtext(c); _, b = vr.records(t)
    hits = [l for l in b if l.lstrip().startswith(("VERDICT=REFUTED", "VERDICT=INCONCLUSIVE"))]
    if hits: n += 1; ids.append(os.path.basename(f))
print(f"E malformed refutation lines in live cards: {n} want 0 {'ok' if n == 0 else 'MISMATCH'} {ids[:5]}")
print("RESULT", "ALL_AS_PREDICTED" if bad == 0 and n == 0 else "MISMATCH"); sys.exit(1 if bad or n else 0)
