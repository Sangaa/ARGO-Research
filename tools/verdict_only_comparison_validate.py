#!/usr/bin/env python3
"""Controls for verdict_only_comparison.py.

A gate step that cannot fail is the defect this directory exists to find, so the
detector gets the same treatment it applies. Every arm states what it expects
before the run and the exit status is non-zero if any arm disagrees.

Thirteen arms:

  A1 the field instance -- the real part8_bracket in
     pascal-singmaster/tools/singmaster_r14_series.py -- must be FLAGGED (exit 1).
     Skipped with a named reason, not silently, if that file is not under the
     given root.
  A2 the same function with the comparison folded into the verdict must be CLEAN.
  A3 a function that returns nothing is a printer, not a verdict: CLEAN.
  A4 a comparison printed AND asserted elsewhere in the same function: CLEAN.
     This is condition 2 of the detector's rule.
  A5 no root at all -> UNVERIFIED, exit 2.
  A6 a root that does not exist -> UNVERIFIED, exit 2.
  A7 a directory with no *.py -> UNVERIFIED, exit 2.
  A8 a file that will not parse -> UNVERIFIED, exit 2, naming the file.
  A10 a comparison that renders the returned verdict (`status == 0`): CLEAN.
  A11 a comparison that is a comprehension's `if` clause inside output: CLEAN.
  A9/A12/A13 MUST-FAIL ARMS. With condition 2, the verdict-rendering exclusion
     and the comprehension-filter exclusion each removed in turn from a copy of
     the detector, the fixture that exclusion exists for must become FLAGGED. An
     exclusion no arm can break is pinning nothing, and a validator that lets one
     through is not a guard.

Usage: verdict_only_comparison_validate.py [<repo root>]
Exit 0 all arms pass, 1 an arm disagrees, 2 the controls could not be built.
"""
import pathlib
import re
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
DETECTOR = HERE / "verdict_only_comparison.py"

F_FLAGGED = """
def part8_like(tmax=6):
    ok = True
    for t in range(2, tmax):
        nb = 2 * t
        ok &= t > 0
        print(f"  {t} {('yes' if nb <= 1200 else 'no')}")
    return ok
"""

F_REPAIRED = """
def part8_like(tmax=6):
    ok = True
    for t in range(2, tmax):
        nb = 2 * t
        within = nb <= 1200
        ok &= within
        print(f"  {t} {('yes' if within else 'no')}")
    return ok
"""

F_PRINTER = """
def just_prints(tmax=6):
    for t in range(2, tmax):
        nb = 2 * t
        print(f"  {t} {('yes' if nb <= 1200 else 'no')}")
"""

F_RENDERS_VERDICT = """
def renders_verdict(n=3):
    status = 1 if n else 0
    print(f"  VERDICT: {'PASS' if status == 0 else 'FAIL'}")
    return status
"""

F_COMPREHENSION_FILTER = """
def comprehension_filter(res=None):
    out = []
    res = res or {'A': 'APPLIED', 'B': 'UNKNOWN'}
    out.append(1)
    print('losers: %r' % [k for k, v in res.items() if v != 'APPLIED'])
    return out
"""

F_ALSO_ASSERTED = """
def prints_and_asserts(tmax=6):
    ok = True
    for t in range(2, tmax):
        nb = 2 * t
        print(f"  {t} {('yes' if nb <= 1200 else 'no')}")
        if not (nb <= 1200):
            ok = False
    return ok
"""

RESULTS = []


def run(args, cwd=None, detector=None):
    cmd = [sys.executable, "-I", str(detector or DETECTOR)] + list(args)
    p = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd)
    return p.returncode, p.stdout + p.stderr


def arm(name, expect_rc, got_rc, out, extra_ok=True, detail=""):
    ok = (got_rc == expect_rc) and extra_ok
    RESULTS.append((name, ok))
    print(f"ARM {name}: rc {got_rc} expected {expect_rc}"
          f"{'' if extra_ok else ' (content check failed)'} -> "
          f"{'PASS' if ok else 'FAIL'}" + (f"  [{detail}]" if detail else ""))
    if not ok:
        for line in out.strip().splitlines()[:6]:
            print(f"      | {line}")
    return ok


def main(argv):
    if not DETECTOR.is_file():
        print(f"UNVERIFIED: detector not found beside this file at {DETECTOR}")
        return 2

    root = pathlib.Path(argv[1]) if len(argv) > 1 else pathlib.Path(".")
    field = root / "pascal-singmaster" / "tools" / "singmaster_r14_series.py"

    with tempfile.TemporaryDirectory() as td:
        d = pathlib.Path(td)
        (d / "flagged.py").write_text(F_FLAGGED)
        (d / "repaired.py").write_text(F_REPAIRED)
        (d / "printer.py").write_text(F_PRINTER)
        (d / "asserted.py").write_text(F_ALSO_ASSERTED)
        (d / "renders.py").write_text(F_RENDERS_VERDICT)
        (d / "filter.py").write_text(F_COMPREHENSION_FILTER)
        empty = d / "empty"
        empty.mkdir()
        bad = d / "bad"
        bad.mkdir()
        (bad / "broken.py").write_text("def broken(:\n")

        # A1 -- the field instance
        if field.is_file():
            rc, out = run([str(field)])
            hit = "part8_bracket()" in out and "nb <= 1200" in out
            arm("A1 field instance part8_bracket", 1, rc, out, hit,
                "flagged with the function named" if hit
                else "expected part8_bracket / nb <= 1200 in the output")
        else:
            RESULTS.append(("A1 field instance part8_bracket", False))
            print(f"ARM A1: SKIPPED -- {field} is not under the given root. "
                  "A skipped arm is not a passing arm; pass the repository root "
                  "as the one argument. -> FAIL")

        # A2..A4 -- the shapes that must stay clean
        rc, out = run([str(d / "repaired.py")])
        arm("A2 comparison folded into the verdict", 0, rc, out)
        rc, out = run([str(d / "printer.py")])
        arm("A3 printer with no verdict", 0, rc, out)
        rc, out = run([str(d / "asserted.py")])
        arm("A4 printed and also asserted", 0, rc, out)

        # the synthetic positive, so A2-A4 are not clean for want of a detector
        rc, out = run([str(d / "flagged.py")])
        arm("A0 synthetic positive", 1, rc, out,
            "part8_like()" in out, "the fixtures are discriminated")

        # A5..A8 -- the refusals
        rc, out = run([])
        arm("A5 no root", 2, rc, out, "UNVERIFIED" in out)
        rc, out = run([str(d / "no_such_path")])
        arm("A6 missing root", 2, rc, out, "UNVERIFIED" in out)
        rc, out = run([str(empty)])
        arm("A7 directory with no *.py", 2, rc, out, "UNVERIFIED" in out)
        rc, out = run([str(bad)])
        arm("A8 unparseable file", 2, rc, out,
            "UNVERIFIED" in out and "broken.py" in out,
            "the unparseable path is named")

        rc, out = run([str(d / "renders.py")])
        arm("A10 comparison renders the returned verdict", 0, rc, out)
        rc, out = run([str(d / "filter.py")])
        arm("A11 comprehension filter inside output", 0, rc, out)

        # A9/A12/A13 -- MUST FAIL: each exclusion removed in turn
        src = DETECTOR.read_text()
        anchor = "        if src in outside:\n            continue\n"
        if src.count(anchor) != 1:
            print("ARM A9: UNVERIFIED -- condition 2's anchor is not unique in "
                  "the detector, so the must-fail arm could not be built. "
                  "A control that cannot be built is not a passing control.")
            RESULTS.append(("A9 condition 2 is load-bearing", False))
        else:
            mut = d / "detector_no_cond2.py"
            mut.write_text(src.replace(anchor, "        if False:\n            continue\n"))
            rc, out = run([str(d / "asserted.py")], detector=mut)
            arm("A9 condition 2 is load-bearing (must-fail)", 1, rc, out,
                "prints_and_asserts()" in out,
                "without condition 2 the asserted fixture is flagged")

        for label, anchor, fixture, want_fn in (
            ("A12 the verdict-rendering exclusion is load-bearing (must-fail)",
             "        if _names_in(c) & verdicts:\n", "renders.py",
             "renders_verdict()"),
            ("A13 the comprehension-filter exclusion is load-bearing (must-fail)",
             "        if _is_display_filter(c):\n", "filter.py",
             "comprehension_filter()"),
        ):
            if src.count(anchor) != 1:
                print(f"ARM {label}: UNVERIFIED -- anchor not unique in the "
                      "detector, so the must-fail arm could not be built. A "
                      "control that cannot be built is not a passing control.")
                RESULTS.append((label, False))
                continue
            m = d / f"detector_{fixture}.py"
            m.write_text(src.replace(anchor, "        if False:\n"))
            rc, out = run([str(d / fixture)], detector=m)
            arm(label, 1, rc, out, want_fn in out,
                "without the exclusion the fixture is flagged")

    bad_arms = [n for n, ok in RESULTS if not ok]
    print()
    if bad_arms:
        print(f"FAILED ({len(bad_arms)} of {len(RESULTS)}): " + ", ".join(bad_arms))
        return 1
    print(f"ARMS PASS ({len(RESULTS)} of {len(RESULTS)})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
