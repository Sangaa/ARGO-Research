#!/usr/bin/env python3
"""The exit-1 path #489 R3 declares untested, exercised.

R3 §2 states: "Not tested: the exit-1 path of this script is not exercised by a
control, because the ratio cannot be set without editing the measurement."

A reviewer can edit it. Two arms, each changing ONE thing in a disposable copy of
horus_r23_per_node_time.py and leaving the measurement itself alone:

  P1  the threshold constant 0.40 -> 0.01, same measured ratios
  P2  the comparison direction, r < 0.40 -> r > 0.40

Both must exit 1 and print the claim as False. This does not re-measure the
ratio and says nothing about its value; it establishes only that the script
reports a violated claim instead of passing silently.

Usage: python3 -I claude_rev_489_r3_exit_path_20261217.py <dir with the R3 scripts>
"""
import os, shutil, subprocess, sys, tempfile

SUBJ = "horus_r23_per_node_time.py"
PRED = "    ok = all(r < 0.40 for r in ratios)"
ARMS = [("P1 threshold 0.40 -> 0.01", "    ok = all(r < 0.01 for r in ratios)"),
        ("P2 direction r < 0.40 -> r > 0.40", "    ok = all(r > 0.40 for r in ratios)")]

src = os.path.abspath(sys.argv[1])
if not os.path.isfile(os.path.join(src, SUBJ)):
    print("RESULT=UNVERIFIED: %s is not in %s" % (SUBJ, src))
    raise SystemExit(2)

with tempfile.TemporaryDirectory() as td:
    for name in os.listdir(src):
        if name.endswith(".py"):
            shutil.copy(os.path.join(src, name), td)
    text = open(os.path.join(td, SUBJ), encoding="utf-8").read()
    if text.count(PRED) != 1:
        print("RESULT=UNVERIFIED: the predicate under test is not in %s as expected" % SUBJ)
        raise SystemExit(2)

    def run(name):
        p = subprocess.run([sys.executable, "-I", "-B", name], cwd=td,
                           capture_output=True, text=True, timeout=900)
        return p.returncode, p.stdout.strip()

    rc0, out0 = run(SUBJ)
    print("unmutated            rc=%d  %s" % (rc0, out0))
    if rc0 != 0:
        print("RESULT=UNVERIFIED: the unmutated claim does not hold on this machine, "
              "so a failing arm would prove nothing")
        raise SystemExit(2)

    ok = True
    for label, repl in ARMS:
        arm = "arm_" + label.split()[0].lower() + ".py"
        open(os.path.join(td, arm), "w", encoding="utf-8").write(text.replace(PRED, repl))
        rc, out = run(arm)
        fired = rc == 1 and out.endswith("False")
        ok &= fired
        print("%-20s rc=%d  %s  %s" % (label, rc, out,
                                       "AS PREDICTED" if fired else "NOT AS PREDICTED"))
    if not ok:
        print("RESULT=EXIT-1 PATH NOT ESTABLISHED")
        raise SystemExit(1)
    print("RESULT=EXIT-1 PATH REACHABLE AND REPORTED. R3's declared gap is closed. "
          "Note: the printed sentence names 0.40 as a string literal, so under P1 it "
          "reads 'below 0.40' while 0.01 was the threshold actually tested.")
    raise SystemExit(0)
