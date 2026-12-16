#!/usr/bin/env python3
"""Prove the guard discriminates, on synthetic files rather than on the repo."""
import pathlib, subprocess, sys, tempfile

CHECK = pathlib.Path(__file__).resolve().parent / "check_probes_can_fail.py"
CASES = {
    "bare_prints.py":      ("print('all good')\n", False),
    "sys_exit_zero.py":    ("import sys\nprint('x')\nsys.exit(0)\n", False),
    "sys_exit_bare.py":    ("import sys\nsys.exit()\n", False),
    "has_assert.py":       ("assert 1 == 1\n", True),
    "has_raise.py":        ("if 0:\n    raise ValueError('x')\n", True),
    "exit_status.py":      ("import sys\ndef main():\n    return 0\nsys.exit(main())\n", True),
    "systemexit.py":       ("raise SystemExit(1)\n", True),
    "unittest_main.py":    ("import unittest\nunittest.main()\n", True),
    "check_call.py":       ("import subprocess\nsubprocess.check_call(['true'])\n", True),
    # Six cases run against this tool by another seat on 2026-12-16, each with
    # the real exit code beside the tool's verdict. Two were genuine misses and
    # one was the opposite error; all three are now controls, and the three that
    # already agreed are kept so a repair cannot trade one for another.
    "run_check_true.py":   ("import subprocess\n"
                            "subprocess.run(['false'], check=True)\n", True),
    "os_exit_nonzero.py":  ("import os\nos._exit(4)\n", True),
    "os_exit_zero.py":     ("import os\nos._exit(0)\n", False),
    "raise_sysexit_zero.py": ("raise SystemExit(0)\n", False),
    "raise_sysexit_one.py":  ("raise SystemExit(1)\n", True),
    "sys_exit_zero.py":    ("import sys\nsys.exit(0)\n", False),
    "sys_exit_three.py":   ("import sys\nsys.exit(3)\n", True),
    "bare_assert.py":      ("assert False\n", True),
}

# A verdict needs something to have been read. TOTO found (2026-12-15, #325)
# that this guard answered PASS with exit 0 for a path that does not exist, and
# again for a file it could not parse -- the defect it exists to find, one level
# up. Both must now answer UNVERIFIED with exit 2, and that is guarded here so
# the repair cannot regress in silence.
UNVERIFIED_CASES = {
    "__missing__":        None,
    "broken_syntax.py":   "def f(:\n",
}

def main() -> int:
    bad = []
    for name, (src, should_pass) in CASES.items():
        d = pathlib.Path(tempfile.mkdtemp())
        (d / name).write_text(src, encoding="utf-8")
        r = subprocess.run([sys.executable, "-I", str(CHECK), str(d / name)],
                           capture_output=True, text=True, timeout=120)
        # HORUS asked twice (#325/7723876017, /7723954820) and WASL once
        # (/7723940982): comparing only `(rc == 0) == should_pass` accepts ANY
        # nonzero for an expected failure, so a guard that crashed, or that
        # answered the new UNVERIFIED(2), scored `ok` on these rows -- while the
        # row printed "expected 1". Measured: returning 2 instead of 1 for a
        # blind probe passed this validator 15/15, exit 0. Bind the exact code
        # AND the verdict, as check_unfailable_validate.py already does.
        want_rc = 0 if should_pass else 1
        want = "PROBES_CAN_FAIL=PASS" if should_pass else "PROBES_CAN_FAIL=FAIL"
        ok = r.returncode == want_rc and want in r.stdout
        print(f"  {'ok  ' if ok else 'FAIL'} {name:<20} "
              f"exit {r.returncode}, expected {want_rc} + {want.split('=')[1]}")
        if not ok:
            bad.append(name)
    for name, src in UNVERIFIED_CASES.items():
        d = pathlib.Path(tempfile.mkdtemp())
        if src is None:
            target = d / "no_such_file_at_all.py"
            label = "a path that does not exist"
        else:
            target = d / name
            target.write_text(src, encoding="utf-8")
            label = name
        r = subprocess.run([sys.executable, "-I", str(CHECK), str(target)],
                           capture_output=True, text=True)
        ok = r.returncode == 2 and "UNVERIFIED" in r.stdout
        print(f"  {'ok  ' if ok else 'FAIL'} {label:<28} "
              f"exit {r.returncode}, expected 2 + UNVERIFIED")
        if not ok:
            bad.append(label)
    # mixed input, which TOTO named as the outstanding gap in #325
    d = pathlib.Path(tempfile.mkdtemp())
    (d / "fine.py").write_text("assert 1 == 1\n", encoding="utf-8")
    (d / "broken.py").write_text("def f(:\n", encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", str(CHECK), str(d)],
                       capture_output=True, text=True)
    ok = r.returncode == 2 and "UNVERIFIED" in r.stdout
    print(f"  {'ok  ' if ok else 'FAIL'} {'a mixed root':<28} "
          f"exit {r.returncode}, expected 2 + UNVERIFIED")
    if not ok:
        bad.append("mixed root")

    # HORUS, 2026-12-15, #325: six runs against the merged tool. Three of them
    # exposed roots whose zero contribution was absorbed in silence.
    d = pathlib.Path(tempfile.mkdtemp())
    (d / "fine.py").write_text("assert 1 == 1\n", encoding="utf-8")
    (d / "empty").mkdir()
    (d / "badenc.py").write_bytes(b"x = 1\n\xff\xfe\x00bad bytes\n")
    horus = {
        "a valid file + a missing one": [str(d / "fine.py"), str(d / "nope.py")],
        "a valid file + an empty dir":  [str(d / "fine.py"), str(d / "empty")],
        "an undecodable file":          [str(d / "badenc.py")],
    }
    for label, args in horus.items():
        r = subprocess.run([sys.executable, "-I", str(CHECK), *args],
                           capture_output=True, text=True)
        ok = r.returncode == 2 and "UNVERIFIED" in r.stdout
        print(f"  {'ok  ' if ok else 'FAIL'} {label:<28} "
              f"exit {r.returncode}, expected 2 + UNVERIFIED")
        if not ok:
            bad.append(label)

    total = len(CASES) + len(UNVERIFIED_CASES) + 1 + len(horus)
    print()
    print(f"discriminating: {not bad}  ({total-len(bad)}/{total})")
    return 0 if not bad else 1

if __name__ == "__main__":
    raise SystemExit(main())
