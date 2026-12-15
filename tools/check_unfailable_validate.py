#!/usr/bin/env python3
"""The unfailable-assertion detector must itself be able to report FLAGGED.

WHY THIS EXISTS, and why it is not optional. `tools/unfailable_assertions.py`
is a gate step. A gate step that cannot fail is the exact defect it was written
to find, so running it proves nothing unless something proves it still bites.
This mirrors `check_probes_can_fail_validate.py`, which exists for the same
reason one layer down.

It writes known-defective and known-clean sources to a temporary directory and
requires the detector to separate them, including the shapes that defeated
version 2 of the detector while it reported zero flags over 1,034 files.

    python3 -I tools/check_unfailable_validate.py
"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
DETECTOR = os.path.join(HERE, "unfailable_assertions.py")

MUST_FLAG = {
    "u1_constant_true.py": "def check(c, l=''):\n    assert c, l\ncheck(True, 'x')\n",
    "u2_or_true.py": "x = 1\nassert x == 2 or True\n",
    "u3_and_false.py": "x = 1\nassert x == 1 and False\n",
    "u4_literals.py": "assert 1 == 1\n",
    "u5_swallowing_helper.py": "def check(cond, label=''):\n    pass\nx = 1\ncheck(x == 2, 'y')\n",
    "u6_not_false.py": "assert not False\n",
    "u6_truthy_string.py": "assert 'a message'\n",
    "u6_foldable_call.py": "assert bool(True)\n",
    "u6_conditional.py": "x = 1\nassert x == 2 if False else True\n",
    "u6_via_helper.py": "def check(c, l=''):\n    assert c, l\ncheck(not False, 'x')\n",
    # U8: the shape this seat shipped on 2026-12-15 -- a project's own verdict
    # helper, a constant first argument, and a detail argument that carries state,
    # which is exactly what made U1 excuse it.
    "u8_own_verdict_helper.py": (
        "F = []\n"
        "def say(ok, label, detail=''):\n"
        "    print(('PASS ' if ok else 'FAIL ') + label + detail)\n"
        "    if not ok:\n        F.append(label)\n"
        "n = 3\n"
        "say(True, 'measured', '%d of 3' % n)\n"),
    "u8_folded_true_to_helper.py": (
        "F = []\n"
        "def record(cond, label):\n"
        "    if not cond:\n        F.append(label)\n"
        "    print(label)\n"
        "x = 1\n"
        "record(not False, 'x is %d' % x)\n"),
    "u8_exiting_helper.py": (
        "import sys\n"
        "def require(cond, why):\n"
        "    if not cond:\n        print(why)\n        sys.exit(2)\n"
        "n = 1\n"
        "require(bool(True), 'n is %d' % n)\n"),
}

MUST_NOT_FLAG = {
    "real_assert.py": "x = 2\ny = 2\nassert x == y\n",
    "label_first.py": "def check(l, c):\n    assert c, l\nx = 1\ny = 1\ncheck('label', x == y)\n",
    "numeric_label.py": "def check(n, c):\n    assert c, n\nx = 1\ncheck(1, x == 1)\n",
    "fail_marker_idiom.py": ("def g():\n    pass\ntry:\n    g()\nexcept ValueError:\n"
                             "    pass\nelse:\n    assert False, 'must be rejected'\n"),
    "variable_negation.py": "flag = False\nassert not flag\n",
    "len_of_a_variable.py": "items = []\nassert len(items) > 0\n",
    "reporting_helper.py": ("def check(cond, label=''):\n"
                            "    print(('PASS ' if cond else 'FAIL ') + label)\n"
                            "    if not cond:\n        raise AssertionError(label)\n"),
    "unfoldable_call.py": "def g():\n    return True\nassert g()\n",
    "fail_marker_via_helper.py": ("def check(c, l=''):\n    assert c, l\n"
                                  "def g():\n    pass\ntry:\n    g()\n"
                                  "except ValueError:\n    pass\nelse:\n"
                                  "    check(False, 'should have refused')\n"),
    "fixture_given_test_input.py": ("class C:\n    def check(self, data):\n"
                                    "        return len(data)\n"
                                    "C().check([{'seq': 0}])\n"),
    # U8 must not swallow a verbosity flag: it branches on its first parameter
    # and prints, but it has no failure path, so True is configuration, not a
    # verdict. This is the false positive the failure-path requirement prevents.
    "u8_verbosity_flag.py": ("def emit(verbose, msg):\n    if verbose:\n"
                             "        print(msg)\nemit(True, 'hello')\n"),
    # a verdict helper that is never handed a constant is clean, and so is the
    # fail-marker idiom through one.
    "u8_verdict_helper_with_real_condition.py": (
        "F = []\n"
        "def say(ok, label):\n    print(label)\n    if not ok:\n        F.append(label)\n"
        "x = 1\ny = 2\nsay(x == y, 'x equals y')\nsay(False, 'unreachable')\n"),
    # a formatter that takes a boolean as DATA, not as a verdict: no branch on it.
    "u8_boolean_as_data.py": ("def fmt(flag, name):\n    return name + str(flag)\n"
                              "print(fmt(True, 'n'))\n"),
    # the deliberate U8 gap, pinned as a control so it cannot drift silently: a
    # truthy STRING or INT handed to a function that does branch and does raise is
    # NOT a verdict -- it is the key/width/name argument of ordinary code, and
    # accepting it produced 112 of 116 flags here, all of them false.
    "u8_truthy_string_is_not_a_verdict.py": (
        "T = {}\n"
        "def feature_score(name, value):\n"
        "    if name not in T:\n        raise KeyError(name)\n    return value\n"
        "feature_score('fx_basis', 1.0)\n"),
    "u8_truthy_int_is_not_a_verdict.py": (
        "F = []\n"
        "def solutions(D, limit):\n"
        "    if D < 0:\n        F.append(D)\n    return limit\n"
        "solutions(1, 10)\n"),
}


def run(path):
    p = subprocess.run([sys.executable, "-I", DETECTOR, path],
                       capture_output=True, text=True)
    return p.returncode, p.stdout


MUST_BE_UNVERIFIED = {
    # TOTO, 2026-12-15 (#325): a verdict over nothing read is this tool's own
    # defect wearing the shape it finds. Guarded here so the repair cannot
    # silently regress.
    "__missing__": None,                       # a path that does not exist
    "broken_syntax.py": "def f(:\n",           # a file that will not parse
}


def main():
    bad = []
    with tempfile.TemporaryDirectory() as d:
        for name, src in MUST_FLAG.items():
            path = os.path.join(d, name)
            with open(path, "w") as fh:
                fh.write(src)
            rc, out = run(path)
            ok = rc == 1 and "FLAGGED" in out
            print(("  flagged    " if ok else "  MISSED    ") + name)
            if not ok:
                bad.append(f"{name}: expected FLAGGED, got rc={rc}")
            os.unlink(path)

        for name, src in MUST_NOT_FLAG.items():
            path = os.path.join(d, name)
            with open(path, "w") as fh:
                fh.write(src)
            rc, out = run(path)
            ok = rc == 0 and "CLEAN" in out
            print(("  clean      " if ok else "  FALSE POSITIVE on ") + name)
            if not ok:
                bad.append(f"{name}: expected CLEAN, got rc={rc}\n{out}")
            os.unlink(path)

        # A MIXED root -- one file that parses next to one that does not -- is
        # the only case that reaches the unreadable branch, because a lone bad
        # file leaves nothing scanned and is caught by the empty-scan branch
        # instead. Without this case the unreadable guard is not load-bearing:
        # reverting it left this validator green. TOTO named mixed input as the
        # outstanding gap in #325 before it was tested; he was right.
        mixed = os.path.join(d, "mixed")
        os.makedirs(mixed, exist_ok=True)
        with open(os.path.join(mixed, "fine.py"), "w") as fh:
            fh.write("x = 2\ny = 2\nassert x == y\n")
        with open(os.path.join(mixed, "broken.py"), "w") as fh:
            fh.write("def f(:\n")
        rc, out = run(mixed)
        ok = rc == 2 and "UNVERIFIED" in out
        print(("  unverified " if ok else "  WRONG VERDICT on ")
              + "a mixed root: one parsable file beside one that is not")
        if not ok:
            bad.append(f"mixed root: expected UNVERIFIED rc=2, got rc={rc}\n{out}")

        # HORUS's three, same round: a root that contributes nothing must be
        # reported rather than absorbed. The detector printed "1 file(s) in
        # 2 root(s)" and declared CLEAN anyway.
        hroot = os.path.join(d, "horus")
        os.makedirs(os.path.join(hroot, "empty"), exist_ok=True)
        with open(os.path.join(hroot, "clean.py"), "w") as fh:
            fh.write("x = 2\ny = 2\nassert x == y\n")
        with open(os.path.join(hroot, "badenc.py"), "wb") as fh:
            fh.write(b"x = 1\n\xff\xfe\x00bad bytes\n")
        for label, args in {
            "a clean file + a missing root": [os.path.join(hroot, "clean.py"),
                                              os.path.join(hroot, "nope.py")],
            "a clean file + an empty dir":   [os.path.join(hroot, "clean.py"),
                                              os.path.join(hroot, "empty")],
            "an undecodable file":           [os.path.join(hroot, "badenc.py")],
        }.items():
            p2 = subprocess.run([sys.executable, "-I", DETECTOR, *args],
                                capture_output=True, text=True)
            ok = p2.returncode == 2 and "UNVERIFIED" in p2.stdout
            print(("  unverified " if ok else "  WRONG VERDICT on ") + label)
            if not ok:
                bad.append(f"{label}: expected UNVERIFIED rc=2, got rc={p2.returncode}")

        for name, src in MUST_BE_UNVERIFIED.items():
            if src is None:
                path = os.path.join(d, "no_such_file_at_all.py")
            else:
                path = os.path.join(d, name)
                with open(path, "w") as fh:
                    fh.write(src)
            rc, out = run(path)
            ok = rc == 2 and "UNVERIFIED" in out
            label = "a path that does not exist" if src is None else name
            print(("  unverified " if ok else "  WRONG VERDICT on ") + label)
            if not ok:
                bad.append(f"{label}: expected UNVERIFIED rc=2, got rc={rc}")
            if src is not None and os.path.exists(path):
                os.unlink(path)

    total = len(MUST_FLAG) + len(MUST_NOT_FLAG) + len(MUST_BE_UNVERIFIED) + 4
    if bad:
        for b in bad:
            print("  " + b)
        print(f"UNFAILABLE_DETECTOR_DISCRIMINATES=FAIL  {len(bad)} of {total}")
        return 1
    print(f"UNFAILABLE_DETECTOR_DISCRIMINATES=PASS  {len(MUST_FLAG)} defective "
          f"separated from {len(MUST_NOT_FLAG)} clean, and "
          f"{len(MUST_BE_UNVERIFIED) + 4} uncovered or unreadable inputs refused "
          "rather than passed")
    print("SCOPE: that the detector still separates these shapes. Not that its "
          "six classes cover every unfailable assertion -- the known gaps are "
          "recorded as tests in tests/test_unfailable_assertions.py.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
