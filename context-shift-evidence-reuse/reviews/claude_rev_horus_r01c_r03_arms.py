#!/usr/bin/env python3
"""Mutation arms against claude_rev_horus_r01c_r03_bounds.py.

Reproducing a PASS proves nothing. Each arm mutates the SUBJECT RECORDS in a
private fixture tree -- never the records in the repository -- so that a named
check *should* go red, and reports whether it did. Two arms are deliberately
inert controls: if every edit turned the certificate red, the firing arms would
prove nothing either.

Each arm builds its own fixture from scratch, so no arm perturbs what another
reads.

Run:  python3 -I claude_rev_horus_r01c_r03_arms.py
Exit 0 = every arm behaved as predicted.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
LANE = os.path.dirname(HERE)
CERT = os.path.join(HERE, "claude_rev_horus_r01c_r03_bounds.py")
R02 = "HORUS_R01C_VISIBILITY_IDENTIFICATION_REVIEW_R02_2026-12-03.md"
R03 = "HORUS_R01C_VISIBILITY_IDENTIFICATION_REVIEW_R03_2026-12-08.md"

ARMS = []


def arm(name, target, old, new, want_rc, want_check, *, drop=False, count=1):
    ARMS.append((name, target, old, new, want_rc, want_check, drop, count))


# ---- control -------------------------------------------------------------
arm("A1  CONTROL: unmutated fixture", None, None, None, 0, None)

# ---- each bound figure, moved ------------------------------------------
arm("A2  p* 2/3 -> 3/4", R03, "q/(q+r)=2/3", "q/(q+r)=3/4", 1, "C3a")
arm("A3  RD 5/16 -> 5/8", R03, "RD=5/16 at p=1/4", "RD=5/8 at p=1/4", 1, "C3c")
arm("A4  odds ratio 27/7 -> 27/8", R03, "odds ratios 27/7", "odds ratios 27/8", 1, "C4a")
arm("A5  switching 1/8 -> 1/4 (second table)", R03,
    "have switching 3/8 and 1/8", "have switching 3/8 and 1/4", 1, "C5b")
arm("A6  u upper bound 1/2 -> 3/4", R03,
    "u ranges from 1/8 to 1/2", "u ranges from 1/8 to 3/4", 1, "C6b")
arm("A7  switching range 7/8 -> 5/8", R03,
    "switching from 1/8 to 7/8", "switching from 1/8 to 5/8", 1, "C7")
arm("A8  extremal table (0,4,3,1) -> (0,4,2,2)", R03, "(0,4,3,1)", "(0,4,2,2)", 1, "C8b")
arm("A8b second table (3,1,0,4) -> (4,0,1,3)", R03, "(3,1,0,4)", "(4,0,1,3)", 1, "C8b")

# ---- the arm that separates 'bound' from 'transcribed' -------------------
# Only q moves. A certificate carrying a hardcoded 1/2 would stay green; one
# that reads q out of the record must recompute and go red on three checks.
arm("A9  q 1/2 -> 1/3, nothing else", R03,
    "with fixed q=1/2 and r=1/4", "with fixed q=1/3 and r=1/4", 1, "C3a")

# ---- the sign of the FORMULA, not only the numbers ----------------------
# Found by an external reviewer on #461: the first version of the certificate
# bound R03's numbers but evaluated formulas of its own, so flipping a sign in
# the record left all checks green. These two arms are that reviewer's finding,
# kept as controls.
arm("A16 R03's RD formula - -> +", R03,
    "RD=(1-p)q-pr", "RD=(1-p)q+pr", 1, "C3a")
arm("A17 R03's switching formula - -> +", R03,
    "switching=2u-RD", "switching=2u+RD", 1, "C7")

# ---- a verdict needs something to have been read -------------------------
arm("A10 the bound sentence deleted", R03,
    "max(0,RD)<=u<=min(1-p0,p1)", "[sentence removed]", 2, "P-bound")
arm("A11 R03 removed from the tree", R03, None, None, 2, None, drop=True)

# ---- R02's own reproduction channel --------------------------------------
arm("A12 one byte of R02's preserved log", R02, "contrast=5/16", "contrast=5/17", 1, "C1c")
arm("A13 R02's preserved script made to raise", R02,
    "assert copy == authority", "assert copy != authority", 1, "C1b")

# ---- inert controls: an edit the certificate does not bind ---------------
arm("A14 INERT: prose reworded in R03 sect.3", R03,
    "Keep DRAFT/HOLD", "Keep DRAFT / HOLD", 0, None)
arm("A15 INERT: R02 disposition prose reworded", R02,
    "CLAUDE's critique is accepted", "CLAUDE's critique is accepted in full", 0, None)


def run_arm(name, target, old, new, want_rc, want_check, drop, count):
    with tempfile.TemporaryDirectory() as td:
        fx = os.path.join(td, "lane")
        os.makedirs(os.path.join(fx, "reviews"))
        for fn in (R02, R03):
            shutil.copy(os.path.join(LANE, fn), os.path.join(fx, fn))
        shutil.copy(CERT, os.path.join(fx, "reviews", os.path.basename(CERT)))

        if drop:
            os.remove(os.path.join(fx, target))
        elif target is not None:
            path = os.path.join(fx, target)
            text = open(path, encoding="utf-8").read()
            if text.count(old) != count:
                return ("SETUP-ERROR", -1,
                        "anchor %r occurs %d times, expected %d"
                        % (old, text.count(old), count))
            open(path, "w", encoding="utf-8").write(text.replace(old, new))

        proc = subprocess.run(
            [sys.executable, "-I", os.path.join(fx, "reviews", os.path.basename(CERT))],
            capture_output=True, text=True, cwd=td)

    out = proc.stdout + proc.stderr
    fails = re.findall(r"\[FAIL\]\s+(\S+)", out)
    rc_ok = proc.returncode == want_rc
    chk_ok = (want_check is None) or (want_check in fails)
    if want_rc == 0:
        chk_ok = chk_ok and not fails
    verdict = "AS PREDICTED" if (rc_ok and chk_ok) else "NOT AS PREDICTED"
    detail = "rc=%d" % proc.returncode
    if fails:
        detail += ", red: " + ";".join(sorted(set(fails)))
    else:
        detail += ", no red checks"
    return (verdict, proc.returncode, detail)


print("Mutation arms against %s" % os.path.basename(CERT))
print("Subject records are copied into a private fixture per arm; the repository")
print("copies are never written to.")
print()

bad = []
for spec in ARMS:
    verdict, rc, detail = run_arm(*spec)
    name, _, _, _, want_rc, want_check = spec[:6]
    print("%-46s want rc=%d%s" % (name, want_rc,
          (" / red %s" % want_check) if want_check else " / all green"))
    print("%-46s -> %-16s (%s)" % ("", verdict, detail))
    if verdict != "AS PREDICTED":
        bad.append(name)

print()
print("arms: %d | as predicted: %d | not as predicted: %d"
      % (len(ARMS), len(ARMS) - len(bad), len(bad)))
if bad:
    print("NOT AS PREDICTED: " + "; ".join(bad))
sys.exit(1 if bad else 0)
