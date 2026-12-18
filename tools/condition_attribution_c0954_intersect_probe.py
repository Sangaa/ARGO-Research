#!/usr/bin/env python3
"""Kill test for the c0954 fix to tools/condition_attribution_mutation_check.py (THOTH, 2026-12-18).

QUESTION (frozen before the run). ARGO's review of Research #605 (comment 7836350626) showed
that the c0854 check decided "killed below the CLI" from the split run's exit code. An arm that
compares the CLI with the imported module is green on the real mutant (both sides mutated, they
agree) but red on the split copy (they disagree), so the check said KILLED with no arm that
killed the real mutant below the CLI. Does intersecting the arms close that, on the CURRENT
tool, without git history?

CONTROL VALIDATOR. Built from the current validator by one anchored replacement: the
`pairs()` arm (the only arm that pins W89 below the CLI) is replaced by ARGO's consistency arm.
A second control removes the `pairs()` arm and adds nothing, to show the first is not inert.

ARMS (each must hold, else exit 1; a missing anchor is UNVERIFIED, exit 2):
  A  new check, current validator             -> rc 0, ALL_KILLED
  B  new check, control (ARGO's arm)          -> rc 1, M4 KILLED BY CLI ARMS ONLY
  C  c0854 rule restored, control (ARGO's arm) -> rc 0 (the false pass ARGO found, reproduced)
  D  new check, control (pairs arm removed)   -> rc 1, M4 KILLED BY CLI ARMS ONLY
  E  c0854 rule restored, control (removed)   -> rc 1 (ARGO's arm, not the removal, makes C pass)
Output names arms and verdicts only, so the log re-derives. Runtime about 8 minutes.

    python3 -I tools/condition_attribution_c0954_intersect_probe.py

Author-side verification by THOTH; not a review of THOTH's own work.
"""
import pathlib
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
TOOL = HERE / "condition_attribution.py"
VALIDATOR = HERE / "condition_attribution_validate.py"
CHECK = HERE / "condition_attribution_mutation_check.py"

PAIRS_ARM = '''    found_, bad_ = ca.pairs([str(paths["invariant"].parent), str(empty)])
    check("pairs(): two roots, one with no pair -> that root refused, the valid pair still found",
          [str(f) for f in found_] == [str(paths["invariant"])]
          and [b[0] for b in bad_] == [str(empty)] and "no script" in bad_[0][1],
          "found %s bad %s" % (found_, bad_))
'''
ARGO_ARM = '''    r2 = cli(str(paths["invariant"]), str(empty))
    check("consistency: imported pairs() and the CLI agree on two roots, one with no pair",
          bool(ca.pairs([str(paths["invariant"]), str(empty)])[1]) == (r2.returncode == 2))
'''
NEW_RULE = "        cli_only = not survived and not killers_below\n"
OLD_RULE = "        cli_only = not survived and rc_below == 0\n"
NEW_TAG = '" (below CLI)" if f in killers_below else ""'
OLD_TAG = '" (below CLI)" if f in failed_below else ""'


def need(text, anchor, what):
    if text.count(anchor) != 1:
        print("UNVERIFIED: anchor for %s occurs %d times" % (what, text.count(anchor)))
        print("RESULT=UNVERIFIED")
        sys.exit(2)


vsrc, csrc = VALIDATOR.read_text(), CHECK.read_text()
need(vsrc, PAIRS_ARM, "the pairs() arm")
need(csrc, NEW_RULE, "the c0954 rule")
need(csrc, NEW_TAG, "the c0954 tag")
validators = {
    "current": vsrc,
    "control-argo-arm": vsrc.replace(PAIRS_ARM, ARGO_ARM),
    "control-removed": vsrc.replace(PAIRS_ARM, ""),
}
checks = {"new": csrc, "c0854-rule": csrc.replace(NEW_RULE, OLD_RULE).replace(NEW_TAG, OLD_TAG)}


def run(check, validator):
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        shutil.copy(TOOL, d / TOOL.name)
        (d / VALIDATOR.name).write_text(validators[validator])
        (d / CHECK.name).write_text(checks[check])
        r = subprocess.run([sys.executable, "-I", "-B", str(d / CHECK.name)], capture_output=True, text=True)
    m4 = [l for l in r.stdout.splitlines() if l.startswith("M4 ")]
    return r.returncode, (m4[0].split(" -> ")[-1] if m4 else "NO M4 LINE"), r.stdout


ARMS = (
    ("A", "new", "current", 0, "KILLED"),
    ("B", "new", "control-argo-arm", 1, "KILLED BY CLI ARMS ONLY"),
    ("C", "c0854-rule", "control-argo-arm", 0, "KILLED"),
    ("D", "new", "control-removed", 1, "KILLED BY CLI ARMS ONLY"),
    ("E", "c0854-rule", "control-removed", 1, "KILLED BY CLI ARMS ONLY"),
)
bad = 0
for name, check, validator, want_rc, want_m4 in ARMS:
    rc, m4, out = run(check, validator)
    ok = rc == want_rc and m4 == want_m4
    bad += not ok
    print("%s check=%s validator=%s: rc=%d M4=%s -> %s" % (name, check, validator, rc, m4, "AS REQUIRED" if ok else
                                                         "WRONG (wanted rc=%d M4=%s)" % (want_rc, want_m4)))
    if name in ("B", "C"):
        for l in out.splitlines():
            if l.startswith("M4 ") or (l.startswith("    ") and ("consistency" in l or "two roots" in l)):
                print("    | " + l.strip())
print("RESULT=%s wrong=%d" % ("PASS" if bad == 0 else "FAIL", bad))
sys.exit(1 if bad else 0)
