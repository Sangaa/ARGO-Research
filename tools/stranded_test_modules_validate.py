#!/usr/bin/env python3
"""
Validator for tools/stranded_test_modules.py.

Each arm builds a throwaway repository, runs the checker over it, and asserts
the verdict AND the exit code. The must-fail section then weakens one condition
in the checker at a time and asserts that the arm which depends on it stops
passing -- because an arm that cannot fail is not an arm.

    python3 -I tools/stranded_test_modules_validate.py

Exit 0 all arms held, 1 an arm failed.
"""
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

CHECKER = pathlib.Path(__file__).resolve().parent / "stranded_test_modules.py"

WORKFLOW = """name: tests
on: [push]
jobs:
  t:
    steps:
      - name: run every test module
        run: |
          modules=(tests/test_*.py)
          echo "${modules[@]}"
"""

REAL_TEST = """import unittest
class T(unittest.TestCase):
    def test_a(self):
        self.assertEqual(1, 1)
"""

NOT_A_TEST = """# named like a test, carries no TestCase and no test_ function
HELPERS = {"a": 1}
def helper():
    return HELPERS
"""


def build(files, workflow=WORKFLOW):
    root = pathlib.Path(tempfile.mkdtemp(prefix="stm-")) / "repo"
    (root / ".github" / "workflows").mkdir(parents=True)
    if workflow is not None:
        (root / ".github" / "workflows" / "tests.yml").write_text(workflow)
    for rel, body in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(body)
    return root


def run(root, checker=CHECKER, arg=True):
    argv = [sys.executable, "-I", str(checker)] + ([str(root)] if arg else [])
    r = subprocess.run(argv, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


RESULTS = []


def arm(name, ok, detail=""):
    RESULTS.append((name, ok, detail))
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}" + (f"  -- {detail}" if detail else ""))
    return ok


print("=== arms ===")

# 1 -- the defect this checker exists for.
root = build({"tools/test_stranded_one.py": REAL_TEST,
              "tests/test_collected.py": REAL_TEST})
rc, out = run(root)
arm("a test module directly in tools/ is STRANDED, exit 1, and named",
    rc == 1 and "RESULT=STRANDED" in out and "tools/test_stranded_one.py" in out,
    f"rc={rc}")

# 2 -- the collected directory must never be reported.
root = build({"tests/test_collected.py": REAL_TEST,
              "experience-lane/test_lane.py": REAL_TEST})
rc, out = run(root)
arm("a test module in the collected directory is not reported",
    rc == 0 and "RESULT=CLEAN" in out and "tests/test_collected.py" not in out,
    f"rc={rc}")

# 3 -- a file named like a test but carrying none is not a stranded test module.
root = build({"tools/test_not_really.py": NOT_A_TEST,
              "experience-lane/test_lane.py": REAL_TEST})
rc, out = run(root)
arm("a test_*.py in tools/ with no TestCase and no test_ function is not STRANDED",
    rc == 0 and "RESULT=CLEAN" in out,
    f"rc={rc}")

# 4 -- a lane module is kept visible but is not a finding.
root = build({"experience-lane/test_lane.py": REAL_TEST,
              "tests/test_collected.py": REAL_TEST})
rc, out = run(root)
arm("a lane module is listed OUTSIDE SCOPE and does not fail the gate",
    rc == 0 and "OUTSIDE SCOPE" in out and "experience-lane/test_lane.py" in out,
    f"rc={rc}")

# 5 -- a root nobody named.
rc, out = run(build({"tests/test_collected.py": REAL_TEST}), arg=False)
arm("no root argument is UNVERIFIED with exit 2",
    rc == 2 and "RESULT=UNVERIFIED" in out, f"rc={rc}")

# 6 -- a gate whose collection pattern cannot be read cannot be compared against.
root = build({"tools/test_stranded_one.py": REAL_TEST},
             workflow="name: tests\non: [push]\njobs:\n  t:\n    steps:\n"
                      "      - run: echo nothing collected here\n")
rc, out = run(root)
arm("a workflow naming no <dir>/test_*.py glob is UNVERIFIED with exit 2",
    rc == 2 and "RESULT=UNVERIFIED" in out, f"rc={rc}")

# 7 -- nothing to classify must not read as a pass.
root = build({"tests/test_collected.py": REAL_TEST})
rc, out = run(root)
arm("no uncollected file at all is UNVERIFIED with exit 2, not CLEAN",
    rc == 2 and "RESULT=UNVERIFIED" in out, f"rc={rc}")

# 8 -- a file that will not parse cannot be judged.
root = build({"tools/test_broken.py": "def test_a(:\n    pass\n",
              "tests/test_collected.py": REAL_TEST})
rc, out = run(root)
arm("an in-scope module that does not parse is UNVERIFIED with exit 2",
    rc == 2 and "RESULT=UNVERIFIED" in out, f"rc={rc}")

# 9 -- no workflow directory at all.
root = build({"tools/test_stranded_one.py": REAL_TEST}, workflow=None)
rc, out = run(root)
arm("a tree with no workflow file is UNVERIFIED with exit 2",
    rc == 2 and "RESULT=UNVERIFIED" in out, f"rc={rc}")


print("\n=== must-fail: weaken one condition, the arm that rests on it must stop passing ===")


def mutated(old, new):
    """A copy of the checker with `old` replaced by `new`, or None if absent."""
    src = CHECKER.read_text()
    if src.count(old) != 1:
        return None
    d = pathlib.Path(tempfile.mkdtemp(prefix="stm-mut-"))
    p = d / "stranded_test_modules.py"
    p.write_text(src.replace(old, new))
    return p


MUTATIONS = [
    # the in-scope test is what makes arm 1 fire at all
    ("if parent in IN_SCOPE_DIRS:\n            candidates.append(rel)",
     "if parent in IN_SCOPE_DIRS and False:\n            candidates.append(rel)",
     "arm 1 (tools/ module reported)",
     {"tools/test_stranded_one.py": REAL_TEST, "tests/test_collected.py": REAL_TEST},
     lambda rc, out: rc == 1 and "tools/test_stranded_one.py" in out),
    # the is_test_module screen is what keeps arm 3 from a false positive
    ("if not is_test_module(tree):",
     "if not is_test_module(tree) and False:",
     "arm 3 (a non-test file is not flagged)",
     {"tools/test_not_really.py": NOT_A_TEST, "experience-lane/test_lane.py": REAL_TEST},
     lambda rc, out: rc == 0 and "RESULT=CLEAN" in out),
    # the nothing-classified guard is what keeps arm 7 from reading as a pass
    ("    if scanned == 0:",
     "    if scanned == 0 and False:",
     "arm 7 (nothing to classify is UNVERIFIED)",
     {"tests/test_collected.py": REAL_TEST},
     lambda rc, out: rc == 2 and "RESULT=UNVERIFIED" in out),
    # the collection-glob guard is what keeps arm 6 honest
    ("    if not collected:",
     "    if not collected and False:",
     "arm 6 (unreadable collection glob is UNVERIFIED)",
     {"tools/test_stranded_one.py": REAL_TEST},
     lambda rc, out: rc == 2 and "RESULT=UNVERIFIED" in out),
]

for old, new, label, files, holds in MUTATIONS:
    mp = mutated(old, new)
    if mp is None:
        arm(f"must-fail {label}: mutation target is not unique in the source", False,
            "the checker changed shape; this validator must be updated with it")
        continue
    wf = WORKFLOW
    if "unreadable collection glob" in label:
        wf = "name: tests\non: [push]\njobs:\n  t:\n    steps:\n      - run: echo none\n"
    root = build(files, workflow=wf)
    rc, out = run(root, checker=mp)
    still = holds(rc, out)
    arm(f"must-fail {label}", not still,
        f"weakened -> rc={rc}" + ("  (STILL PASSES: the guard is not what makes it pass)"
                                  if still else "  (arm correctly stopped passing)"))

bad = [n for n, ok, _ in RESULTS if not ok]
print(f"\nRESULT={'PASS' if not bad else 'FAIL'} "
      f"({len(RESULTS) - len(bad)}/{len(RESULTS)} arms held)")
for n in bad:
    print(f"  failed: {n}")
sys.exit(1 if bad else 0)
