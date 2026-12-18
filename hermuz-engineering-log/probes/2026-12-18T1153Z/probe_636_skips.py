#!/usr/bin/env python3
"""HERMUZ probe on Research #636 (ARGO, E8): does a suite whose tests are all SKIPPED pass the gate?
Usage: python3 -I -B probe_636_skips.py <research_checkout_at_head> [<fixed_test_file>]
Mutations are located by ast (each test_* FunctionDef inside a TestCase class), not by text order,
and each arm checks that the mutation took effect (inner 'skipped=' appears in the inner run)."""
import ast, shutil, subprocess, sys, tempfile, re, json
from pathlib import Path

SRC = Path(sys.argv[1]).resolve()
FIX = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else None

def skip_tests_in(path, only=None):
    src = path.read_text()
    tree = ast.parse(src)
    lines = src.splitlines(keepends=True)
    inserts = []
    for cls in [n for n in tree.body if isinstance(n, ast.ClassDef)]:
        for fn in cls.body:
            if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)) and fn.name.startswith("test"):
                ln = (fn.decorator_list[0].lineno if fn.decorator_list else fn.lineno) - 1
                indent = re.match(r"\s*", lines[ln]).group(0)
                inserts.append((ln, indent + '@unittest.skip("HERMUZ probe: skipped")\n'))
    for ln, text in sorted(inserts, reverse=True):
        lines.insert(ln, text)
    path.write_text("".join(lines))
    return len(inserts)

def arm(name, mutate):
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp) / "repo"
        shutil.copytree(SRC, repo, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        if FIX:
            shutil.copy2(FIX, repo / "tests/test_engine_suites.py")
        n = mutate(repo)
        p = subprocess.run([sys.executable, "-B", "tests/test_engine_suites.py", "-v"], cwd=repo,
                           capture_output=True, text=True, timeout=900)
        took = None
        if n:
            d = name.split("|")[1]
            for extra in ([] if "+" not in d else d.split("+")[1:]):
                pass
            took = inner_run(repo, d)
        res = {"arm": name, "mutated_tests": n, "rc": p.returncode,
               "outer": [l for l in p.stderr.splitlines() if l.startswith("test_")],
               "inner_skips_seen": took}
        print(json.dumps(res, ensure_ascii=False))
        return res

def inner_run(repo, spec):
    dirs = spec.split("+")
    with tempfile.TemporaryDirectory() as t2:
        w = Path(t2) / "suite"; w.mkdir()
        for d in dirs:
            shutil.copytree(repo / d, w, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
        flags = ["-I", "-B"] if dirs[0].startswith("tools") else ["-B"]
        q = subprocess.run([sys.executable, *flags, "-m", "unittest", "discover"], cwd=w,
                           capture_output=True, text=True, timeout=600)
        return q.stderr.strip().splitlines()[-1] + " | " + [l for l in q.stderr.splitlines() if l.startswith("Ran ")][-1]

def skip_dir(d):
    def m(repo):
        return sum(skip_tests_in(f) for f in sorted((repo / d).glob("test*.py")))
    return m

def skip_file(f):
    return lambda repo: skip_tests_in(repo / f)

# Inner-run evidence that skips counted as "Ran": show the inner summary for one arm
def inner_summary(d):
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp) / "repo"
        shutil.copytree(SRC / d, repo)
        for f in repo.glob("test*.py"): skip_tests_in(f)
        flags = ["-I", "-B"] if d.startswith("tools") else ["-B"]
        p = subprocess.run([sys.executable, *flags, "-m", "unittest", "discover"], cwd=repo,
                           capture_output=True, text=True, timeout=600)
        print(json.dumps({"inner": d, "rc": p.returncode, "tail": p.stderr.strip().splitlines()[-3:]}))

arm("C0 clean", lambda r: 0)
arm("S1 every R05 archive test skipped|experience-r05", skip_dir("experience-r05"))
arm("S2 every R02 pilot test skipped|tools/cognitive_runtime_pilot", skip_dir("tools/cognitive_runtime_pilot"))
arm("S3 R05 test_recovery.py skipped only|experience-r05", skip_file("experience-r05/test_recovery.py"))
arm("S4 receipt-delta contract test skipped|experience-r05+experience-r05-receipt-delta", skip_file("experience-r05-receipt-delta/test_receipt_contract.py"))
