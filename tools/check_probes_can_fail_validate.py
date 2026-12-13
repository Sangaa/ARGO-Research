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
}

def main() -> int:
    bad = []
    for name, (src, should_pass) in CASES.items():
        d = pathlib.Path(tempfile.mkdtemp())
        (d / name).write_text(src, encoding="utf-8")
        r = subprocess.run([sys.executable, "-I", str(CHECK), str(d / name)],
                           capture_output=True, text=True, timeout=120)
        ok = (r.returncode == 0) == should_pass
        print(f"  {'ok  ' if ok else 'FAIL'} {name:<20} "
              f"exit {r.returncode}, expected {'0' if should_pass else '1'}")
        if not ok:
            bad.append(name)
    print()
    print(f"discriminating: {not bad}  ({len(CASES)-len(bad)}/{len(CASES)})")
    return 0 if not bad else 1

if __name__ == "__main__":
    raise SystemExit(main())
