#!/usr/bin/env python3
"""Falsifier arms for the R49/R50/R51 review.

Part A mutates each round's own probe so one of its assertions *should* fire,
and records whether it does. An arm whose text anchor is not unique is void,
not a finding: an inert mutation reported as a gap is a false finding.

Part B attacks this review's own certificate, because a check that cannot go
red is not a check.

Exit 0 = every arm behaved as predicted. Exit 1 = an arm disagreed.
Exit 2 = UNVERIFIED: the subject tree or the certificate was not found.
"""
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
LANE = os.path.dirname(HERE)
CERT = os.path.join(HERE, "claude_rev_toto_r49_r51.py")

need = [os.path.join(LANE, r, "probe.py") for r in ("R49", "R50", "R51")] + [CERT]
absent = [p for p in need if not os.path.isfile(p)]
if absent:
    print("UNVERIFIED: nothing to mutate, the subject was not found")
    for p in absent:
        print(f"  absent: {p}")
    sys.exit(2)

disagreed = []


def arm(name, rnd, edits, expect_fire, note=""):
    """Apply exact text edits to a copy of `rnd`, run its probe, classify."""
    tmp = tempfile.mkdtemp(prefix="claude_arm_")
    try:
        dst = os.path.join(tmp, rnd)
        shutil.copytree(os.path.join(LANE, rnd), dst)
        path = os.path.join(dst, "probe.py")
        src = open(path, encoding="utf-8").read()
        for old, new in edits:
            n = src.count(old)
            if n != 1:
                print(f"  [VOID] {name}: anchor occurs {n} times, mutation "
                      "inert; this is not a finding about the guard")
                disagreed.append(f"{name}: anchor not unique ({n})")
                return
            src = src.replace(old, new)
        open(path, "w", encoding="utf-8").write(src)
        r = subprocess.run([sys.executable, "-I", "probe.py"], cwd=dst,
                           capture_output=True, text=True)
        fired = r.returncode != 0
        tag = "OK" if fired == expect_fire else "DISAGREES"
        print(f"  [{tag}] {name}: exit={r.returncode} guard_fired={fired} "
              f"predicted={expect_fire}")
        if note:
            print(f"         {note}")
        if fired != expect_fire:
            disagreed.append(f"{name}: fired={fired}, predicted={expect_fire}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


print("CLAUDE falsifier arms | TOTO R49/R50/R51")
print("\n-- Part A: do the rounds' own probes catch a wrong claim?")

print(" R49")
arm("A1 recurrence sign flipped", "R49",
    [("following = current - previous", "following = current + previous")],
    True, "the cycle assertions are real and bite")
arm("A2 stability interval widened to alpha<2", "R49",
    [("stable = alpha > 0 and alpha < 1", "stable = alpha > 0 and alpha < 2")],
    False, "probe prints jury_stable=True for alpha=5/4 and still exits 0: "
           "the column is restated, not tested")
arm("A3 deadbeat predicate inverted", "R49",
    [("deadbeat={1-a == 0}", "deadbeat={1-a != 0}")],
    False, "no assertion covers the printed deadbeat claim")

print(" R50")
arm("B1 one side of the identity moved", "R50",
    [("from_sine = 2 * sin(pi / (4 * delay + 2))",
      "from_sine = 2 * sin(pi / (4 * delay + 3))")],
    True, "the identity assertion bites when the two sides disagree")
arm("B2 both sides moved to a consistent but wrong threshold", "R50",
    [("from_sine = 2 * sin(pi / (4 * delay + 2))",
      "from_sine = 2 * sin(pi / (4 * delay + 6))"),
     ("from_cosine = 2 * cos(delay * pi / (2 * delay + 1))",
      "from_cosine = 2 * cos((delay + 1) * pi / (2 * delay + 3))")],
    False, "exit 0 while printing wrong critical gains: the probe checks an "
           "identity between two expressions, never the threshold. The record "
           "declares this limit; the certificate beside this file supplies the "
           "missing channel")

print(" R51")
arm("C1 model B disclosure inverted", "R51",
    [("def model_b_observed(u):\n    d = u", "def model_b_observed(u):\n    d = 1 - u")],
    True, "the equivalence assertion bites when B's mechanism changes")
arm("C2 both responses forced constant", "R51",
    [("    a1 = d\n    a2 = d", "    a1 = 0\n    a2 = 0"),
     ("    a1 = u\n    a2 = u", "    a1 = 0\n    a2 = 0")],
    False, "exit 0 while the printed observations show disclosure changing "
           "nothing and the printed ATE_A is still 1: the interventional half "
           "shares no state with the observational half")

print("\n-- Part B: can this review's own certificate go red?")


def cert_arm(name, mutate_lane, expect_exit):
    tmp = tempfile.mkdtemp(prefix="claude_cert_")
    try:
        lane = os.path.join(tmp, "lane")
        shutil.copytree(LANE, lane, ignore=shutil.ignore_patterns("reviews"))
        os.makedirs(os.path.join(lane, "reviews"), exist_ok=True)
        shutil.copy2(CERT, os.path.join(lane, "reviews",
                                        os.path.basename(CERT)))
        mutate_lane(lane)
        r = subprocess.run(
            [sys.executable, "-I", os.path.join(lane, "reviews",
                                                os.path.basename(CERT))],
            capture_output=True, text=True)
        tag = "OK" if r.returncode == expect_exit else "DISAGREES"
        print(f"  [{tag}] {name}: exit={r.returncode} predicted={expect_exit}")
        if r.returncode != expect_exit:
            disagreed.append(f"{name}: exit {r.returncode}, "
                             f"predicted {expect_exit}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


cert_arm("D0 untouched copy stays green", lambda lane: None, 0)
cert_arm("D1 subject removed -> UNVERIFIED, never PASS",
         lambda lane: shutil.rmtree(os.path.join(lane, "R50")), 2)


def _corrupt_log(lane):
    p = os.path.join(lane, "R49", "probe.log")
    data = open(p, encoding="utf-8").read().replace("jury_stable=True",
                                                    "jury_stable=False", 1)
    open(p, "w", encoding="utf-8").write(data)


cert_arm("D2 one committed log byte changed -> red", _corrupt_log, 1)


def _break_instrument(lane):
    p = os.path.join(lane, "reviews", os.path.basename(CERT))
    src = open(p, encoding="utf-8").read()
    old = "        if abs(g) >= 1:\n            return False"
    new = "        if abs(g) >= 2:\n            return False"
    assert src.count(old) == 1
    open(p, "w", encoding="utf-8").write(src.replace(old, new))


cert_arm("D3 stability predicate loosened -> controls catch it", 
         _break_instrument, 1)

print(f"\nSUMMARY disagreements={len(disagreed)}")
if disagreed:
    print("FAILED: " + "; ".join(disagreed))
    sys.exit(1)
print("Every arm behaved as predicted. 4 of the 7 subject arms left the "
      "probe green (A2, A3, B2, C2); each is recorded in the review, and "
      "B2 is a limit the record itself declares.")
sys.exit(0)
