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
    "sys_exit_zero_bare.py": ("import sys\nsys.exit(0)\n", False),
    "sys_exit_three.py":   ("import sys\nsys.exit(3)\n", True),
    "bare_assert.py":      ("assert False\n", True),
    # HORUS, 2026-12-16: seven exit values run against the tool with the real
    # exit code printed beside each verdict. Three disagreed, and all three came
    # from `_zero_literal` comparing with `in (0, None)`: `0.0 == 0` and
    # `0j == 0` are true, but CPython prints a non-integer argument and exits 1.
    # His words for it: numeric equality between two values does not mean their
    # execution behaviour matches. The four that already agreed are kept beside
    # them, because the repair had to accept `False` (an int subclass that
    # really does exit 0) while rejecting the two that do not.
    "sysexit_float_zero.py":   ("raise SystemExit(0.0)\n", True),
    "sysexit_complex_zero.py": ("raise SystemExit(0j)\n", True),
    "os_exit_float_zero.py":   ("import os\nos._exit(0.0)\n", True),
    "sysexit_false.py":        ("raise SystemExit(False)\n", False),
    "sysexit_none.py":         ("raise SystemExit(None)\n", False),
    # Reported in the same hour, 2026-12-16: three alias shapes the name-matching
    # walk could not see, each with the real exit code beside the verdict. A
    # fourth (`from os import _exit as ...`) was found reproducing them. All four
    # erred in the SAFE direction -- the tool called a probe blind that is not --
    # so the census they feed over-counts rather than under-counts.
    "alias_sys_exit.py":       ("from sys import exit as bye\nbye(7)\n", True),
    "alias_os_exit.py":        ("from os import _exit as hardstop\nhardstop(4)\n", True),
    "alias_assigned.py":       ("import os\nquit_now = os._exit\nquit_now(4)\n", True),
    "alias_module.py":         ("import sys as system\nsystem.exit(7)\n", True),
    # `os._exit(None)` raises TypeError and exits 1, while `SystemExit(None)`
    # exits 0. The same literal, two APIs, two behaviours.
    "os_exit_none.py":         ("import os\nos._exit(None)\n", True),
    "os_exit_false.py":        ("import os\nos._exit(False)\n", False),
    # The alias map must not fire on a local name that merely shares a spelling.
    # The first draft of this control used `Shell().exit(7)`, which does pass --
    # but through the attribute branch, not the alias map, so it would have gone
    # on agreeing with a broken alias map. A bare local `bye()` is what actually
    # exercises it. (The attribute branch's own false alarm on a method named
    # `exit` is a separate, pre-existing, safe-direction limit, recorded in the
    # tool's scope note rather than asserted as correct here.)
    "local_name_only.py":      ("def bye(code):\n    return code\nbye(7)\n", False),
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

# A library module is not a probe that cannot fail; it is not a probe. Found
# 2026-12-16 by pointing this tool at `tools/` recursively: both files it
# flagged there -- `session_experience_applicability.py` and
# `continuity_recovery/hermuz_r31_text_guard.py` -- are single-function modules
# with no entry point, so there is no exit status for them to have. Counting
# them invites bolting an exit onto a library to quiet a gate.
#
# The last two rows are the controls that make the split mean something. Without
# them the rule would read "anything with no failing exit is excused", which is
# the whole defect back again: `guarded_no_exit.py` has an entry point and no
# failing path, and `runs_on_import.py` has no guard but does its work at import
# time. BOTH are real blind probes and both must still FAIL.
#
# 2026-12-18: the first four rows used to pin `PASS, exit 0` for a lone module,
# which is exactly the vacuous verdict THOTH reported from the consumer side
# (#422/7805787899): read, correctly excused, and then labelled PASS over zero
# probes. They now pin `UNVERIFIED, exit 2`, and still pin the two things #431
# bought -- the file is NAMED as not runnable, and `with NO path to a failing
# exit: 0`, so it was never counted as blind. The excusing did not change; only
# the label over an empty population did.
#
# value: (source, expect_module) -- expect_module True means UNVERIFIED + listed
# as not runnable + not counted as blind, False means FAIL as an ordinary blind
# probe.
MODULE_CASES = {
    "pure_module.py":      ("def assess(x):\n    return {'ok': x}\n", True),
    "module_imports.py":   ("import os\n\n\ndef where():\n    return os.getcwd()\n", True),
    "module_const.py":     ("LIMIT = 3\n\n\ndef under(n):\n    return n < LIMIT\n", True),
    "module_class.py":     ("class Guard:\n    def check(self):\n        return True\n", True),
    # 2026-12-18, from the automated reviewer on #550: a library whose UNCALLED
    # function holds a failing path. The first version of the zero-probe rule
    # asked about runnability only of files that cannot fail, so this one was
    # counted as a probe and answered PASS over a file nothing can run -- the
    # vacuous verdict the rule exists to stop, surviving inside the repair. It
    # is a module like the four above and must be treated as one.
    "module_uncalled_assert.py": ("def validate(x):\n    assert x > 0\n", True),
    "guarded_no_exit.py":  ("def main():\n    print('measured')\n\n\n"
                            "if __name__ == '__main__':\n    main()\n", False),
    "runs_on_import.py":   ("def work():\n    print('measured')\n\n\nwork()\n", False),
}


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

def main() -> int:
    bad = []
    ran = []   # the keys this run actually exercised, not the dict's keys
    for name, (src, should_pass) in CASES.items():
        ran.append(name)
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
        ran.append(name)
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
    for name, (src, expect_module) in MODULE_CASES.items():
        ran.append(name)
        d = pathlib.Path(tempfile.mkdtemp())
        (d / name).write_text(src, encoding="utf-8")
        r = subprocess.run([sys.executable, "-I", str(CHECK), str(d / name)],
                           capture_output=True, text=True, timeout=120)
        if expect_module:
            # UNVERIFIED over an empty probe population, and the file must still
            # be NAMED as not runnable and NOT counted as blind -- a silent drop,
            # or a FAIL, would each be this tool's own defect one level up.
            ok = (r.returncode == 2 and "PROBES_CAN_FAIL=UNVERIFIED" in r.stdout
                  and "not runnable as a script" in r.stdout and name in r.stdout
                  and "with NO path to a failing exit: 0" in r.stdout
                  and "probes classified: 0" in r.stdout)
            want = "2 + UNVERIFIED + listed as not runnable + 0 blind"
        else:
            ok = (r.returncode == 1 and "PROBES_CAN_FAIL=FAIL" in r.stdout
                  and "not runnable as a script" not in r.stdout)
            want = "1 + FAIL + NOT excused"
        print(f"  {'ok  ' if ok else 'FAIL'} {name:<20} "
              f"exit {r.returncode}, expected {want}")
        if not ok:
            bad.append(name)

    # The rule withdrawn above is "zero probes", NOT "a module is present". Both
    # arms here would pass a wrong implementation of it that fired on any module,
    # and the first one is the arm that would have caught it: one real probe
    # beside every module fixture must still answer PASS with exit 0, and a blind
    # probe beside them must still answer FAIL with exit 1. The module count is
    # counted from the fixtures actually written, so adding one above cannot
    # leave a hand-kept number behind. Written 2026-12-18 with the
    # rule, not after it, because a rule whose boundary nothing exercises is the
    # defect these tools exist to find.
    # value: (extra file source, expected rc, expected verdict)
    MIXED_POPULATION_CASES = {
        "a probe beside the modules":       ("assert 1 == 1\n", 0, "PASS"),
        "a blind probe beside the modules": ("print('measured')\n", 1, "FAIL"),
    }
    for label, (extra, want_rc, want_verdict) in MIXED_POPULATION_CASES.items():
        ran.append(label)
        d = pathlib.Path(tempfile.mkdtemp())
        written_modules = 0
        for mname, (msrc, is_mod) in MODULE_CASES.items():
            if is_mod:
                (d / mname).write_text(msrc, encoding="utf-8")
                written_modules += 1
        (d / "the_probe.py").write_text(extra, encoding="utf-8")
        r = subprocess.run([sys.executable, "-I", str(CHECK), str(d)],
                           capture_output=True, text=True, timeout=120)
        ok = (r.returncode == want_rc
              and f"PROBES_CAN_FAIL={want_verdict}" in r.stdout
              and "probes classified: 1" in r.stdout
              and f"not runnable as a script, so not probes: {written_modules}" in r.stdout)
        print(f"  {'ok  ' if ok else 'FAIL'} {label:<28} "
              f"exit {r.returncode}, expected {want_rc} + {want_verdict} + 1 probe "
              f"+ {written_modules} modules")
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

    total = (len(CASES) + len(UNVERIFIED_CASES) + len(MODULE_CASES)
             + len(MIXED_POPULATION_CASES) + 1 + len(horus))
    unrun = _every_declared_case_ran(ran)
    if unrun:
        bad.append("%d declared case(s) did not run" % unrun)
    print()
    print(f"discriminating: {not bad}  ({total-len(bad)}/{total})")
    return 0 if not bad else 1

if __name__ == "__main__":
    raise SystemExit(main())
