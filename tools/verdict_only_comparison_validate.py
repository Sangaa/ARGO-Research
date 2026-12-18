#!/usr/bin/env python3
"""Controls for verdict_only_comparison.py.

A gate step that cannot fail is the defect this directory exists to find, so the
detector gets the same treatment it applies. Every arm states what it expects
before the run and the exit status is non-zero if any arm disagrees.

Thirty arms:

  A1 the field instance -- the real part8_bracket in
     pascal-singmaster/tools/singmaster_r14_series.py. INFORMATIONAL: flagged and
     clean both pass, because a repair of that round must not turn a gate red.
     Skipped with a named reason, not silently, if that file is not under the
     given root, and a skip is still a FAILURE.
  A2 the same function with the comparison folded into the verdict must be CLEAN.
  A3 a function that returns nothing is a printer, not a verdict: CLEAN.
  A4 a comparison printed AND asserted elsewhere in the same function: CLEAN.
     This is condition 2 of the detector's rule.
  A5 no root at all -> UNVERIFIED, exit 2.
  A6 a root that does not exist -> UNVERIFIED, exit 2.
  A7 a directory with no *.py -> UNVERIFIED, exit 2.
  A8 a file that will not parse -> UNVERIFIED, exit 2, naming the file.
  A14 a nested helper's `return` must not suppress the enclosing function's
      printed comparison, and A16 breaks the own-scope restriction to prove it.
  A26 an UNUSED nested printer is not the enclosing function's output; A29
      restores R04's whole-function candidate walk to prove the pruning holds.
  A27 a walrus whose value an intervening call DISCARDS does not excuse the hit.
  A28 an EAGER list comprehension that computes the verdict IS an assertion --
      the regression R04 introduced by pruning all four comprehension kinds.
  A21 an UNUSED generator expression holding the same comparison must not
      suppress the printed one; A24 restores the leak to prove the pruning holds.
  A22 a comprehension-local name that shadows the verdict name must not trigger
      the verdict-rendering exclusion; A25 restores bare-identifier matching.
  A23 a comparison `ast.parse` accepts but `ast.unparse` cannot render ->
      UNVERIFIED, exit 2, never a silent drop.
  A17 a walrus inside the print that binds the verdict (`print(ok := n <= 1200)`
      with `return ok`): CLEAN -- the comparison decides the verdict.
  A18 an UNUSED lambda holding the same comparison must not suppress the printed
      one; A20 restores the lambda exemption to prove the pruning is load-bearing.
  A15 a subtree that cannot be enumerated -> UNVERIFIED, exit 2. Exercisable only
      where mode 000 actually excludes the caller; run as root it is reported
      NOT EXERCISED and is not counted as a pass.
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
import ast
import os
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

F_NESTED_HELPER = """
def outer_with_helper(tmax=6):
    ok = True
    for t in range(2, tmax):
        nb = 2 * t
        ok &= t > 0
        print(f"  {t} {('yes' if nb <= 1200 else 'no')}")

    def unused_helper():
        nb = 1
        return nb

    return ok
"""

F_UNUSED_PRINTER = """
def outer_printer(n=5):
    ok = True
    def unused_helper():
        print(n <= 1200)
    return ok
"""

F_WALRUS_DISCARD = """
def walrus_discard(n=5):
    print(ok := (print(n <= 1200) or True))
    return ok
"""

F_EAGER_COMP = """
def eager(values=(1, 2)):
    ok = all([n <= 1200 for n in values])
    for n in values:
        print(f"  {('yes' if n <= 1200 else 'no')}")
    return ok
"""

F_GENEXP_LEAK = """
def genexp_leak(n=5):
    ok = True
    unused = (n <= 1200 for _ in [0])
    print(f"  {('yes' if n <= 1200 else 'no')}")
    return ok
"""

F_SHADOWED_VERDICT = """
def shadowed(values=(1, 2)):
    ok = True
    print([ok <= 1200 for ok in values])
    return ok
"""

F_WALRUS_VERDICT = """
def walrus_verdict(n=5):
    print(ok := n <= 1200)
    return ok
"""

F_LAMBDA_LEAK = """
def lambda_leak(n=5):
    ok = True
    unused = lambda: n <= 1200
    print(f"  {('yes' if n <= 1200 else 'no')}")
    return ok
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
NOT_EXERCISED = []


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
        (d / "nested.py").write_text(F_NESTED_HELPER)
        (d / "walrus.py").write_text(F_WALRUS_VERDICT)
        (d / "genexp.py").write_text(F_GENEXP_LEAK)
        (d / "unusedprinter.py").write_text(F_UNUSED_PRINTER)
        (d / "walrusdiscard.py").write_text(F_WALRUS_DISCARD)
        (d / "eagercomp.py").write_text(F_EAGER_COMP)
        (d / "shadow.py").write_text(F_SHADOWED_VERDICT)
        (d / "deep.py").write_text(
            "def deep(n=1):\n    ok = True\n    print(f\"  {('yes' if "
            + " + ".join(["n"] * 400) + " <= 1200 else 'no')}\")\n    return ok\n")
        (d / "lambdaleak.py").write_text(F_LAMBDA_LEAK)
        (d / "filter.py").write_text(F_COMPREHENSION_FILTER)
        empty = d / "empty"
        empty.mkdir()
        bad = d / "bad"
        bad.mkdir()
        (bad / "broken.py").write_text("def broken(:\n")

        # A1 -- the field instance, INFORMATIONAL in both directions.
        #
        # This arm used to require the live part8_bracket to be FLAGGED. That
        # was right for a standalone validator and wrong the moment this file
        # entered a CI gate: the repair that CLAUDE_REV_R12_R16 routed to the
        # round's owner would have turned the gate RED, so the gate would have
        # punished the fix it exists to encourage. Measured before the change:
        # fold the comparison into `ok` in part8_bracket and this validator
        # exits 1 on A1 alone.
        #
        # Both states of the repository are legitimate, so both pass, and the
        # arm reports which one it saw. The discrimination this arm used to
        # carry lives in A0, a synthetic positive that no repair can silence.
        if field.is_file():
            rc, out = run([str(field)])
            hit = "part8_bracket()" in out and "nb <= 1200" in out
            if rc == 1 and hit:
                arm("A1 field instance part8_bracket still carries the defect",
                    1, rc, out, True, "flagged with the function named")
            elif rc == 0:
                RESULTS.append(("A1 field instance part8_bracket", True))
                print("ARM A1: the field instance is CLEAN -- part8_bracket "
                      "appears repaired since this validator was written. "
                      "Recorded, not failed: A0 carries the discrimination.")
            else:
                arm("A1 field instance part8_bracket", 1, rc, out, hit,
                    "neither flagged-with-the-function nor clean; "
                    "rc and output disagree with both legitimate states")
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

        # A14 -- a nested helper must not suppress the enclosing function's hit
        rc, out = run([str(d / "nested.py")])
        arm("A14 nested helper does not suppress the outer hit", 1, rc, out,
            "outer_with_helper()" in out and "nb <= 1200" in out,
            "the outer comparison is still flagged")

        # A17/A18 -- the two leaks the first fix of A14 did not close
        rc, out = run([str(d / "walrus.py")])
        arm("A17 walrus binding the verdict inside the print", 0, rc, out)
        rc, out = run([str(d / "lambdaleak.py")])
        arm("A18 unused lambda does not suppress the printed comparison",
            1, rc, out, "lambda_leak()" in out,
            "the printed comparison is still flagged")

        # A21-A23 -- the three leaks R03's fix did not close
        rc, out = run([str(d / "genexp.py")])
        arm("A21 unused generator does not suppress the printed comparison",
            1, rc, out, "genexp_leak()" in out, "still flagged")
        rc, out = run([str(d / "shadow.py")])
        arm("A22 a comprehension-local name shadowing the verdict", 1, rc, out,
            "shadowed()" in out, "still flagged, the local is not the verdict")
        rc, out = run([str(d / "deep.py")])
        arm("A23 a comparison that cannot be rendered is UNVERIFIED", 2, rc, out,
            "UNVERIFIED" in out, "not silently dropped")

        # A26-A28 -- round four, including a regression R04 introduced itself
        rc, out = run([str(d / "unusedprinter.py")])
        arm("A26 an unused nested printer is not the outer function's output",
            0, rc, out)
        rc, out = run([str(d / "walrusdiscard.py")])
        arm("A27 a walrus whose value is discarded does not excuse the hit",
            1, rc, out, "walrus_discard()" in out, "still flagged")
        rc, out = run([str(d / "eagercomp.py")])
        arm("A28 an EAGER comprehension computing the verdict is an assertion",
            0, rc, out)

        # A15 -- an unreadable subtree is UNVERIFIED, not clean.
        # Exercisable only at a privilege that mode 000 actually excludes. Run
        # as root the fixture stays readable, so the arm is reported NOT
        # EXERCISED rather than counted as a pass it did not earn.
        sub = d / "tree" / "sub"
        sub.mkdir(parents=True)
        (d / "tree" / "visible.py").write_text("x = 1\n")
        (sub / "positive.py").write_text(F_FLAGGED)
        os.chmod(sub, 0o000)
        try:
            os.listdir(sub)
            enumerable = True
        except OSError:
            enumerable = False
        if enumerable:
            print(f"ARM A15 unreadable subtree is UNVERIFIED: NOT EXERCISED -- "
                  f"euid {os.geteuid()} enumerates a mode-000 directory, so this "
                  f"control cannot be built at this privilege level. Not counted "
                  f"as a pass. Re-run as an unprivileged user to exercise it.")
            NOT_EXERCISED.append("A15")
        else:
            rc, out = run([str(d / "tree")])
            arm("A15 unreadable subtree is UNVERIFIED", 2, rc, out,
                "UNVERIFIED" in out and "sub" in out,
                "the unenumerable directory is named")
        os.chmod(sub, 0o755)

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

        for label, anchor, fixture, want_fn, want_rc, want_present in (
            # A16 is the one arm whose mutation turns a FLAGGED fixture CLEAN
            # rather than the other way round: restoring ast.walk(fn) revives the
            # scope leak, and that leak's symptom is a false NEGATIVE. Expecting
            # rc 1 here was this validator's own error, caught by running it.
            ("A16 the own-scope restriction is load-bearing (must-fail)",
             "    scope = _own_scope(fn)\n", "nested.py",
             "outer_with_helper()", 0, False),
            ("A19 the walrus exclusion is load-bearing (must-fail)",
             "        if _assigns_verdict(c, verdicts):\n", "walrus.py",
             "walrus_verdict()", 1, True),
            ("A20 pruning lambda bodies is load-bearing (must-fail)",
             "                             ast.ClassDef, ast.Lambda)):\n",
             "lambdaleak.py", "lambda_leak()", 0, False),
            ("A24 pruning deferred generator bodies is load-bearing (must-fail)",
             "        if isinstance(node, ast.GeneratorExp) and not keep_comprehensions:\n",
             "genexp.py", "genexp_leak()", 0, False),
            ("A25 the shadowing check is load-bearing (must-fail)",
             "        if _names_in(c) & (verdicts - _bound_by_enclosing_scope(c)):\n",
             "shadow.py", "shadowed()", 0, False),
            ("A29 pruning deferred defs from candidates is load-bearing (must-fail)",
             "    candidate_scope = _own_scope(fn, keep_comprehensions=True)\n",
             "unusedprinter.py", "outer_printer()", 1, True),
            ("A12 the verdict-rendering exclusion is load-bearing (must-fail)",
             "        if _names_in(c) & (verdicts - _bound_by_enclosing_scope(c)):\n",
             "renders.py",
             "renders_verdict()", 1, True),
            ("A13 the comprehension-filter exclusion is load-bearing (must-fail)",
             "        if _is_display_filter(c):\n", "filter.py",
             "comprehension_filter()", 1, True),
        ):
            if src.count(anchor) != 1:
                print(f"ARM {label}: UNVERIFIED -- anchor not unique in the "
                      "detector, so the must-fail arm could not be built. A "
                      "control that cannot be built is not a passing control.")
                RESULTS.append((label, False))
                continue
            m = d / f"detector_{label.split()[0]}.py"
            if anchor.startswith("    scope = _own_scope(fn)"):
                m.write_text(src.replace(
                    anchor, "    scope = list(ast.walk(fn))\n"))
            elif label.startswith("A29"):
                # restore R04's whole-function candidate walk
                m.write_text(src.replace(
                    anchor, "    candidate_scope = list(ast.walk(fn))\n"))
            elif anchor.startswith("        if isinstance(node, ast.GeneratorExp)"):
                # restore the leak: stop pruning deferred comprehension bodies
                m.write_text(src.replace(anchor, "        if False:\n"))
            elif label.startswith("A25"):
                # restore bare-identifier matching, which conflated the bindings
                m.write_text(src.replace(
                    anchor, "        if _names_in(c) & verdicts:\n"))
            elif "ast.Lambda" in anchor:
                # restore the lambda exemption the first fix wrongly kept
                m.write_text(src.replace(
                    anchor, "                             ast.ClassDef)):\n"))
            else:
                m.write_text(src.replace(anchor, "        if False:\n"))
            # A mutant that does not PARSE is not a control: it would fail for
            # the wrong reason, and on an arm expecting failure it would pass for
            # the wrong reason. A25's first mutation was exactly that.
            try:
                ast.parse(m.read_text())
            except SyntaxError as e:
                print(f"ARM {label}: UNVERIFIED -- the mutant does not parse "
                      f"({e}), so this control was not built. A control that "
                      "cannot be built is not a passing control.")
                RESULTS.append((label, False))
                continue
            rc, out = run([str(d / fixture)], detector=m)
            arm(label, want_rc, rc, out, (want_fn in out) is want_present,
                "without it the fixture is flagged" if want_present
                else "without it the flagged fixture goes silently clean")

    bad_arms = [n for n, ok in RESULTS if not ok]
    print()
    if bad_arms:
        print(f"FAILED ({len(bad_arms)} of {len(RESULTS)}): " + ", ".join(bad_arms))
        return 1
    tail = (f"; {len(NOT_EXERCISED)} NOT EXERCISED at this privilege level: "
            + ", ".join(NOT_EXERCISED)) if NOT_EXERCISED else ""
    print(f"ARMS PASS ({len(RESULTS)} of {len(RESULTS)} exercised{tail})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
