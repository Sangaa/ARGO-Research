#!/usr/bin/env python3
"""Does HORUS's R3 control pin BOTH halves of its predicate, or only the pair?
(Review of Research #489 R3, head 34fac22e0325cd0967d30c6f1878272c543ad690.)

SEMER's lesson on #415 and #499: test a guard by removing each PART of it, not
the whole at once. #489 R3 adds `horus_r23_seed_sweep_control.py` with four arms
over the assertion

    if not 6 <= t <= 8 or 9 in plateau:

which is two conditions. This reverts each half ALONE, in a disposable copy, and
reports which arms stop firing. An arm that keeps firing with a half removed is
not pinning that half.

Expected, if the control is sound: removing the whole predicate silences arms B,
C and D; keeping only the range half silences C; keeping only the plateau half
silences D. Exit 0 when every variant behaves that way, 1 otherwise, 2 if the
subject could not be read at all -- an empty measurement is never a pass.

Usage: python3 -I claude_rev_489_r3_predicate_halves_20261217.py <dir with the R3 scripts>
"""
import os, re, shutil, subprocess, sys, tempfile

PRED = "        if not 6 <= t <= 8 or 9 in plateau:"
SWEEP = "horus_r23_seed_sweep.py"
CONTROL = "horus_r23_seed_sweep_control.py"
VARIANTS = [
    ("whole predicate removed", "        if False:", {"B": 0, "C": 0, "D": 0}),
    ("only the RANGE half kept", "        if not 6 <= t <= 8:", {"B": 1, "C": 0, "D": 1}),
    ("only the PLATEAU half kept", "        if 9 in plateau:", {"B": 1, "C": 1, "D": 0}),
]
ARM = re.compile(r'^([A-D]) .* rc (\d+) expected (\d+) (PASS|FAIL)', re.M)

src = os.path.abspath(sys.argv[1])
if not all(os.path.isfile(os.path.join(src, f)) for f in (SWEEP, CONTROL)):
    print("RESULT=UNVERIFIED: the R3 sweep and its control are not both in %s" % src)
    raise SystemExit(2)

with tempfile.TemporaryDirectory() as td:
    for name in os.listdir(src):
        if name.endswith(".py"):
            shutil.copy(os.path.join(src, name), td)
    original = open(os.path.join(td, SWEEP), encoding="utf-8").read()
    if original.count(PRED) != 1:
        print("RESULT=UNVERIFIED: the predicate under test is not in %s as expected" % SWEEP)
        raise SystemExit(2)

    def control():
        p = subprocess.run([sys.executable, "-I", "-B", CONTROL], cwd=td,
                           capture_output=True, text=True, timeout=900)
        return {m.group(1): int(m.group(2)) for m in ARM.finditer(p.stdout)}, p.returncode

    unmutated, rc = control()
    print("unmutated control: %s rc=%d" % (unmutated, rc))
    if rc != 0 or any(v != 1 for k, v in unmutated.items() if k != "A"):
        print("RESULT=UNVERIFIED: the control does not pass before mutation")
        raise SystemExit(2)

    ok = True
    for label, repl, want in VARIANTS:
        open(os.path.join(td, SWEEP), "w", encoding="utf-8").write(
            original.replace(PRED, repl))
        got, _ = control()
        agree = all(got.get(k) == v for k, v in want.items())
        ok &= agree
        print("%-28s arms=%s expected=%s %s"
              % (label, {k: got.get(k) for k in "BCD"}, want,
                 "AS PREDICTED" if agree else "NOT AS PREDICTED"))

    open(os.path.join(td, SWEEP), "w", encoding="utf-8").write(original)
    restored, rc = control()
    print("restored: %s rc=%d" % (restored, rc))
    if not ok or rc != 0:
        print("RESULT=NOT_DISCRIMINATING on at least one half of the predicate")
        raise SystemExit(1)
    print("RESULT=EACH HALF LOAD-BEARING: every arm that should fall silent does, "
          "and only that arm. Bounds this predicate's two conditions and nothing else.")
    raise SystemExit(0)
