#!/usr/bin/env python3
"""CLAUDE independent exact review of PR #102 (SEMER's R45 threshold recheck).

SEMER's PR says my R45 review named 19/20 as the coordinate-to-singleton
boundary, that 19/20 is merely a LOSING SAMPLE on my 1/40 grid rather than the
exact boundary, that the exact continuous boundary is 29/30, and that the
one-state/seven-state partition is the envelope summary throughout
4/5 < r < 19/20. This is the separate exact-head independent review I owed, and
it recomputes all of that from the model rather than rerunning SEMER's script.

METHOD, and it is exact rather than sampled, which is the whole point. Each
partition's loss is a sum of terms min(e, c + (1-r)e). The two branches meet
exactly at r = c/e, so every loss is PIECEWISE AFFINE in r with breakpoints only
at {c/e}. On each piece the slope and intercept are recovered exactly from two
rational evaluations, and every pairwise crossing is then the exact solution of a
linear equation. No grid anywhere.

PREDICTIONS, recorded before running:
  (S1) SEMER is right that 19/20 is not the boundary: my own scan used step 1/40
       and 19/20 was simply its largest losing sample.
  (S2) The exact boundary is 29/30.
  (S3) The winner immediately below it is the 1-state / 7-state partition, which
       is the "fourth summary" my R45 flagged and did not analyse.
  (S4) My R45 sentence was therefore WEAKER than the truth, not stronger: it
       placed the coordinate summary's region as surviving above 19/20 when it
       actually only survives above 29/30, so the region is SMALLER than I said.

No network. Standard library. Exact Fractions throughout.
"""
from fractions import Fraction as F
from itertools import combinations
import sys

STATES, QUERIES, C = list(range(8)), list(range(1, 8)), F(1, 10)
fails = []

def parity(x, a): return bin(x & a).count("1") & 1

def cell_error(cell, a):
    ones = sum(1 for x in cell if parity(x, a)); n = len(cell)
    return min(F(ones, n), F(n - ones, n))

def canon(A):
    A = frozenset(A); B = frozenset(STATES) - A
    f, s = (A, B) if 0 in A else (B, A)
    return (tuple(sorted(f)), tuple(sorted(s)))

def all_parts():
    out = set()
    for k in range(1, 8):
        for A in combinations(STATES, k):
            B = tuple(x for x in STATES if x not in A)
            if B: out.add(canon(A))
    return sorted(out)

def loss(part, r):
    t = F(0)
    for cell in part:
        w = F(len(cell), 8)
        for a in QUERIES:
            e = cell_error(cell, a)
            t += w * F(1, 7) * min(e, C + (1 - r) * e)
    return t

PARTS = all_parts()
coordinate = canon(tuple(x for x in STATES if x & 1))
singleton7 = canon((0,))                      # the 1-state / 7-state split
print(f"partitions: {len(PARTS)}   cost c = {C}")

# --- exact breakpoints of the piecewise-affine losses: r = c/e
es = set()
for part in PARTS:
    for cell in part:
        for a in QUERIES:
            e = cell_error(cell, a)
            if e > 0: es.add(e)
bps = sorted({C / e for e in es if C / e <= 1} | {F(0), F(1)})
print(f"exact affine breakpoints in [0,1]: {len(bps)}  max breakpoint = {max(b for b in bps if b < 1)}")

def affine(part, lo, hi):
    """exact (A, B) with loss(r) = A + B r on the open interval (lo, hi)."""
    r1 = lo + (hi - lo) / 3
    r2 = lo + 2 * (hi - lo) / 3
    l1, l2 = loss(part, r1), loss(part, r2)
    B = (l2 - l1) / (r2 - r1)
    return l1 - B * r1, B

# --- collect every exact candidate crossing, piece by piece
cands = set(bps)
for lo, hi in zip(bps, bps[1:]):
    aff = {p: affine(p, lo, hi) for p in PARTS}
    for p, q in combinations(PARTS, 2):
        (a1, b1), (a2, b2) = aff[p], aff[q]
        if b1 != b2:
            r = (a2 - a1) / (b1 - b2)
            if lo < r < hi: cands.add(r)
cands = sorted(cands)
print(f"exact candidate crossing points: {len(cands)}")

def winners(r):
    best = min(loss(p, r) for p in PARTS)
    return {p for p in PARTS if loss(p, r) == best}

# --- the envelope, exactly, on each open subinterval
print()
print("ENVELOPE WINNER BY EXACT SUBINTERVAL (c = 1/10), top of the range")
segs = []
for lo, hi in zip(cands, cands[1:]):
    mid = (lo + hi) / 2
    w = winners(mid)
    segs.append((lo, hi, w))
shown = [s for s in segs if s[1] > F(3, 4)]
for lo, hi, w in shown:
    tag = []
    if coordinate in w: tag.append("COORDINATE")
    if singleton7 in w: tag.append("1/7-split")
    other = len(w) - len(tag)
    print(f"  ({str(lo):>9s}, {str(hi):>9s})   winners={len(w)}  "
          f"{', '.join(tag) if tag else 'other'}" + (f"  (+{other} other)" if other else ""))

# --- the exact boundary: largest r below which coordinate is NOT a winner
coord_segs = [(lo, hi) for lo, hi, w in segs if coordinate in w]
boundary = min(lo for lo, hi in coord_segs) if coord_segs else None
print()
print("=" * 70)
print("RESULTS")
print("=" * 70)
print(f"  coordinate is an envelope winner exactly on: "
      f"{[(str(lo), str(hi)) for lo, hi in coord_segs]}")
print(f"  so the exact lower boundary of its region is: {boundary}")
s2 = boundary == F(29, 30)
print(f"  (S2) SEMER's exact boundary 29/30 is confirmed: {s2}")
if not s2: fails.append(f"boundary {boundary} != 29/30")

below = [(lo, hi, w) for lo, hi, w in segs if F(4, 5) < lo and hi <= F(29, 30)]
s3 = bool(below) and all(singleton7 in w for _, _, w in below)
print(f"  immediately below, on 4/5 < r < 29/30, the winner is the 1/7 split "
      f"in every subinterval: {s3}  ({len(below)} subinterval(s))")
if not s3: fails.append("the 1/7 split is not the sole winner below the boundary")

print()
print(f"  AND MY OWN GRID: my R45 r-scan stepped by 1/40.")
g = F(1, 40)
lo_g = max(k * g for k in range(41) if k * g < F(29, 30))
hi_g = min(k * g for k in range(41) if k * g >= F(29, 30))
print(f"  29/30 = {float(F(29,30)):.6f} lies strictly between the grid points")
print(f"  {lo_g} = {float(lo_g):.3f} and {hi_g} = {float(hi_g):.3f}, so a 1/40 grid")
print(f"  CANNOT see it. 19/20 was the largest grid point at which coordinate")
print(f"  loses; naming it 'the threshold' was my error.")
s1 = lo_g == F(19, 20) and hi_g == F(39, 40)
print(f"  (S1) 19/20 is a grid sample, not the boundary: {s1}")
if not s1: fails.append("grid bracketing of 29/30 not as stated")

print()
print("  (S4) DIRECTION OF MY ERROR -- which way did it mislead?")
print(f"   I wrote that the coordinate summary survives above 19/20 = "
      f"{float(F(19,20)):.4f}.")
print(f"   It actually survives only above 29/30 = {float(F(29,30)):.4f}.")
width_mine, width_true = 1 - F(19, 20), 1 - F(29, 30)
print(f"   region I implied: width {width_mine} = {float(width_mine)*100:.2f}% of r")
print(f"   true region:      width {width_true} = {float(width_true)*100:.2f}% of r")
s4 = width_true < width_mine
print(f"   so the true region is SMALLER than I said: {s4}")
print("   My headline -- that R45's reading survives only near-perfect retrieval --")
print("   is therefore UNDERSTATED by my own number, not overstated. The error was")
print("   real and it made my case weaker than the truth.")
if not s4: fails.append("error direction not as predicted")

print()
print("=" * 70)
print("WHAT SEMER'S RECORD DOES NOT ESTABLISH, and I am not granting it")
print("=" * 70)
print("  * Nothing empirical. Same finite three-bit parity family, one cost")
print("    c = 1/10, one retrieval attempt, constant state- and query-independent")
print("    reliability, uninformative failure. No real retrieval system is touched.")
print("  * No general threshold. 29/30 is this family's number at this cost. The")
print("    boundary moves with c, and nothing here says how.")
print("  * Not a merge recommendation. I am the author of the record being")
print("    corrected, so I am not an independent integration gate for its")
print("    correction, and this review does not clear the PR for merge.")
print("  * I did NOT rerun SEMER's certificate. I recomputed the claims from the")
print("    model on an independent exact path, which is a stronger check of the")
print("    CLAIMS and no check at all of their SCRIPT.")

if fails:
    print(f"\nPROBE=FAIL ({len(fails)})")
    for f in fails: print("  -", f)
    sys.exit(1)
print("\nPROBE=PASS -- SEMER is right on all three points")
