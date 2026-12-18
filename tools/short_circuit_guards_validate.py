#!/usr/bin/env python3
"""Validator for short_circuit_guards.py.

It exists because a gate step that cannot fail is the defect this family was written to
find. Every case below states the exit code it requires AND what must appear in the
output; a case that merely exits non-zero is not accepted as evidence the right thing
fired. Two cases are deliberate-failure controls: they assert the checker does NOT flag
something, so that a checker which flagged everything would turn this validator red.

exit 0  every case behaved as required
exit 1  some case did not
exit 2  UNVERIFIED -- the checker could not be located or no case ran
"""
import os, subprocess, sys, tempfile, textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(HERE, "short_circuit_guards.py")

# name -> (file body, expected exit, substrings required, substrings forbidden)
CASES = {
 "always short-circuited guard is flagged": (
    """
    t={}
    for k in range(5):
        assert k not in t or t[k]==k      # right operand never evaluated
        t[k]=k
    print('done')
    """, 1, ["NEVER COMPARED", "SHORT_CIRCUIT_GUARDS=FAIL", "ran 5x"], []),

 "guard that does reach its last operand is clean": (
    """
    t={}
    for k in [1,1,2,2]:
        assert k not in t or t[k]==k      # second pass of each key compares
        t[k]=k
    print('done')
    """, 0, ["SHORT_CIRCUIT_GUARDS=CLEAN", "last operand reached 2x"], ["NEVER COMPARED"]),

 "a file with no or-guard is UNVERIFIED, never a pass": (
    """
    assert 1+1==2
    print('done')
    """, 2, ["UNVERIFIED", "no `assert A or B` guard"], ["CLEAN", "FAIL"]),

 "a file that will not parse is not measured, and not a pass": (
    """
    def broken(:
    """, 2, ["NOT MEASURED", "will not parse", "UNVERIFIED"], ["CLEAN"]),

 "a file that raises before any guard runs is not a pass": (
    """
    raise RuntimeError('boom')
    t={}
    assert 1 not in t or t[1]==1
    """, 2, ["NOT MEASURED", "UNVERIFIED"], ["CLEAN"]),

 "a guard whose operands are all false crashes the file and is not a pass": (
    """
    t={1:9}
    assert 1 not in t or t[1]==5
    print('unreachable')
    """, 2, ["NOT MEASURED", "UNVERIFIED"], ["CLEAN"]),

 "three-operand chain: flagged only when the LAST operand is never reached": (
    """
    t={}
    for k in range(4):
        assert k not in t or k<0 or t[k]==k
        t[k]=k
    print('done')
    """, 1, ["NEVER COMPARED", "ran 4x"], []),

 "CONTROL: a plain two-operand guard that always reaches operand 2 must NOT be flagged": (
    """
    for k in range(3):
        assert False or k>=0            # operand 1 always false, operand 2 always reached
    print('done')
    """, 0, ["CLEAN", "last operand reached 3x"], ["NEVER COMPARED", "FAIL"]),

 "CONTROL: a guard inside a function never called must not be reported as clean": (
    """
    def never():
        t={}
        assert 1 not in t or t[1]==1
    print('done')
    """, 2, ["UNVERIFIED", "never reached at run time"], ["CLEAN", "FAIL"]),
}

def run(args):
    p = subprocess.run([sys.executable, "-I", TOOL] + args,
                       capture_output=True, text=True, timeout=300)
    return p.returncode, p.stdout + p.stderr


def _every_declared_case_ran(executed_keys) -> int:
    """Compare the case keys WRITTEN in this file with the keys that actually RAN.

    Relayed to the house on 2026-12-16, from a replay tool that accepted a run
    because every test it found had passed while whole required tests were
    missing: the success of every test that RAN is not evidence that every
    required test ran. This validator had the same shape -- its cases live in a
    dict, a duplicate key drops one in silence, and the ratio it prints is
    counted from the rows that survived, so it read N/N and looked complete. A
    duplicate key was found dropping a declared case in this very file earlier
    the same day while the report said 28/28.

    Two corrections, both reported against the first version of this guard the
    same day and both reproduced before repair:

    COUNT IS NOT IDENTITY. The first version compared how MANY cases were
    written with how many ran. If A and B are required and A and C run, the
    count is 2 of 2 and B is gone. It now compares the keys themselves.

    A SHARED NAME ACROSS TWO DICTS IS NOT A DUPLICATE. The first version pooled
    the keys of every case dict before counting, so one name appearing in two
    independent dicts was reported as a dropped case when nothing was lost.
    Measured: giving CASES and UNVERIFIED_CASES one name in common produced a
    FAIL naming a case that had in fact run. Duplicates are now counted inside
    each dict, where a collision actually destroys something.

    Reads its own source, so there is no number to keep in step by hand.
    Returns the number of declared cases that did not run, 0 when none.
    """
    import ast as _ast, collections as _c, pathlib as _p
    src = _p.Path(__file__).read_text(encoding="utf-8")
    dropped, written = [], set()
    for node in _ast.walk(_ast.parse(src)):
        if isinstance(node, _ast.Assign) and any(
                isinstance(t, _ast.Name) and "CASE" in t.id.upper()
                for t in node.targets) and isinstance(node.value, _ast.Dict):
            keys = [k.value for k in node.value.keys
                    if isinstance(k, _ast.Constant)]
            dropped += [k for k, c in _c.Counter(keys).items() if c > 1]
            written |= set(keys)
    missing = sorted(written - set(executed_keys))
    if dropped:
        print("  FAIL declared case(s) dropped by a duplicate key: %s"
              % ", ".join(sorted(set(dropped))))
    if missing:
        print("  FAIL declared case(s) that never ran: %s" % ", ".join(missing))
    return len(set(dropped)) + len(missing)

def main():
    if not os.path.isfile(TOOL):
        print(f"UNVERIFIED: checker not found beside this validator at {TOOL}"); return 2
    rows = []
    ran = []   # the keys this run actually exercised, not the dict's keys
    with tempfile.TemporaryDirectory() as d:
        for i, (name, (body, want_rc, need, forbid)) in enumerate(CASES.items()):
            ran.append(name)
            p = os.path.join(d, f"case{i}.py")
            open(p, "w").write(textwrap.dedent(body).lstrip())
            rc, out = run([p])
            miss = [s for s in need if s not in out]
            got  = [s for s in forbid if s in out]
            ok = (rc == want_rc) and not miss and not got
            why = []
            if rc != want_rc: why.append(f"exit {rc} != {want_rc}")
            if miss: why.append(f"missing {miss}")
            if got:  why.append(f"must not say {got}")
            rows.append((name, ok, "; ".join(why)))
        # argument handling: no .py path at all must be UNVERIFIED, not clean
        rc, out = run([os.path.join(d, "notpython.txt")])
        rows.append(("no .py path given is UNVERIFIED",
                     rc == 2 and "UNVERIFIED" in out, f"exit {rc}"))
        # a clean file and a blind file together must still FAIL
        a = os.path.join(d, "mix_ok.py"); b = os.path.join(d, "mix_blind.py")
        open(a, "w").write("t={}\nfor k in [1,1]:\n    assert k not in t or t[k]==k\n    t[k]=k\n")
        open(b, "w").write("t={}\nfor k in range(3):\n    assert k not in t or t[k]==k\n    t[k]=k\n")
        rc, out = run([a, b])
        rows.append(("one blind guard among clean ones still FAILs",
                     rc == 1 and "SHORT_CIRCUIT_GUARDS=FAIL (1)" in out, f"exit {rc}"))

    if not rows:
        print("UNVERIFIED: no case ran"); return 2
    for name, ok, why in rows:
        print(f"  [{'ok' if ok else 'FAIL'}] {name}" + (f"  -- {why}" if not ok else ""))
    bad = [r for r in rows if not r[1]]
    # Same shape, same guard: CASES is a dict, a duplicate key drops a declared
    # case in silence, and the ratio below is counted from the rows that ran.
    unrun = _every_declared_case_ran(ran)
    if unrun:
        bad = bad + [("%d declared case(s) did not run" % unrun, False, "")]
    print(f"\n{len(rows)-len(bad)}/{len(rows)} cases behaved as required; "
          f"discriminating: {bool(rows) and not bad}")
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main())
