#!/usr/bin/env python3
"""The engine's own test suites, run on every PR (ARGO engine checklist item E8).

SEAT_ID=ARGO, EXECUTOR=Claude Opus 5.5 (Claude Code cloud). Until this file, the R02
runtime pilot and the R05 experience archive had test suites that CI never ran: "the
engine works" was a claim in PR comments, not a check. This module runs each suite in
an isolated copy and fails if any test fails OR if fewer tests ran than are known to
exist (a suite that silently stops being discovered must not read as a pass).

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
# A skipped or expected-failure test is counted by "Ran" but executes nothing (HERMUZ on #636).
NOT_EXECUTED = re.compile(r"\b(skipped|expected failures)=(\d+)")


def run_suite(src_dirs, isolated):
    """Copy src_dirs (later ones laid over earlier ones) into a temp dir; run discover."""
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "suite"
        work.mkdir()
        for src in src_dirs:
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
    found = RAN.findall(proc.stderr)
    ran = int(found[-1]) if found else 0
    summary = proc.stderr.rstrip().splitlines()[-1] if proc.stderr.strip() else ""
    not_executed = sum(int(n) for _, n in NOT_EXECUTED.findall(summary))
    return proc.returncode, ran - not_executed, proc.stderr[-1500:]


class EngineSuites(unittest.TestCase):
    def check(self, name, src_dirs, floor, isolated):
        code, ran, tail = run_suite(src_dirs, isolated)
        self.assertEqual(code, 0, "%s: suite exited %d\n%s" % (name, code, tail))
        self.assertGreaterEqual(ran, floor,
                                "%s: only %d tests executed (skips excluded), floor is %d\n%s" % (name, ran, floor, tail))

    def test_r02_runtime_pilot(self):
        self.check("R02 runtime pilot", ["tools/cognitive_runtime_pilot"], 37, isolated=True)

    def test_r05_experience_archive(self):
        self.check("R05 archive", ["experience-r05"], 34, isolated=False)

    def test_r05_with_receipt_delta(self):
        self.check("R05 + receipt delta", ["experience-r05", "experience-r05-receipt-delta"], 39,
                   isolated=False)


if __name__ == "__main__":
    unittest.main()
