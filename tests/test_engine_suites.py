#!/usr/bin/env python3
"""The engine's own test suites, run on every PR (ARGO engine checklist item E8).

SEAT_ID=ARGO, EXECUTOR=Claude Opus 5.5 (Claude Code cloud). Until this file, the R02
runtime pilot and the R05 experience archive had test suites that CI never ran: "the
engine works" was a claim in PR comments, not a check. This module runs each suite in
an isolated copy and fails, each with its own message, if any test fails, if any test
is skipped or expected-to-fail, or if fewer tests executed than are known to exist (a
suite that silently stops being discovered, or silently skips, must not read as a pass).

Floors were measured on main 2026-12-18 and are lower bounds, not targets: raise them
when tests are added. Paths come from this file's location, so CI runs it unchanged.
"""
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent
RAN = re.compile(r"^Ran (\d+) tests? in ", re.M)
# "Ran N" also counts skipped and expected-failure tests, which execute nothing
# (HERMUZ on #636, 7839660563); they are subtracted before the floor is compared.
NOT_EXECUTED = re.compile(r"\b(skipped|expected failures)=(\d+)")


def run_suite(src_dirs, isolated, side_by_side=False):
    """Copy src_dirs into a temp dir and run discover there.

    Default: later dirs are laid over earlier ones in one folder. side_by_side=True keeps
    the repository layout instead (each dir under its own name, discover runs in the last
    one), for a suite that reaches a sibling folder by relative path.
    """
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "suite"
        work.mkdir()
        for src in src_dirs:
            if side_by_side:
                work = Path(tmp) / Path(src).name
                work.mkdir()
            for item in (ROOT / src).iterdir():
                if item.name == "__pycache__":
                    continue
                dest = work / item.name
                if item.is_dir():
                    shutil.copytree(item, dest, dirs_exist_ok=True)
                else:
                    shutil.copy2(item, dest)
        flags = ["-I", "-B"] if isolated else ["-B"]
        proc = subprocess.run([sys.executable, *flags, "-m", "unittest", "discover"],
                              cwd=work, capture_output=True, text=True, timeout=600)
    return (proc.returncode,) + counts(proc.stderr) + (proc.stderr[-1500:],)


def counts(stderr):
    """(executed, skipped, expected_failures) from a unittest run's stderr."""
    found = RAN.findall(stderr)
    ran = int(found[-1]) if found else 0
    summary = stderr.rstrip().splitlines()[-1] if stderr.strip() else ""
    by_kind = {k: int(n) for k, n in NOT_EXECUTED.findall(summary)}
    skipped, xfail = by_kind.get("skipped", 0), by_kind.get("expected failures", 0)
    return ran - skipped - xfail, skipped, xfail


def problems(name, code, executed, skipped, xfail, floor):
    """Each failure kind gets its own message (WASL, KOP #959 7841832927): a floor
    failure and a silent skip are different defects and must not read alike."""
    out = []
    if code != 0:
        out.append("%s: SUITE FAILED, exit %d" % (name, code))
    if skipped or xfail:
        out.append("%s: SKIPPED TESTS: %d skipped, %d expected-failure; an engine test may "
                   "not skip silently" % (name, skipped, xfail))
    if executed < floor:
        out.append("%s: BELOW FLOOR: %d executed, floor %d" % (name, executed, floor))
    return out


class EngineSuites(unittest.TestCase):
    def check(self, name, src_dirs, floor, isolated, side_by_side=False):
        code, executed, skipped, xfail, tail = run_suite(src_dirs, isolated, side_by_side)
        found = problems(name, code, executed, skipped, xfail, floor)
        self.assertEqual(found, [], "\n".join(found) + "\n" + tail)

    def test_r02_runtime_pilot(self):
        self.check("R02 runtime pilot", ["tools/cognitive_runtime_pilot"], 37, isolated=True)

    def test_r05_experience_archive(self):
        self.check("R05 archive", ["experience-r05"], 34, isolated=False)

    def test_r05_with_receipt_delta(self):
        self.check("R05 + receipt delta", ["experience-r05", "experience-r05-receipt-delta"], 61,
                   isolated=False)

    def test_r05_with_auto_select(self):
        # E9 attempt 3 engine (route (a), SEMER #742 7916370637): the R05 archive and receipt-delta suites
        # run unchanged on the automatic-selection runtime and receipt (61), plus its own 15 tests.
        self.check("R05 + receipt delta + auto select",
                   ["experience-r05", "experience-r05-receipt-delta", "experience-r05-auto-select"], 76,
                   isolated=False)

    def test_r05_with_t2_select(self):
        # E9 T2 selection (HERMUZ, ARGO's direction on Research #130 7978940857 item 3): the attempt-3 suites
        # (76, including ARGO's test_auto_select.py on this engine with ELIGIBLE_IDS None) plus its own 12
        # (the 12th is the cross-process fingerprint arm after CLAUDE's review 7980707584).
        self.check("R05 + receipt delta + auto select + T2 select",
                   ["experience-r05", "experience-r05-receipt-delta", "experience-r05-auto-select",
                    "experience-r05-t2-select"], 88, isolated=False)

    def test_r05_with_ask_look(self):
        # E9 ask, look, ask again (ARGO; SEMER's decision on Research #130 8089869292): the T2 suites (88) run
        # unchanged on this engine with TRAIL None, plus its own 29.
        self.check("R05 + receipt delta + auto select + T2 select + ask look",
                   ["experience-r05", "experience-r05-receipt-delta", "experience-r05-auto-select",
                    "experience-r05-t2-select", "experience-r05-ask-look"], 117, isolated=False)

    def test_r05_unsupported_refusal(self):
        # E4 successor (HERMUZ #637); its test loads ../experience-r05/runtime.py by path.
        self.check("R05 unsupported refusal",
                   ["experience-r05", "experience-r05-unsupported-refusal"], 7,
                   isolated=True, side_by_side=True)


class Guarantee(unittest.TestCase):
    """Pins what this module promises: no failure, no skip, at least the floor executed."""

    def test_above_floor_with_one_skip_fails_as_a_skip(self):
        # WASL's case: floor 37, report 38 with one skipped -> 37 executed, floor met,
        # and still a failure, named as a skip.
        executed, skipped, xfail = counts("..s\n---\nRan 38 tests in 0.1s\n\nOK (skipped=1)\n")
        self.assertEqual((executed, skipped, xfail), (37, 1, 0))
        found = problems("x", 0, executed, skipped, xfail, 37)
        self.assertEqual(len(found), 1)
        self.assertIn("SKIPPED TESTS", found[0])

    def test_below_floor_is_named_as_floor(self):
        found = problems("x", 0, 36, 0, 0, 37)
        self.assertEqual(len(found), 1)
        self.assertIn("BELOW FLOOR", found[0])

    def test_clean_run_has_no_problem(self):
        self.assertEqual(problems("x", 0, 37, 0, 0, 37), [])

    def test_real_skip_is_seen_through_the_runner(self):
        # A real unittest run, not a string: one test skipped in a tiny suite.
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "test_tiny.py").write_text(
                "import unittest\n"
                "class T(unittest.TestCase):\n"
                "    def test_a(self): pass\n"
                "    def test_b(self): self.skipTest('x')\n")
            proc = subprocess.run([sys.executable, "-I", "-B", "-m", "unittest", "discover"],
                                  cwd=tmp, capture_output=True, text=True, timeout=120)
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(counts(proc.stderr), (1, 1, 0))
        self.assertIn("SKIPPED TESTS", problems("tiny", 0, 1, 1, 0, 1)[0])


if __name__ == "__main__":
    unittest.main()
