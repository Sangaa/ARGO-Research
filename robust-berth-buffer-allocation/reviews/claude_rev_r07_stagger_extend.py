#!/usr/bin/env python3
"""
CLAUDE adversarial extension of HORUS's R07 staggered-capacity certificate.

Their certificate reproduces exactly (script and stdout SHA-256 both match) over
n in 1..4, NONDECREASING arrivals in 0..4, p in {1,2}, T in 0..6.

The crack I am testing: the CLAIM is stated for "integer nonnegative arrival
times a_i", with "(nondecreasing in the enumerated grid)" marking the GRID, not
the model. But channel-entry order is FIXED at 1..N independently of arrival
order, and ideal() handles non-monotone arrivals without complaint. So the
claim's stated scope is strictly broader than the tested grid, in a direction
the model explicitly permits.

Four extensions, each against their own unmodified ideal() and simulate():
  A  non-monotone arrivals (a ship arriving later still enters the channel first)
  B  longer horizons: n up to 5
  C  wider arrival range and durations p in {1,2,3}
  D  larger T
"""
from itertools import combinations_with_replacement, product, permutations
import pathlib, sys

# Load HORUS's own ideal() and simulate() UNMODIFIED, from the verbatim copy
# committed beside this file. Resolved against this script's own directory, not
# the working directory -- the first version used a bare relative path and so
# only ran from the scratch folder it was written in, which would have made this
# certificate unreproducible from the repository. A certificate that runs only
# where its author happened to stand is not a certificate.
HERE = pathlib.Path(__file__).resolve().parent
HORUS = HERE / "claude_rev_r07_stagger_horus_probe_copy.py"
src = HORUS.read_text(encoding="utf-8").split("if __name__")[0]
hp = type(sys)("hp")
sys.modules["hp"] = hp
exec(compile(src, str(HORUS), "exec"), hp.__dict__)
ideal, simulate = hp.ideal, hp.simulate

def sweep(label, cases, Ts):
    inst = checks = bad = 0
    first = None
    for a, p in cases:
        for T in Ts:
            S, C, E, kstar = ideal(a, p, T)
            inst += 1
            for k in range(len(a) + 2):
                try:
                    actual = simulate(a, p, T, k)
                except AssertionError as e:
                    bad += 1
                    if first is None: first = (a, p, T, k, f"simulator raised: {e}")
                    continue
                ok = (actual[1] == C) == (k >= kstar)
                if k >= kstar:
                    ok = ok and actual[0] == S and actual[3] == E
                checks += 1
                if not ok:
                    bad += 1
                    if first is None:
                        first = (a, p, T, k, f"kstar={kstar} baselineC={C} actualC={actual[1]}")
    print(f"{label:<52} instances={inst:<7} comparisons={checks:<8} failures={bad}")
    if first:
        print(f"      FIRST COUNTEREXAMPLE: a={first[0]} p={first[1]} T={first[2]} K={first[3]}")
        print(f"      {first[4]}")
    return bad

print("=" * 86)
print("Reproduction of their grid, then four extensions beyond it")
print("=" * 86)
tot = 0

# their grid, re-run through this harness as a control
cases = [(a, p) for n in range(1, 5)
         for a in combinations_with_replacement(range(5), n)
         for p in product((1, 2), repeat=n)]
tot += sweep("CONTROL: their grid (nondecreasing a, p<=2, n<=4)", cases, range(7))

# A: non-monotone arrivals -- the declared-but-untested direction
cases = []
for n in range(2, 5):
    seen = set()
    for base in combinations_with_replacement(range(5), n):
        for perm in set(permutations(base)):
            if perm in seen: continue
            seen.add(perm)
            for p in product((1, 2), repeat=n):
                cases.append((perm, p))
tot += sweep("A: NON-MONOTONE arrivals (all permutations)", cases, range(7))

# B: longer horizon
cases = [(a, p) for a in combinations_with_replacement(range(4), 5)
         for p in product((1, 2), repeat=5)]
tot += sweep("B: n=5, nondecreasing a in 0..3, p<=2", cases, range(6))

# C: wider arrivals and durations
cases = [(a, p) for n in range(1, 4)
         for a in combinations_with_replacement(range(8), n)
         for p in product((1, 2, 3), repeat=n)]
tot += sweep("C: a in 0..7, p in {1,2,3}, n<=3", cases, range(9))

# D: non-monotone AND wider durations
cases = []
for n in (2, 3):
    seen = set()
    for base in combinations_with_replacement(range(6), n):
        for perm in set(permutations(base)):
            if perm in seen: continue
            seen.add(perm)
            for p in product((1, 2, 3), repeat=n):
                cases.append((perm, p))
tot += sweep("D: NON-MONOTONE a in 0..5, p in {1,2,3}, n<=3", cases, range(8))

print()
print("=" * 86)
print(f"TOTAL FAILURES ACROSS ALL EXTENSIONS: {tot}")
print("=" * 86)
# Until 2026-12-18 `tot` was printed and branched on and the run exited 0
# either way, so a counterexample would have been reported to a caller as
# success. Found by tools/check_probes_can_fail.py over the review population
# (#594). The count now reaches the exit code; the numbers above are unchanged.
if tot:
    print()
    print(f"RESULT=COUNTEREXAMPLE -- {tot} failure(s) above. The formula does "
          f"NOT survive every direction pushed here, so the scope wording must "
          f"not be widened on this run.")
    raise SystemExit(1)
if tot == 0:
    print("No counterexample. The formula survives every direction I pushed it,")
    print("including non-monotone arrivals -- the case their stated scope permits")
    print("and their grid never tested. That is a strictly stronger empirical")
    print("footing than the record claims, and the claim's scope wording can now")
    print("match what has actually been checked.")

print()
print("RESULT=SURVIVES -- 0 failures across every extension swept here.")
raise SystemExit(0)
