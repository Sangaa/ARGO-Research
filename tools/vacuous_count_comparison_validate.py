#!/usr/bin/env python3
"""Controls for `vacuous_count_comparison.py`.

A gate step that cannot fail is the defect this family of tools exists to find,
so the detector gets the same treatment as its subjects. Five fixture controls
pin both error directions, and three mutation arms weaken the detector itself
and require this validator to go red -- a validator that stays green while the
detector is broken is not a control.

Exit 0 all controls hold; 1 any control or arm fails; 2 UNVERIFIED.
"""
import ast
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
DETECTOR = HERE / "vacuous_count_comparison.py"

# --------------------------------------------------------------- fixtures
VACUOUS = '''
def check(trials):
    coll = npair = distinct = 0
    bad = []
    for t in trials:
        if t.has_collision:
            coll += 1
            if t.pair_is_ball:
                npair += 1
                if t.sets_differ:
                    distinct += 1
    if distinct != npair:
        bad.append(("duplicates not distinct", distinct, npair))
    return bad
'''

REPAIRED = '''
def check(trials):
    coll = npair = distinct = 0
    bad = []
    for t in trials:
        if t.has_collision:
            coll += 1
            if t.pair_is_ball:
                npair += 1
                if t.sets_differ:
                    distinct += 1
    if coll != len(trials):
        bad.append(("no collision", coll))
    if npair != coll:
        bad.append(("empty population", npair, coll))
    if distinct != npair:
        bad.append(("duplicates not distinct", distinct, npair))
    return bad
'''

CONSTANT_ANCHORED = '''
def check(trials, T):
    hits = misses = 0
    bad = []
    for t in trials:
        if t.ok:
            hits += 1
            if t.deep:
                misses += 1
    if hits != T:
        bad.append(("short", hits, T))
    if misses != hits:
        bad.append(("mismatch", misses, hits))
    return bad
'''

INDEPENDENT = '''
def check(a_items, b_items):
    a = b = 0
    bad = []
    for x in a_items:
        if x:
            a += 1
    for y in b_items:
        if y:
            b += 1
    if a != b:
        bad.append(("populations differ", a, b))
    return bad
'''

NOT_A_GATE = '''
def tally(trials):
    outer = inner = 0
    for t in trials:
        if t.ok:
            outer += 1
            if t.deep:
                inner += 1
    print(f"outer={outer} inner={inner} equal={inner == outer}")
'''

CONTROLS = [
    ("vacuous gate, nested dependence, no anchor", VACUOUS, 1,
     "the defect itself: `distinct` rises only inside the branch that raises "
     "`npair`, and nothing ties either to a quantity that cannot vanish"),
    ("the same gate, repaired by one anchoring assertion", REPAIRED, 0,
     "the repair must be RECOGNISED. A detector that still flags a fixed file "
     "cannot be satisfied, and would be ignored within a week"),
    ("nested counters, outer anchored to a constant", CONSTANT_ANCHORED, 0,
     "anchoring to a literal is the other lawful repair"),
    ("two independent counters compared", INDEPENDENT, 0,
     "no nested dependence, so the comparison can genuinely fail"),
    ("nested counters compared, but not as a failure condition", NOT_A_GATE, 0,
     "a printed observation is not a gate; flagging it would be noise"),
]

# ------------------------------------------------------------------ arms
# (label, substring in the detector, replacement, what it should break)
ARMS = [
    ("anchor test always satisfied",
     "    anchored = set(direct)",
     "    anchored = set(counters)",
     "nothing can ever be flagged, so the vacuous control must stop flagging"),
    ("nested-dependence requirement dropped",
     "            if not dep:\n                continue",
     "            if False:\n                continue",
     "two independent counters compared to each other become a finding, so "
     "that negative control must break"),
    ("failure-condition test dropped",
     "            if not _is_failure_condition(scope, line):\n                continue",
     "            if False:\n                continue",
     "a printed observation becomes a finding, so that negative control breaks"),
]


def run_detector(detector, target_dir):
    p = subprocess.run([sys.executable, "-I", str(detector), str(target_dir)],
                       capture_output=True, text=True, timeout=600)
    return p.returncode, p.stdout + p.stderr


def fixture_dir(td, name, src):
    d = Path(td) / name
    d.mkdir()
    (d / "subject.py").write_text(src, encoding="utf-8")
    return d


def evaluate(detector, label=""):
    """Returns (results, ok) over the five fixture controls."""
    out = []
    with tempfile.TemporaryDirectory() as td:
        for i, (name, src, want, _why) in enumerate(CONTROLS):
            d = fixture_dir(td, f"c{i}", src)
            rc, _ = run_detector(detector, d)
            out.append((name, want, rc, rc == want))
    return out, all(r[3] for r in out)


def main():
    if not DETECTOR.exists():
        print(f"UNVERIFIED: {DETECTOR.name} is not beside this validator. "
              "Nothing was checked, which is not a pass.")
        return 2
    try:
        ast.parse(DETECTOR.read_text(encoding="utf-8"))
    except (OSError, SyntaxError) as exc:
        print(f"UNVERIFIED: {DETECTOR.name} could not be read or parsed: {exc}")
        return 2
    if not CONTROLS or not ARMS:
        print("UNVERIFIED: the control or arm table is empty, so this validator "
              "would pass by having nothing to do.")
        return 2

    print(f"Controls -- {len(CONTROLS)} fixtures against the committed detector")
    print(f"   {'fixture':<52} {'want':>4} {'got':>4}  verdict")
    results, controls_ok = evaluate(DETECTOR)
    for name, want, got, ok in results:
        print(f"   {name:<52} {want:>4} {got:>4}  {'OK' if ok else 'WRONG'}")
    print(f"   all controls hold: {controls_ok}")

    print("\n   why each fixture is in the table")
    for (name, _src, want, why) in CONTROLS:
        print(f"   {name}  (expects exit {want})")
        print(f"      {why}")

    print("\nUNVERIFIED control -- a root that contributes nothing is not a pass")
    with tempfile.TemporaryDirectory() as td:
        empty = Path(td) / "empty"
        empty.mkdir()
        rc_empty, _ = run_detector(DETECTOR, empty)
    rc_missing, _ = run_detector(DETECTOR, Path(td) / "does-not-exist")
    print(f"   empty directory      : exit {rc_empty} (want 2)")
    print(f"   non-existent root    : exit {rc_missing} (want 2)")
    unverified_ok = rc_empty == 2 and rc_missing == 2
    print(f"   both UNVERIFIED: {unverified_ok}")

    print("\nArms -- weaken the detector; this validator must go red")
    src = DETECTOR.read_text(encoding="utf-8")
    arms_ok, arm_rows = True, []
    for label, old, new, expect in ARMS:
        if src.count(old) != 1:
            arm_rows.append((label, "NOT APPLIED", f"anchor occurs {src.count(old)}x"))
            arms_ok = False
            continue
        with tempfile.TemporaryDirectory() as td:
            mutated = Path(td) / "vacuous_count_comparison.py"
            mutated.write_text(src.replace(old, new), encoding="utf-8")
            _rows, still_ok = evaluate(mutated)
        fired = not still_ok
        arm_rows.append((label, "FIRES" if fired else "DID NOT FIRE", expect))
        arms_ok &= fired
    for label, verdict, note in arm_rows:
        print(f"   {label:<36} {verdict}")
        print(f"      expected effect: {note}")

    ok = controls_ok and unverified_ok and arms_ok
    print("\n" + "=" * 72)
    print(f"controls: {controls_ok}   unverified controls: {unverified_ok}   "
          f"arms fired: {sum(1 for r in arm_rows if r[1] == 'FIRES')} of {len(ARMS)}")
    print("RESULT=" + ("PASS  the detector flags the defect, recognises its repair, "
                       "and goes red when weakened"
                       if ok else "FAIL  see above"))
    print("SCOPE: these controls pin the detector's behaviour on five hand-written "
          "shapes and under three weakenings. They do not establish that the one "
          "shape it detects is the only way a gate can be vacuous.")
    print("=" * 72)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
