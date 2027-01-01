# MAAT probe on Research #1088 head 15d53928 (verdict_unread.py). Copies the tool dir, mutates only the copy.
import ast, os, shutil, subprocess, sys, json, tempfile
SRC = sys.argv[1]; LIB = sys.argv[2]
def copy():
    d = tempfile.mkdtemp(); shutil.copytree(SRC, d + "/t"); return d + "/t"
def selftest(d):
    r = subprocess.run([sys.executable, "-I", "-B", "verdict_unread.py", "--selftest"], cwd=d, capture_output=True, text=True)
    return r.returncode, [l for l in r.stdout.splitlines() if "one quote" in l or "SELFTEST" in l]
# M1: narrow the frozen RECORD (copy only) so ONE inner quote is refused; locate the string constant with ast
d = copy(); p = d + "/verdict_record.py"; s = open(p).read()
old = r'(?P<scope>[^\"]*\S[^\"]*)'; new = r'(?P<scope>[^\"]*[^\"\s][^\"]*)'
assert s.count(old) == 1; s2 = s.replace(old, new); ast.parse(s2)
assert any(isinstance(n, ast.Constant) and isinstance(n.value, str) and '[^\\"\\s]' in n.value for n in ast.walk(ast.parse(s2)))
open(p, "w").write(s2)
sys.path.insert(0, d); import importlib; import verdict_record as vrm
print("M1 applied; behaviour change:", vrm.records('VERDICT=REFUTED SEAT=HERMUZ WITNESS=https://github.com/Sangaa/ARGO-Research/pull/812 SCOPE="a" b"')[0] == [])
print("M1 selftest:", selftest(d)); sys.path.pop(0); del sys.modules["verdict_record"]
# M2: revert the QUOTE_IN_SCOPE message to the pre-#1088 wording (copy only)
d = copy(); p = d + "/verdict_unread.py"; s = open(p).read()
i = s.index('return ("QUOTE_IN_SCOPE'); j = s.index('instead)")', i) + len('instead)")')
s2 = s[:i] + 'return "QUOTE_IN_SCOPE (a double quote inside SCOPE ends it; use \' instead)"' + s[j:]
ast.parse(s2); open(p, "w").write(s2)
print("M2 selftest:", selftest(d))
# Fresh shapes through the real tool (unmutated), predictions frozen in PRED
sys.path.insert(0, SRC); import verdict_unread as vu
U = "https://github.com/Sangaa/ARGO-Research/pull/812"; H = 'VERDICT=REFUTED SEAT=HERMUZ WITNESS=%s SCOPE=' % U
PRED = {
 "adjacent two": (H + '"a"" b"', 1, "QUOTE_IN_SCOPE"),
 "two spaced": (H + '"ran x" and y" z"', 1, "TEXT_AFTER_SCOPE"),
 "absorbed tail": (H + '"re-ran x.py" (bounded)"', 0, None),
 "quote first": (H + '""x"', 0, None),
}
for n, (line, want, tag) in PRED.items():
    with tempfile.TemporaryDirectory() as lib:
        os.mkdir(lib + "/cards"); json.dump({"id": "c", "verifier": line}, open(lib + "/cards/c.json", "w"))
        out = []; code = vu.run(lib, None, out.append); txt = "\n".join(out)
    got_tag = next((t for t in ["QUOTE_IN_SCOPE", "TEXT_AFTER_SCOPE"] if t in txt), None)
    print("fresh %-14s predicted %d %-16s got %d %-16s %s" % (n, want, tag or "-", code, got_tag or "-", "HELD" if (code, got_tag) == (want, tag) else "MISS"))
# Live library: unread count, and valid records whose scope holds a quote (absorbed-tail exposure)
cards, _ = vu.load(LIB); import pool_v3
print("live cards", len(cards), "unread", len(vu.unread(cards)),
      "valid scopes holding a quote", sum(1 for c in cards for r in vu.vr.records(pool_v3.rtext(c))[0] if '"' in r[3]))
