#!/usr/bin/env python3
"""Is the new zero-probe rule HELD by the validator, or merely satisfied by it?

A guard that nothing can break is not a guard. This runs
`check_probes_can_fail_validate.py` against three subjects, in a throwaway copy
of `tools/` each time, and binds the exact exit code:

  BASE      the tool as it stands                  -> discriminating, exit 0
  REVERTED  the zero-probe rule removed            -> must go RED, exit 1
  OVERFIRED the rule mis-written as "any module present, UNVERIFIED"
                                                   -> must go RED, exit 1
  UNSPLIT   runnability asked only of files that cannot fail, which is how the
            first push of this change was written  -> must go RED, exit 1

REVERTED is the arm that answers "would the validator notice if someone undid
this?". OVERFIRED is the arm that answers "would it notice if someone wrote the
rule too wide?" -- it is the one the two mixed-population rows exist for, and
without them it passes. Both arms are mutations of the SUBJECT, never of the
validator.

The mutation is applied by exact string replacement and the replacement count is
asserted, so a silent no-op cannot be scored as a passing arm. Exit 0 only if
all three subjects behave as predicted.

Usage: python3 -I tools/check_probes_can_fail_validate_vacuity_arm.py
"""
import pathlib, shutil, subprocess, sys, tempfile

TOOLS = pathlib.Path(__file__).resolve().parent
RULE = "    vacuous = bool(files) and not unreadable and probes == 0\n"
REVERT = "    vacuous = False  # [ARM] zero-probe rule removed\n"
OVERFIRE = "    vacuous = bool(modules)  # [ARM] fires on any module at all\n"

# The second mutation site: the runnable/can-fail split. UNSPLIT restores the
# shape the automated reviewer caught on #550, where a library holding an
# uncalled failing path was counted as a probe.
SPLIT = """        if not runnable_as_script(tree):
            # No entry point: not a probe that cannot fail -- not a probe.
            # Listed whether or not it holds a failing path, because the list
            # says "not runnable as a script", which is what was measured.
            modules.append(f)
        elif not can_fail(tree):
            blind.append(f)
"""
UNSPLIT = """        if not can_fail(tree):  # [ARM] runnability asked only of non-failing files
            (blind if runnable_as_script(tree) else modules).append(f)
"""


def run(mutation, expect_rc, label, site=None):
    site = site if site is not None else RULE
    with tempfile.TemporaryDirectory() as t:
        d = pathlib.Path(t) / "tools"
        shutil.copytree(TOOLS, d)
        subj = d / "check_probes_can_fail.py"
        src = subj.read_text(encoding="utf-8")
        if mutation is not None:
            if src.count(site) != 1:
                print(f"  UNVERIFIED {label}: the mutation site was not found exactly "
                      f"once ({src.count(site)}); nothing was mutated")
                return False
            subj.write_text(src.replace(site, mutation), encoding="utf-8")
            after = subj.read_text(encoding="utf-8")
            if site in after or mutation not in after:
                print(f"  UNVERIFIED {label}: mutation did not apply")
                return False
        r = subprocess.run([sys.executable, "-I",
                            str(d / "check_probes_can_fail_validate.py")],
                           capture_output=True, text=True, timeout=600)
    red = [l.strip() for l in r.stdout.splitlines() if l.strip().startswith("FAIL")]
    ok = r.returncode == expect_rc
    print(f"  {'ok  ' if ok else 'FAIL'} {label:<42} exit {r.returncode}, "
          f"expected {expect_rc}; {len(red)} row(s) red")
    for l in red[:6]:
        print(f"        {l}")
    return ok


print("subject:", TOOLS / "check_probes_can_fail.py")
res = [run(None, 0, "BASE: the tool as it stands"),
       run(REVERT, 1, "REVERTED: zero-probe rule removed"),
       run(OVERFIRE, 1, "OVERFIRED: rule fires on any module"),
       run(UNSPLIT, 1, "UNSPLIT: runnability asked only of non-failing files", SPLIT)]
print()
print("VACUITY_ARM=%s  (%d/%d)" % ("DISCRIMINATING" if all(res) else "NOT_DISCRIMINATING",
                                   sum(res), len(res)))
raise SystemExit(0 if all(res) else 1)
