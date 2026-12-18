#!/usr/bin/env python3
"""Arm for the derived class count in check_unfailable_validate.py.

C132 bought the rule *derive the constant*; it never bought the arm that proves
you did. A derived count and a lucky one pass identically until the table moves.
So move it: add a ninth emitted class code to a COPY of the detector without
touching its printed RESULT word, and the guard must go red. Revert, and it must
go green -- otherwise the guard is not a guard.

Run:  python3 -I check_unfailable_validate_scope_arm.py
Exit 0 = every arm behaved as predicted.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
VALIDATOR = os.path.join(HERE, "check_unfailable_validate.py")
DETECTOR = os.path.join(HERE, "unfailable_assertions.py")

# One real emission site, used as the anchor for the added class.
ANCHOR = 'out.append((ln, "U4", "compares literals only: no program state tested"))'
ADDED = (ANCHOR + '\n            out.append((ln, "U9", '
         '"arm-added ninth class, never reached"))')


def run(detector_src, label):
    with tempfile.TemporaryDirectory() as td:
        fx = os.path.join(td, "tools")
        os.makedirs(fx)
        for name in os.listdir(HERE):
            src = os.path.join(HERE, name)
            if os.path.isfile(src):
                shutil.copy(src, os.path.join(fx, name))
        with open(os.path.join(fx, "unfailable_assertions.py"), "w",
                  encoding="utf-8") as fh:
            fh.write(detector_src)
        proc = subprocess.run(
            [sys.executable, "-I", os.path.join(fx, "check_unfailable_validate.py")],
            capture_output=True, text=True, cwd=td, timeout=900)
    out = proc.stdout + proc.stderr
    m = re.search(r"SCOPE_CLASS_COUNT=(\S+)", out)
    fail = "[FAIL] SCOPE_CLASS_COUNT" in out
    return proc.returncode, (m.group(1) if m else None), fail, out


with open(DETECTOR, encoding="utf-8") as fh:
    BASE = fh.read()

if BASE.count(ANCHOR) != 1:
    print("SETUP-ERROR: emission anchor occurs %d times, expected 1"
          % BASE.count(ANCHOR))
    print("ARM_SETUP=UNVERIFIED  the arm could not be built, so nothing is proven.")
    sys.exit(2)

results = []

rc, state, fail, _ = run(BASE, "control")
results.append(("A1 CONTROL unmutated detector", rc == 0 and state == "OK" and not fail,
                "rc=%s state=%s" % (rc, state)))

grown = BASE.replace(ANCHOR, ADDED)
rc, state, fail, out = run(grown, "ninth class")
hit = re.search(r"emits (\d+) class codes but its RESULT line claims (\d+)", out)
results.append(("A2 a ninth emitted class, RESULT word untouched",
                rc == 1 and fail,
                "rc=%s red=%s %s" % (rc, fail, hit.group(0) if hit else "")))

# A3: grow the class AND the printed word together -- the guard must go green
# again, or it is merely allergic to edits rather than measuring anything.
grown_and_told = grown.replace("eight classes above", "nine classes above")
rc, state, fail, _ = run(grown_and_told, "ninth class, declared")
results.append(("A3 ninth class WITH the RESULT word updated",
                rc == 0 and state == "OK" and not fail,
                "rc=%s state=%s" % (rc, state)))

# A4: a detector that cannot be read at all is UNVERIFIED, never a pass.
rc, state, fail, out = run("", "empty detector")
results.append(("A4 unreadable/empty detector", rc != 0 and "PASS" not in out.split("SCOPE")[0],
                "rc=%s" % rc))

print("Arms for the derived class count in check_unfailable_validate.py")
print()
bad = []
for name, ok, detail in results:
    print("%-48s %-16s (%s)" % (name, "AS PREDICTED" if ok else "NOT AS PREDICTED", detail))
    if not ok:
        bad.append(name)
print()
print("arms: %d | as predicted: %d | not as predicted: %d"
      % (len(results), len(results) - len(bad), len(bad)))
if bad:
    print("NOT AS PREDICTED: " + "; ".join(bad))
sys.exit(1 if bad else 0)
