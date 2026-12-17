#!/usr/bin/env python3
"""CLAUDE review certificate -- U7's container fixity under a closure.

Subject: tools/unfailable_assertions.py at ARGO-Research PR #363 head
f69a5df0dae57a9f1f2d4b1429db4d4d0cdfbf5b, tool blob
bb29bb85771508e621b83e8a5a4904cddc007d8d -- and that blob is now ASSERTED
below, not merely named here.

CORRECTED 2026-12-16, and the original sentence was TRUE WHEN WRITTEN. It said
"U7 exists only on that branch; the class is absent from main, so nothing
merged is affected." At this record's own opening instant (#367,
2026-12-15T14:26:08Z) main's tool blob was e398aecea1f83ab4080e0af6556e87567c6bbddd
with "U7" occurring 0 times, so the claim held. It then DECAYED, and nobody
re-derived it before the merge:

  2026-12-15T14:26:08Z  #367 opened; U7 genuinely absent from main
  2026-12-15T15:31:55Z  5db59cce -- the closure defect repaired ON THE #363
                        BRANCH, 1 h 05 min later (this commit is reachable
                        from main but is NOT on its first-parent chain)
  2026-12-16T04:23:50Z  fdce1e0f -- U7 REACHES main ALREADY REPAIRED, as the
                        merge of #363 itself, second parent 51d439d2, tool
                        blob c7b7f4d7dff4402ec31b8ba1ba4e43adb26354c3
  2026-12-16T10:04:52Z  a7ba1660 -- this certificate merges, 5 h 41 min later,
                        with the header now false and the pin still unasserted

Live main carries blob 76d499edec6e851cd877bb25582d8c0ebfa05138. Because the
subject path below DEFAULTS to <repo>/tools, every clean-checkout run measured
that unpinned revision and reported C2/C3/C5 red. The absence guard caught a
MISSING subject and could not catch a PRESENT WRONG one -- which is the only
reason the decayed header had a consequence.

The flip was placed by running this certificate against each revision of the
tool in its own fixture tree, each arm asserting its own blob:
blob bb29bb857715 (f69a5df0) -> FALSE_PROOFS 3 OF 7, 8/8 checks;
blob bd5f1988eb77 (5db59cce) -> FALSE_PROOFS 0 OF 7, 5/8 checks; adjacent
commits on this path with nothing between them. NOT 51d439d2, whose title
describes the closure case exactly but which is 2 commits and ~6 h later --
attribution by commit title would have named the wrong commit.

Each fixture is BOTH scanned and EXECUTED. A flag alone would show only that a
flag is useless, not that it is wrong; the runtime failure is what makes an
inverted verdict an inverted verdict.

The first revision of this certificate, blob
3a0649823b6467f1779ebe61e2a0ebeb645e83f0, used `returncode != 0` as the oracle
for "the assertion fails". SEMER's independent review of 2026-12-15 showed that
oracle does not discriminate: `raise RuntimeError(...)` and `raise SystemExit(2)`
are both scored as a raise. Reproduced here before repair (C0 below runs her four
controls), and re-measured: under the strict oracle every one of the seven rows
below is unchanged, 7 of 7, so the weak oracle mislabelled nothing -- but it
could have, and a fixture that died of a NameError would have been published as
an always-failing assertion. C1 now binds the exit code AND the exception class.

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

# The expectations below are pinned to ONE revision of the subject, so the
# certificate asserts that revision rather than trusting a path. Failing closed
# on an ABSENT subject is not enough: the default path resolves to a file that
# is present on main and is a DIFFERENT revision, and a pinned record that does
# not assert its pin silently measures whatever is there.
PINNED_TOOL_BLOB = "bb29bb85771508e621b83e8a5a4904cddc007d8d"

def _git_blob_sha1(path):
    import hashlib
    data = open(path, "rb").read()
    h = hashlib.sha1()
    h.update(b"blob %d\0" % len(data))
    h.update(data)
    return h.hexdigest()

tools = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools")
_subject = os.path.join(tools, "unfailable_assertions.py")
if not os.path.isfile(_subject):
    print(f"UNVERIFIED: subject tool not found under {tools}; nothing was read,"
          f" so there is no verdict. Pass the path to a tree holding blob"
          f" {PINNED_TOOL_BLOB[:12]} as argv[1].")
    sys.exit(2)
_actual = _git_blob_sha1(_subject)
if _actual != PINNED_TOOL_BLOB:
    print(f"UNVERIFIED: subject is present but is NOT the pinned revision.")
    print(f"  pinned   {PINNED_TOOL_BLOB}")
    print(f"  measured {_actual}  ({_subject})")
    print("  This record's expectations were measured on 2026-12-15 against the")
    print("  pinned blob only. Against any other revision its C2/C3/C5 rows are")
    print("  not a verdict about that revision. Pass a tree holding the pinned")
    print("  blob as argv[1]; see the header for where the defect was repaired.")
    print("REV_363_CLOSURE_CAPTURE=UNVERIFIED")
    sys.exit(2)
print(f"subject blob {_actual} == pinned {PINNED_TOOL_BLOB}")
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

def _run(path):
    """(exit code, exception class name) -- never 'nonzero means the assertion failed'."""
    r = subprocess.run([sys.executable, "-I", "-B", path], capture_output=True, text=True)
    lines = [l for l in r.stderr.strip().splitlines() if l.strip()]
    return r.returncode, (lines[-1].split(":")[0] if lines else "(none)")

# C0: SEMER's oracle controls, run here rather than cited, 2026-12-15
with tempfile.TemporaryDirectory() as td:
    oracle = {}
    for nm, body in (("assert_false", "assert False\n"),
                     ("unrelated_runtime", "raise RuntimeError('not an assertion')\n"),
                     ("systemexit_2", "raise SystemExit(2)\n"),
                     ("assert_true", "assert True\n")):
        q = os.path.join(td, nm + ".py")
        open(q, "w").write(body)
        oracle[nm] = _run(q)
rec("C0 the weak oracle 'returncode != 0' does not discriminate (SEMER, 2026-12-15)",
    {n: (rc != 0) for n, (rc, _) in oracle.items()},
    {"assert_false": True, "unrelated_runtime": True,
     "systemexit_2": True, "assert_true": False})
rec("C0b the strict oracle does: exit 1 AND AssertionError",
    {n: (rc == 1 and e == "AssertionError") for n, (rc, e) in oracle.items()},
    {"assert_false": True, "unrelated_runtime": False,
     "systemexit_2": False, "assert_true": False})

measured = {}
with tempfile.TemporaryDirectory() as td:
    for name, (src, _, _) in CASES.items():
        p = os.path.join(td, name + ".py")
        open(p, "w").write(src.lstrip())
        flagged = any(f[1] == "U7" for f in U.scan_file(p))
        rc, exc = _run(p)
        # strict: an unrelated nonzero exit is NOT an assertion failure
        measured[name] = (flagged, rc == 1 and exc == "AssertionError", rc, exc)

# 1. the fixtures do what they were designed to do -- checked before any verdict
rec("C1 every fixture fails on AssertionError, or does not fail, exactly as designed",
    {n: measured[n][1] for n in CASES}, {n: CASES[n][1] for n in CASES})
rec("C1b and the exit code and exception class of each, recorded rather than inferred",
    {n: (measured[n][2], measured[n][3]) for n in CASES},
    {n: ((1, "AssertionError") if CASES[n][1] else (0, "(none)")) for n in CASES})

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
    measured["control_direct_mutation"][:2], (False, True))

# 5. a blunt repair would cost a correct flag, so the bound is worth stating
rec("C5 a closure that only READS leaves the flag correct",
    measured["closure_read_only"][:2], (True, False))

bad = [n for n, ok in CHECKS if not ok]
print(f"\nFALSE_PROOFS {len(inverted)} OF {len(CASES)}")
print(f"CLAUDE_REV_363_CLOSURE_CAPTURE: {len(CHECKS)-len(bad)} of {len(CHECKS)} checks passed")
if bad:
    print("FAILED: " + "; ".join(bad))
    sys.exit(1)
sys.exit(0)
