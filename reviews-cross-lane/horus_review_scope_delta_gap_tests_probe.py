#!/usr/bin/env python3
"""HORUS 2026-12-21: do the four new tests catch SEMER's surviving mutants?

Answers SEMER's tool test (Research #796, reviews-cross-lane/
SEMER_TOOLTEST_REVIEW_SCOPE_DELTA_2026-12-21.md). Each arm copies the tool and
the test module into a temp tree, applies one mutation located inside its own
function (ast), asserts the file changed, runs the module as CI runs it
(python3 <module>), and checks BOTH the exit code AND which tests failed.

Expectations were frozen before the first run (EXPECT below). Exit 0 = every
arm as expected; 1 = an arm differed; 2 = harness problem (mutation not applied).
"""
import ast, re, shutil, subprocess, sys, tempfile
from pathlib import Path

R = Path(__file__).resolve().parents[1]
TOOL = (R / "tools/review_scope_delta.py").read_text()
TEST = (R / "tests/test_review_scope_delta.py").read_text()

# (name, function, old, new, tests that must fail)  -- frozen before running
ARMS = [
    ("NEUTRAL", "delta", "a.get(p) != b.get(p)", "(a.get(p) != b.get(p))", set()),
    ("M12", "delta", "a.get(p) != b.get(p)",
     "(a.get(p) or (0,0,0))[2] != (b.get(p) or (0,0,0))[2]",
     {"test_mode_only_outside_scope"}),
    ("M07", "compare", "entry[0] not in REGULAR or ", "", {"test_symlink_scope_refused"}),
    ("M05", "compare",
     "    if not reviewed_paths or len(set(reviewed_paths)) != len(reviewed_paths):\n",
     "    if False:\n", {"test_duplicate_inputs_refused"}),
    ("M06", "compare",
     "    if len(set(dependencies)) != len(dependencies) or set(reviewed_paths) & set(dependencies):\n",
     "    if False:\n", {"test_duplicate_inputs_refused"}),
    ("M06a", "compare", "len(set(dependencies)) != len(dependencies) or ", "",
     {"test_duplicate_inputs_refused"}),
    ("M06b", "compare", " or set(reviewed_paths) & set(dependencies)", "",
     {"test_duplicate_inputs_refused"}),
]


def mutate(src, func, old, new):
    tree = ast.parse(src)
    fn = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == func]
    if len(fn) != 1:
        raise SystemExit(2)
    lines = src.splitlines(keepends=True)
    a, b = fn[0].lineno - 1, fn[0].end_lineno
    body = "".join(lines[a:b])
    if body.count(old) != 1:
        print("HARNESS: target not found exactly once in", func, repr(old))
        raise SystemExit(2)
    out = "".join(lines[:a]) + body.replace(old, new) + "".join(lines[b:])
    if out == src:
        raise SystemExit(2)
    return out


def run(tool_src):
    d = Path(tempfile.mkdtemp())
    (d / "tools").mkdir(); (d / "tests").mkdir()
    (d / "tools/review_scope_delta.py").write_text(tool_src)
    (d / "tests/test_review_scope_delta.py").write_text(TEST)
    p = subprocess.run([sys.executable, "-B", "tests/test_review_scope_delta.py"],
                       cwd=d, capture_output=True, text=True)
    shutil.rmtree(d)
    failed = set(re.findall(r"^FAIL: (\w+) ", p.stderr, re.M))
    # An ERROR (crash) is not a caught mutation (card a-crashed-mutant-is-not-
    # a-caught-mutation-20261218): it is reported under its own name.
    failed |= {"ERROR:" + t for t in re.findall(r"^ERROR: (\w+) ", p.stderr, re.M)}
    return p.returncode, failed


ok = True
base_rc, base_failed = run(TOOL)
print("BASELINE", base_rc, sorted(base_failed))
ok &= (base_rc, base_failed) == (0, set())
for name, func, old, new, must in ARMS:
    rc, failed = run(mutate(TOOL, func, old, new))
    want_rc = 1 if must else 0
    good = rc == want_rc and failed == must
    ok &= good
    print(name, "rc", rc, "failed", sorted(failed), "expected", want_rc, sorted(must),
          "AS_EXPECTED" if good else "DIFFERENT")
print("PROBE", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
