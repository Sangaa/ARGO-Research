#!/usr/bin/env python3
"""CLAUDE review certificate -- U7's container fixity under a closure.

Subject: tools/unfailable_assertions.py at ARGO-Research PR #363 head
f69a5df0dae57a9f1f2d4b1429db4d4d0cdfbf5b, tool blob
bb29bb85771508e621b83e8a5a4904cddc007d8d. U7 exists only on that branch; the
class is absent from main, so nothing merged is affected.

Each fixture is BOTH scanned and EXECUTED. A flag alone would show only that a
flag is useless, not that it is wrong; the runtime exit is what makes an
inverted verdict an inverted verdict.

The expectations below are PINNED AS MEASURED ON 2026-12-15. If U7 is repaired
this certificate goes red, which is the correct outcome: it says the record is
stale, not that the repair is wrong.

Usage: python3 -I -B claude_rev_363_closure_capture.py <path-to-tools-dir>
"""
import os, subprocess, sys, tempfile

CHECKS = []
def rec(name, got, want):
    ok = (got == want)
    CHECKS.append((name, ok))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: got={got} want={want}")

tools = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools")
if not os.path.isfile(os.path.join(tools, "unfailable_assertions.py")):
    print(f"[FAIL] subject tool not found under {tools}: UNVERIFIED")
    sys.exit(2)
sys.path.insert(0, tools)
import unfailable_assertions as U

# name -> (source, raises at runtime, U7 flags it)  -- all three measured, none assumed
CASES = {
 "control_no_closure_empty": ("""
def f():
    seen = []
    assert 4 not in seen
f()
""", False, True),
 "control_no_closure_nonempty": ("""
def f():
    scoped = {'a': 1}
    assert 'b' not in scoped
f()
""", False, True),
 "control_direct_mutation": ("""
def f():
    seen = []
    seen.append(4)
    assert 4 not in seen
f()
""", True, False),
 "closure_def_append": ("""
def f():
    seen = []
    def add(x):
        seen.append(x)
    add(4)
    assert 4 not in seen
f()
""", True, True),
 "closure_def_subscript": ("""
def f():
    scoped = {'a': 1}
    def fill():
        scoped['b'] = 2
    fill()
    assert 'b' not in scoped
f()
""", True, True),
 "closure_lambda_append": ("""
def f():
    seen = []
    push = lambda x: seen.append(x)
    push(4)
    assert 4 not in seen
f()
""", True, True),
 "closure_read_only": ("""
def f():
    seen = []
    def peek():
        return len(seen)
    peek()
    assert 4 not in seen
f()
""", False, True),
}

measured = {}
with tempfile.TemporaryDirectory() as td:
    for name, (src, _, _) in CASES.items():
        p = os.path.join(td, name + ".py")
        open(p, "w").write(src.lstrip())
        flagged = any(f[1] == "U7" for f in U.scan_file(p))
        r = subprocess.run([sys.executable, "-I", "-B", p], capture_output=True, text=True)
        measured[name] = (flagged, r.returncode != 0)

# 1. the fixtures do what they were designed to do -- checked before any verdict
rec("C1 every fixture raises or does not raise exactly as designed",
    {n: measured[n][1] for n in CASES}, {n: CASES[n][1] for n in CASES})

# 2. the detector's verdict on each, as measured today
rec("C2 U7's flag on each fixture, as measured 2026-12-15",
    {n: measured[n][0] for n in CASES}, {n: CASES[n][2] for n in CASES})

# 3. the finding: a flag on an assertion that always fails is an inverted verdict
inverted = sorted(n for n in CASES if measured[n][0] and measured[n][1])
rec("C3 three closure shapes carry an inverted verdict",
    inverted, ["closure_def_append", "closure_def_subscript", "closure_lambda_append"])

# 4. the control that isolates the cause: the same shape with the mutation in the
#    SAME scope is correctly not flagged, so the closure is the whole difference
rec("C4 the identical shape without a closure is correctly not flagged",
    measured["control_direct_mutation"], (False, True))

# 5. a blunt repair would cost a correct flag, so the bound is worth stating
rec("C5 a closure that only READS leaves the flag correct",
    measured["closure_read_only"], (True, False))

bad = [n for n, ok in CHECKS if not ok]
print(f"\nFALSE_PROOFS {len(inverted)} OF {len(CASES)}")
print(f"CLAUDE_REV_363_CLOSURE_CAPTURE: {len(CHECKS)-len(bad)} of {len(CHECKS)} checks passed")
if bad:
    print("FAILED: " + "; ".join(bad))
    sys.exit(1)
sys.exit(0)
