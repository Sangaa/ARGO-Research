#!/usr/bin/env python3
"""Does tools/handler_fallthrough.py separate the pre-`try` reset from the
defect it is a repair for?

The sweep's own docstring lists what is NOT flagged, "because each is a correct
way to write it", and names one repair: "a handler that binds the name itself
(the `tree = None` repair)".  There is a second correct way to write it, and it
is the one the repair proposed on
`claude/portability-b-parse-state-20261217` uses: bind the name BEFORE the
`try`, inside the loop body, so every iteration rebinds it to the sentinel the
later guard tests.

The distinguishing variable is not whether an earlier binding EXISTS -- that is
what the sweep asks -- but whether it is RE-EXECUTED before each `try`.  Six
fixtures vary exactly that and nothing else.

A verdict needs something to have been read: a missing or unreadable subject,
or a positive fixture the sweep does not flag, is UNVERIFIED exit 2, never PASS.

Usage:  claude_rev_handler_fallthrough_pretry_arms.py <path/to/handler_fallthrough.py>
"""
import os, pathlib, re, shutil, subprocess, sys, tempfile

LOOP_UNSAFE = '''import ast
for p in ["a", "b"]:
    try:
        tree = ast.parse(p)
    except SyntaxError:
        pass
    if tree is not None:
        print(tree)
'''
LOOP_PRETRY_INSIDE = '''import ast
for p in ["a", "b"]:
    tree = None
    try:
        tree = ast.parse(p)
    except SyntaxError:
        pass
    if tree is not None:
        print(tree)
'''
LOOP_PRETRY_OUTSIDE = '''import ast
tree = None
for p in ["a", "b"]:
    try:
        tree = ast.parse(p)
    except SyntaxError:
        pass
    if tree is not None:
        print(tree)
'''
LOOP_HANDLER_BINDS = '''import ast
for p in ["a", "b"]:
    try:
        tree = ast.parse(p)
    except SyntaxError:
        tree = None
    if tree is not None:
        print(tree)
'''
FUNC_UNSAFE = '''import ast
def go(p):
    try:
        tree = ast.parse(p)
    except SyntaxError:
        pass
    if tree is not None:
        print(tree)
'''
FUNC_PRETRY = '''import ast
def go(p):
    tree = None
    try:
        tree = ast.parse(p)
    except SyntaxError:
        pass
    if tree is not None:
        print(tree)
'''

# name -> (source, should_be_flagged, why)
FIX = {
 "loop_unsafe":          (LOOP_UNSAFE,         True,
   "no binding anywhere: the shape that shipped"),
 "loop_pretry_outside":  (LOOP_PRETRY_OUTSIDE, True,
   "bound ONCE outside the loop, so iteration 2 reads iteration 1's AST"),
 "func_unsafe":          (FUNC_UNSAFE,         True,
   "no binding anywhere, no loop"),
 "loop_pretry_inside":   (LOOP_PRETRY_INSIDE,  False,
   "rebound to the sentinel on EVERY iteration before the try -- correct"),
 "func_pretry":          (FUNC_PRETRY,         False,
   "rebound to the sentinel before the try -- correct"),
 "loop_handler_binds":   (LOOP_HANDLER_BINDS,  False,
   "the repair the sweep's docstring already names -- correct"),
}

# The sweep's own exit codes, read from it rather than assumed: 0 when it
# matched nothing, 1 when it flagged something, 2 when it refuses (no argument,
# a path that is not there). Anything else, including a traceback, means it did
# not run, and an absent `F1`/`F2`/`F3` line would then be read as "clean" --
# the exact defect (B) of claude_rev_certificate_portability.py refuses, which
# flagged THIS file at main 00ff9f12bc0e on the first run of the arm repaired
# in the same cycle. A failed command must never be scored as data.
RAN = {0, 1}

class SweepDidNotRun(Exception):
    pass

def sweep(tool, src):
    d = tempfile.mkdtemp(prefix="hf_arm_")
    try:
        p = pathlib.Path(d, "subject.py"); p.write_text(src, encoding="utf-8")
        r = subprocess.run([sys.executable, "-I", str(tool), str(p)],
                           capture_output=True, text=True)
        if r.returncode not in RAN:
            raise SweepDidNotRun(
                f"exit {r.returncode} (expected one of {sorted(RAN)}): "
                f"{(r.stderr or r.stdout).strip().splitlines()[-1:] or ['no output']}")
        # Status alone is not enough: a process can exit 0 having printed
        # nothing. Require the sweep's own completion line, so "no F-line"
        # means "it looked and found none", never "it never looked".
        if not re.search(r"^RESULT=", r.stdout, re.M):
            raise SweepDidNotRun(
                f"exit {r.returncode} but no RESULT= line, so nothing was read")
        m = re.search(r"^(F[123])\s", r.stdout, re.M)
        return (m.group(1) if m else None), r
    finally:
        shutil.rmtree(d, ignore_errors=True)

def main():
    if len(sys.argv) != 2:
        print("UNVERIFIED: usage: ... <path/to/handler_fallthrough.py>"); sys.exit(2)
    tool = sys.argv[1]
    if not os.path.isfile(tool):
        print(f"UNVERIFIED: subject absent at {tool}"); sys.exit(2)
    print(f"subject: {os.path.basename(tool)}")
    print()

    try:
        cls, r = sweep(tool, LOOP_UNSAFE)
    except SweepDidNotRun as e:
        print(f"UNVERIFIED: the subject did not run: {e}"); sys.exit(2)
    if cls is None:
        print("UNVERIFIED: the positive fixture (the shape that shipped) was not "
              "flagged; every 'not flagged' arm below would be vacuous.")
        print(r.stdout[-400:]); sys.exit(2)
    print(f"positive control: the shape that shipped IS flagged ({cls}).")
    print()

    hdr = f"{'fixture':<22}{'flagged as':<13}{'should be':<12}{'arm'}"
    print(hdr); print("-" * len(hdr))
    ok = {}
    try:
        for name, (src, want, _why) in FIX.items():
            cls, _ = sweep(tool, src)
            ok[name] = (cls is not None) == want
            print(f"{name:<22}{str(cls or '-'):<13}"
                  f"{('flag' if want else 'clean'):<12}{'PASS' if ok[name] else 'FAIL'}")
    except SweepDidNotRun as e:
        print(f"UNVERIFIED: the subject did not run: {e}"); sys.exit(2)
    print()
    for name, (_s, _w, why) in FIX.items():
        print(f"  {name:<22} {why}")
    print()

    # The finding, stated as the one variable that separates the two.
    try:
        inside, _ = sweep(tool, LOOP_PRETRY_INSIDE)
        outside, _ = sweep(tool, LOOP_PRETRY_OUTSIDE)
        unsafe, _  = sweep(tool, LOOP_UNSAFE)
    except SweepDidNotRun as e:
        print(f"UNVERIFIED: the subject did not run: {e}"); sys.exit(2)
    print("one-variable comparison -- WHERE the pre-try binding sits, nothing else:")
    print(f"  bound outside the loop (a real defect) : {outside}")
    print(f"  bound inside  the loop (correct)       : {inside}")
    print(f"  not bound at all      (a real defect)  : {unsafe}")
    separates = (inside is None) and (outside is not None)
    print(f"  separates the correct shape from the defect: {separates}")
    print()
    print(f"ARMS={'PASS' if all(ok.values()) else 'FAIL'} "
          f"({sum(ok.values())} of {len(ok)})")
    print(f"PRETRY_RESET_SEPARATED={'YES' if separates else 'NO'}")
    sys.exit(0 if all(ok.values()) else 1)

main()
