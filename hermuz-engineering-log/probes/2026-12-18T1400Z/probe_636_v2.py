"""HERMUZ probe for Research #636 head 51be3a62 (v2; v1 ran on b01a7cc2) (reviewer side).
Arms: skip ONE test per suite (expect RED); mutant without the subtraction (expect the
skip-one arms to go GREEN, proving the subtraction is what catches them); WASL's slack
case: one extra passing test added + one skipped (expect GREEN = lower-bound by design).
Run: python3 -I -B probe_636.py <worktree>"""
import ast, re, shutil, subprocess, sys, tempfile
from pathlib import Path
WT = Path(sys.argv[1]).resolve()
SUITES = {
 "r02": ("tools/cognitive_runtime_pilot", "test_r02_runtime_pilot"),
 "r05": ("experience-r05", "test_r05_experience_archive"),
 "refusal": ("experience-r05-unsupported-refusal", "test_r05_unsupported_refusal"),
 "delta": ("experience-r05-receipt-delta", "test_r05_with_receipt_delta"),
}
def first_test(dirpath):
    for f in sorted(dirpath.glob("test*.py")):
        tree = ast.parse(f.read_text())
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                for m in node.body:
                    if isinstance(m, ast.FunctionDef) and m.name.startswith("test"):
                        return f, m
    raise SystemExit("no test in %s" % dirpath)
def skip_one(root, d):
    f, m = first_test(root / d)
    lines = f.read_text().splitlines(True)
    ln = (m.decorator_list[0].lineno if m.decorator_list else m.lineno) - 1
    ind = re.match(r"\s*", lines[ln]).group(0)
    lines.insert(ln, "%s@__import__('unittest').skip('HERMUZ probe')\n" % ind)
    f.write_text("".join(lines)); return "%s::%s" % (f.name, m.name)
def add_passing(root, d):
    f, m = first_test(root / d)
    src = f.read_text()
    tree = ast.parse(src); cls = next(n for n in ast.walk(tree) if isinstance(n, ast.ClassDef) and any(getattr(b,'name',None)==m.name and b.lineno==m.lineno for b in n.body))
    lines = src.splitlines(True); ind = re.match(r"\s*", lines[m.lineno - 1]).group(0)
    lines.insert(cls.end_lineno, "\n%sdef test_hermuz_probe_extra(self):\n%s    self.assertTrue(True)\n" % (ind, ind))
    f.write_text("".join(lines))
def _in_fn(root, fn, old, new):
    f = root / "tests/test_engine_suites.py"; src = f.read_text()
    node = [n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == fn][0]
    L = src.splitlines(True); a, b = node.lineno - 1, node.end_lineno; body = "".join(L[a:b])
    assert body.count(old) == 1, (fn, old); out = "".join(L[:a]) + body.replace(old, new) + "".join(L[b:])
    assert out != src; f.write_text(out)
def drop_subtraction(root): _in_fn(root, "counts", "return ran - skipped - xfail,", "return ran,")
def drop_skip_check(root): _in_fn(root, "problems", "if skipped or xfail:", "if False:")
def run(root, test):
    p = subprocess.run([sys.executable, "-I", "-B", "tests/test_engine_suites.py", "EngineSuites." + test],
                       cwd=root, capture_output=True, text=True, timeout=900)
    kinds = sorted({k for k in ("SUITE FAILED", "SKIPPED TESTS", "BELOW FLOOR") if k in p.stderr})
    return ("GREEN" if p.returncode == 0 else "RED"), ",".join(kinds) or p.stderr.strip().splitlines()[-1]
def arm(name, test, *muts):
    with tempfile.TemporaryDirectory() as t:
        root = Path(t) / "wt"; shutil.copytree(WT, root, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        notes = [m(root) for m in muts]
        v, why = run(root, test); print("%-34s %-5s %s %s" % (name, v, why, [n for n in notes if n]))
        return v
res = {}
res["clean"] = run(WT, "test_r02_runtime_pilot")[0]; print("clean r02", res["clean"])
exp = {"clean": "GREEN"}
for k, (d, test) in SUITES.items():
    res["skip1_" + k] = arm("skip ONE in " + k, test, lambda r, d=d: skip_one(r, d)); exp["skip1_" + k] = "RED"
r02 = SUITES["r02"][0]
for name, muts, want in [
    ("r02 +1 passing, skip ONE (WASL)", [], "RED"),
    ("WASL case, skip check removed", [drop_skip_check], "GREEN"),
    ("skip ONE, skip check removed", "S", "RED"),
    ("skip ONE, subtraction removed", "U", "RED"),
    ("skip ONE, both removed (pair)", "SU", "GREEN")]:
    if muts == [] or muts == [drop_skip_check]:
        ms = [lambda r: add_passing(r, r02), lambda r: skip_one(r, r02)] + muts
    else:
        ms = [lambda r: skip_one(r, r02)] + [{"S": drop_skip_check, "U": drop_subtraction}[c] for c in muts]
    res[name] = arm(name, "test_r02_runtime_pilot", *ms); exp[name] = want
bad = [k for k in exp if res[k] != exp[k]]
print("RESULT=%s" % ("AS_EXPECTED" if not bad else "UNEXPECTED " + ",".join(bad)))
