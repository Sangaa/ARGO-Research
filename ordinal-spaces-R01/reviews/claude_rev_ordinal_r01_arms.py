"""Mutation arms against ordinal-spaces-R01's own ten gates.

The lane's README states, of the four exit codes added on 2026-12-17: "each exit
was mutation-tested by breaking that condition and confirming it goes red". This
file tests that statement instead of accepting it, and extends the same treatment
to the six gates the README does not claim to have tested.

Twelve arms. Each asserts BOTH that the exit goes non-zero AND that the mutation
was not inert -- a named line of the subject's own output must disappear. An arm
that goes red with its output unchanged is reported as RED/UNWITNESSED, and an
arm whose output never moved is reported as an INERT MUTATION, which says
nothing about the guard. Reporting an inert mutation as a missing guard is the
false finding this seat produced on 2026-12-15; the distinction is built in here.

Each arm runs on a throwaway copy. Nothing under the lane is modified.
"""
import os, shutil, subprocess, sys, tempfile

LANE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# (script, the condition the gate asserts, old, new, output line expected to VANISH)
ARMS = [
    ("verify_n6_counterexample.py",
     "the committed matrix yields more than 29 balls",
     "ORDER6 = [(0,5),(2,5),(0,1),(4,5),(1,4),(2,4),(2,3),\n          (0,2),(0,3),(3,4),(1,5),(0,4),(1,3),(3,5),(1,2)]",
     "ORDER6 = [(0,1),(0,2),(0,3),(0,4),(0,5),(1,2),(1,3),\n          (1,4),(1,5),(2,3),(2,4),(2,5),(3,4),(3,5),(4,5)]",
     "REFUTES_AT_N6"),

    ("controls_exhaustive.py",
     "the method agrees with A263511 exhaustively at n = 2..5",
     "        m = 1 << c; out.add(m)",
     "        m = 1 << c",
     "method reproduces A263511"),

    ("controls_exhaustive.py",
     "and EXCEEDS the conjecture at n = 6 -- the opposite-direction condition",
     "conj = {2:3, 3:6, 4:12, 5:19, 6:29, 7:40}",
     "conj = {2:3, 3:6, 4:12, 5:19, 6:99, 7:40}",
     "as the counterexample requires"),

    ("crosscheck_second_witness.py",
     "the blind agent's configurations recount to its claimed totals",
     "((6, AG6, 30), (7, AG7, 41))",
     "((6, AG6, 31), (7, AG7, 41))",
     "my recount: 30   -> MATCH"),

    ("upper_bound_lemmas.py",
     "the nearest-neighbour map has no cycle of length >= 3",
     "        if cn > 2: bad_nn += 1",
     "        if cn >= 2: bad_nn += 1",
     "both maps show only 2-cycles"),

    ("upper_bound_lemmas.py",
     "the farthest map is never injective for odd n",
     "        nn[c] = oth[0]; far[c] = oth[-1]",
     "        nn[c] = oth[0]; far[c] = oth[(c + 1) % len(oth)]",
     "never injective for odd n"),

    ("audit_construction.py",
     "the construction's ball count equals the closed form at every size",
     "    return n*n - n if n % 2 == 0 else n*n - n - 1",
     "    return n*n - n + 1 if n % 2 == 0 else n*n - n - 1",
     "RESULT=PASS"),

    ("audit_exhaustive_families.py",
     "the three families partition the expanded space's balls",
     "        others = sorted((x for x in range(n) if x != c), key=lambda x: rk[(c,x)])",
     "        others = sorted((x for x in range(n) if x != c), key=lambda x: rk[(c,x)], reverse=True)",
     "RESULT=PASS"),

    ("audit_mechanism.py",
     "the per-round gain is exactly 4n+2",
     "        ok_tot = total == 4*n+2",
     "        ok_tot = total == 4*n+3",
     "RESULT=PASS"),

    ("audit_proof_step.py",
     "the proof step's lower bound on the gain holds at every audited size",
     "    gain_ok = total >= len(old_balls) + 4 * n + 2",
     "    gain_ok = total >= len(old_balls) + 4 * n + 3",
     "RESULT=PASS"),

    ("audit_tiebreak_lemma.py",
     "refining a tie never DECREASES the ball count (exhaustive pass, n=3,4)",
     "            reps += 1\n            if b1 < b0:",
     "            reps += 1\n            if b1 <= b0:",
     "RESULT=PASS"),

    ("audit_tiebreak_odd.py",
     "for odd n the forced size-2 collision comes from the NEAREST map",
     "def nearest(d, n, c):  return min((x for x in range(n) if x != c), key=lambda x: d[(c, x)])",
     "def nearest(d, n, c):  return max((x for x in range(n) if x != c), key=lambda x: d[(c, x)])",
     "RESULT=PASS"),
]

# The repair proposed for audit_tiebreak_odd.py in the review record: anchor the
# nearest-pair population to the farthest-map population the file already counts,
# exactly as it already anchors `both` to `coll`. Tested two ways below -- it must
# keep the committed bytes green, and it must go red under the same nearest->
# farthest mutation that the unrepaired file passes.
REPAIR = (
    "audit_tiebreak_odd.py",
    "        if distinct != npair: bad.append((\"duplicates not distinct\", n, distinct, npair))",
    "        if npair != coll: bad.append((\"empty nearest-pair population\", n, npair, coll))\n"
    "        if distinct != npair: bad.append((\"duplicates not distinct\", n, distinct, npair))",
)
BREAK = ("def nearest(d, n, c):  return min((x for x in range(n) if x != c), key=lambda x: d[(c, x)])",
         "def nearest(d, n, c):  return max((x for x in range(n) if x != c), key=lambda x: d[(c, x)])")

def run(script, cwd):
    p = subprocess.run([sys.executable, "-I", script], cwd=cwd,
                       capture_output=True, text=True, timeout=3600)
    return p.returncode, p.stdout + p.stderr

print("Baseline -- every gated script at the committed bytes")
base, scripts = {}, sorted({a[0] for a in ARMS})
for s in scripts:
    rc, out = run(s, LANE)
    base[s] = (rc, out)
    print(f"   {s:<34} exit {rc}   {'green' if rc == 0 else 'RED AT BASELINE'}")
baseline_green = all(rc == 0 for rc, _ in base.values())
print(f"   all green: {baseline_green}")

print("\nArms -- break the gate's own condition; expect non-zero exit AND a moved line")
print(f"   {'script':<34} {'exit':>4} {'witness gone':>13}  verdict")
results = []
for script, gate, old, new, witness in ARMS:
    src = open(os.path.join(LANE, script)).read()
    if src.count(old) != 1:
        results.append((script, gate, None, None,
                        f"NOT APPLIED (anchor occurs {src.count(old)}x)"))
        print(f"   {script:<34} {'-':>4} {'-':>13}  NOT APPLIED")
        continue
    if witness not in base[script][1]:
        results.append((script, gate, None, None, "NOT APPLIED (witness absent at baseline)"))
        print(f"   {script:<34} {'-':>4} {'-':>13}  NOT APPLIED")
        continue
    with tempfile.TemporaryDirectory() as td:
        work = os.path.join(td, "lane")
        shutil.copytree(LANE, work)
        open(os.path.join(work, script), "w").write(src.replace(old, new))
        rc, out = run(script, work)
    gone = witness not in out
    moved = out != base[script][1]
    if rc != 0 and gone:
        v = "FIRES"
    elif rc != 0 and not moved:
        v = "RED/UNWITNESSED"
    elif rc != 0:
        v = "FIRES (other output moved)"
    elif not moved:
        v = "INERT MUTATION -- not a gap"
    else:
        v = "GAP: output moved, exit stayed 0"
    results.append((script, gate, rc, gone, v))
    print(f"   {script:<34} {rc:>4} {str(gone):>13}  {v}")

print("\nWhat each arm aimed at")
for script, gate, rc, gone, v in results:
    print(f"   {script}")
    print(f"      gate: {gate}")
    print(f"      -> {v}")

fired = [r for r in results if r[4].startswith("FIRES")]
gaps = [r for r in results if r[4].startswith("GAP")]
inert = [r for r in results if "INERT" in r[4]]
na = [r for r in results if "NOT APPLIED" in r[4]]
print("\n13. The proposed repair, tested in both directions")
_script, _ro, _rn = REPAIR
_src = open(os.path.join(LANE, _script)).read()
assert _src.count(_ro) == 1, "repair anchor not unique"
_rep = _src.replace(_ro, _rn)
repair_green = repair_red = None
with tempfile.TemporaryDirectory() as td:
    w = os.path.join(td, "a"); shutil.copytree(LANE, w)
    open(os.path.join(w, _script), "w").write(_rep)
    repair_green = run(_script, w)[0]
with tempfile.TemporaryDirectory() as td:
    w = os.path.join(td, "b"); shutil.copytree(LANE, w)
    open(os.path.join(w, _script), "w").write(_rep.replace(BREAK[0], BREAK[1]))
    repair_red = run(_script, w)[0]
print(f"   repair applied, committed behaviour unchanged : exit {repair_green} "
      f"({'still green' if repair_green == 0 else 'BROKE THE BASELINE'})")
print(f"   repair applied + nearest->farthest mutation    : exit {repair_red} "
      f"({'goes RED -- the repair is load-bearing' if repair_red != 0 else 'STILL GREEN -- repair is not a guard'})")
repair_ok = (repair_green == 0 and repair_red != 0)

print("\n" + "=" * 72)
print(f"applied arms: {len(results) - len(na)} of {len(results)}   fired: {len(fired)}   "
      f"gaps: {len(gaps)}   inert: {len(inert)}   not applied: {len(na)}")
if gaps:
    print("GAPS -- a guard that should have gone red and did not:")
    for g in gaps:
        print(f"   {g[0]}: {g[1]}")
ok = (baseline_green and not gaps and repair_ok
      and len(fired) == len(results) - len(na) - len(inert))
print(f"proposed repair load-bearing: {repair_ok}")
print("RESULT=" + ("PASS  every applied, non-inert arm fired" if ok
                   else "FAIL  see the gap and/or the repair result above"))
print("SCOPE: one mutation per gate; the evidence is the exit code plus one named")
print("  output line. This bounds whether these twelve conditions are watched. It")
print("  does not enumerate every condition in the lane, and an INERT verdict is")
print("  a statement about this file's mutation, not about the subject's guard.")
print("=" * 72)
raise SystemExit(0 if ok else 1)
