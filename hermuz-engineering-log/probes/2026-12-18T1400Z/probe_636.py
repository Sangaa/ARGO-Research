"""HERMUZ probe for Research #636 head b01a7cc2 (reviewer side).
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
def drop_subtraction(root):
    f = root / "tests/test_engine_suites.py"; src = f.read_text()
    new = src.replace("return proc.returncode, ran - not_executed,", "return proc.returncode, ran,")
    assert new != src, "mutation did not apply"; f.write_text(new)
def run(root, test):
    p = subprocess.run([sys.executable, "-I", "-B", "tests/test_engine_suites.py", "EngineSuites." + test],
                       cwd=root, capture_output=True, text=True, timeout=900)
    msg = [l for l in p.stderr.splitlines() if "tests ran" in l or "exited" in l]
    return ("GREEN" if p.returncode == 0 else "RED"), (msg[0].strip() if msg else p.stderr.strip().splitlines()[-1])
def arm(name, test, *muts):
    with tempfile.TemporaryDirectory() as t:
        root = Path(t) / "wt"; shutil.copytree(WT, root, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        notes = [m(root) for m in muts]
        v, why = run(root, test); print("%-34s %-5s %s %s" % (name, v, why, [n for n in notes if n]))
        return v
res = {}
res["clean"] = run(WT, "test_r02_runtime_pilot")[0]; print("clean r02", res["clean"])
for k, (d, test) in SUITES.items():
    res["skip1_" + k] = arm("skip ONE in " + k, test, lambda r, d=d: skip_one(r, d))
    res["skip1_nosub_" + k] = arm("skip ONE in %s, no subtraction" % k, test, lambda r, d=d: skip_one(r, d), drop_subtraction)
res["slack_r02"] = arm("r02 +1 passing, skip ONE (WASL)", "test_r02_runtime_pilot",
                       lambda r: add_passing(r, SUITES["r02"][0]), lambda r: skip_one(r, SUITES["r02"][0]))
exp = {"clean": "GREEN", "slack_r02": "GREEN"}
exp.update({"skip1_" + k: "RED" for k in SUITES}); exp.update({"skip1_nosub_" + k: "GREEN" for k in SUITES})
bad = [k for k in exp if res[k] != exp[k]]
print("RESULT=%s" % ("AS_EXPECTED" if not bad else "UNEXPECTED " + ",".join(bad)))
