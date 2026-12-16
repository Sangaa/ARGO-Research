#!/usr/bin/env python3
"""Validator for loop_bound_tautology.py.

This exists because a gate step that cannot fail is the defect the tool was
written to find, and a tool is no exception to its own rule. Every control is
driven through the real tool as a subprocess and judged on its EXIT CODE and the
class it names -- not on whether it printed something.

Positive controls must FLAG the named class. Negative controls must stay CLEAN.
UNVERIFIED controls must exit 2: nothing scanned, a file that will not parse, and
a named root that contributed nothing are never a pass.

Load-bearing by construction: delete L1 detection and P1/P2 go red; delete L2
detection and P3-P6 go red; make the tool flag everything and N1-N6 go red; make
UNVERIFIED return 0 and U1-U3 go red.

    python3 -I loop_bound_tautology_validate.py [path/to/loop_bound_tautology.py]

Exit 0 iff every control holds.
"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "loop_bound_tautology.py")

# (name, source, expect_exit, expect_class_or_None)
POSITIVE = [
    ("P1 mirrored conjuncts under a literal range",
     "def f():\n"
     "    for r in range(1, 10):\n"
     "        assert r > 0 and 0 < r\n", 1, "L1"),
    ("P2 the same comparison written twice",
     "def f(x, y):\n"
     "    for i in range(1, 3):\n"
     "        assert x == y and x == y\n", 1, "L1"),
    ("P3 bare tautology over a literal range",
     "def f():\n"
     "    for i in range(1, 5):\n"
     "        assert i > 0\n", 1, "L2"),
    ("P4 tautology after arithmetic",
     "def f():\n"
     "    for i in range(3, 9):\n"
     "        assert 2 * i - 1 >= 5\n", 1, "L2"),
    ("P5 compound boolean tautology (the shape the first version could not decide)",
     "def f():\n"
     "    for i in range(1, 4):\n"
     "        assert i > 0 and i < 10\n", 1, "L2"),
    ("P6 chained comparison tautology",
     "def f():\n"
     "    for i in range(2, 5):\n"
     "        assert 0 < i < 100\n", 1, "L2"),
    ("P7 nested ranges, tautology only jointly",
     "def f():\n"
     "    for i in range(1, 4):\n"
     "        for j in range(1, 4):\n"
     "            assert i + j > 1\n", 1, "L2"),
    ("P8 tautology inside an assert-style helper call",
     "def f():\n"
     "    for i in range(1, 4):\n"
     "        require(i > 0, 'label')\n", 1, "L2"),
    # P9/P10 exist because reverting dependent-range evaluation left every other
    # control green: the repair that gives L2 its only reach on real code was
    # itself unguarded. A range whose bound is an outer loop variable is the
    # shape real probes actually write.
    ("P9 inner range bound depends on an outer loop variable",
     "def f():\n"
     "    for a in range(1, 5):\n"
     "        for y in range(a + 1):\n"
     "            assert a - y + 1 > a - y\n", 1, "L2"),
    ("P10 three nested loops, innermost bound dependent",
     "def f():\n"
     "    for a in range(1, 4):\n"
     "        for y in range(a + 1):\n"
     "            for r in range(1, 4):\n"
     "                assert a - y + r > a - y\n", 1, "L2"),
]

NEGATIVE = [
    ("N1 genuinely failable over its range",
     "def f():\n"
     "    for i in range(-3, 5):\n"
     "        assert i > 0\n"),
    ("N2 free variable, not decidable, must not be flagged",
     "def f(k):\n"
     "    for i in range(1, 5):\n"
     "        assert i > k\n"),
    ("N3 opaque call, outside the fragment",
     "def f(g):\n"
     "    for i in range(1, 5):\n"
     "        assert g(i) > 0\n"),
    ("N4 label-first helper: args[0] is a string, not a condition",
     "def f(x):\n"
     "    for i in range(1, 5):\n"
     "        check('a label', x > i)\n"),
    ("N5 two genuinely different propositions",
     "def f(x, y, z):\n"
     "    for i in range(1, 3):\n"
     "        assert x > y and y > z\n"),
    ("N6 range bound is a variable, loop untracked",
     "def f(n):\n"
     "    for i in range(n):\n"
     "        assert i >= 0\n"),
    ("N7 equality that can fail over the range",
     "def f():\n"
     "    for i in range(0, 5):\n"
     "        assert i == 3\n"),
    ("N8 no loop at all",
     "def f(x):\n"
     "    assert x > 0\n"),
    ("N9 dependent range where the condition can still fail",
     "def f():\n"
     "    for a in range(1, 5):\n"
     "        for y in range(a + 1):\n"
     "            assert a - y > 0\n"),
    # N10 pins a documented CONSERVATISM, not a soundness guard: when some outer
    # value leaves the inner loop empty, the tool declines to decide. Removing
    # that branch costs a flag and cannot add a false one, so this control exists
    # to pin the stated behaviour, not to prop up a guard soundness depends on.
    ("N10 an inner loop empty for some outer value is not decided",
     "def f():\n"
     "    for a in range(0, 3):\n"
     "        for y in range(a):\n"
     "            assert y < a\n"),
]


def run(args):
    p = subprocess.run([sys.executable, "-I", TOOL] + args,
                       capture_output=True, text=True, timeout=300)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def write(tmp, name, src):
    d = os.path.join(tmp, name.split()[0])
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, "case.py")
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(src)
    return p


def main():
    if not os.path.isfile(TOOL):
        print(f"UNVERIFIED: tool not found at {TOOL}")
        return 2
    results = []
    with tempfile.TemporaryDirectory() as tmp:
        for name, src, want_rc, want_cls in POSITIVE:
            p = write(tmp, name, src)
            rc, out = run([p])
            # The summary verdict is asserted as well as the detail lines. Found
            # 2026-12-16 by mutation before merge: changing the tool's printed
            # RESULT=FLAGGED to RESULT=CLEAN left this validator green, because
            # the positive cases read only the class lines and the exit code. A
            # tool that flags items, exits 1 and prints CLEAN is exactly the
            # defect this suite exists to find.
            ok = (rc == want_rc) and (want_cls is not None) and \
                 any(l.startswith(want_cls + "  ") for l in out.splitlines()) and \
                 ("RESULT=FLAGGED" in out)
            results.append((ok, f"{name} -> expect exit {want_rc}, a {want_cls} "
                                f"line and RESULT=FLAGGED; got exit {rc}"))
        for name, src in NEGATIVE:
            p = write(tmp, name, src)
            rc, out = run([p])
            ok = (rc == 0) and ("RESULT=CLEAN" in out)
            results.append((ok, f"{name} -> expect exit 0 CLEAN; got exit {rc}"))

        # UNVERIFIED controls
        empty = os.path.join(tmp, "empty_root")
        os.makedirs(empty, exist_ok=True)
        rc, out = run([empty])
        results.append(((rc == 2 and "UNVERIFIED" in out),
                        f"U1 root with no .py file -> expect exit 2 UNVERIFIED; got {rc}"))

        badd = os.path.join(tmp, "unparseable")
        os.makedirs(badd, exist_ok=True)
        with open(os.path.join(badd, "broken.py"), "w", encoding="utf-8") as fh:
            fh.write("def f(:\n    pass\n")
        rc, out = run([badd])
        results.append(((rc == 2 and "would not parse" in out),
                        f"U2 file that will not parse -> expect exit 2 UNVERIFIED; got {rc}"))

        rc, out = run([])
        results.append(((rc == 2 and "UNVERIFIED" in out),
                        f"U3 no root given -> expect exit 2 UNVERIFIED; got {rc}"))

        undec = os.path.join(tmp, "undecided")
        os.makedirs(undec, exist_ok=True)
        with open(os.path.join(undec, "case.py"), "w", encoding="utf-8") as fh:
            fh.write("def f(k):\n    for i in range(1, 5):\n        assert i > k\n")
        rc, out = run([undec])
        results.append(((rc == 0 and "NOT-DECIDED" in out and
                         "NOT-DECIDED sites are not a pass" in out),
                        f"U4 an undecided site is reported as such, and the clean "
                        f"line says so; got exit {rc}"))

    bad = [m for ok, m in results if not ok]
    for ok, m in results:
        print(("[ok]   " if ok else "[FAIL] ") + m)
    print(f"\n{len(results) - len(bad)} ok / {len(bad)} FAIL "
          f"({len(POSITIVE)} positive, {len(NEGATIVE)} negative, 4 unverified controls)")
    if bad:
        print("VALIDATOR=FAILED")
        return 1
    print("VALIDATOR=PASS -- every control holds, so each class the tool claims is "
          "load-bearing and each refusal to decide is reported as a refusal.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
