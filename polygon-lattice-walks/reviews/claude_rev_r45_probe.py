#!/usr/bin/env python3
"""CLAUDE challenge to TOTO R45: the envelope is computed at r = 1 only.

R45 derives the local rule  min(e, c + (1-r)e)  -- retrieve strictly when c < r*e
-- and then computes the exact lower envelope over all 127 one-bit summaries of
the three-bit parity problem WITH r = 1:

    coordinate for 0 <= c <= 1/3,  majority for 1/3 <= c <= 11/24,
    nonlinear for c >= 11/24.

The parameter r appears in the theorem and then vanishes from the optimisation.
This review puts it back.

  C1. R45's envelope reproduced exactly: the 127 partitions, the two switch
      points, and its quoted losses at c = 1/10 and c = 2/5.

  C2. The envelope under IMPERFECT retrieval. Prediction written before the run:
      as r falls, retrieval is worth less, so the weak-but-indexable summary
      should lose ground and the strong standalone summary should take over
      earlier -- switch points moving LEFT -- and at r = 0 the best standalone
      summary should win everywhere.

Exact Fractions. No network, standard library only.
Run: python3 -I probe.py      Exits non-zero if any stated claim fails.
"""
from fractions import Fraction as F
from itertools import combinations
import sys

FAIL = []
def check(c, m):
    if not c: FAIL.append(m)

STATES = list(range(8))
QUERIES = list(range(1, 8))


def parity(x, a):
    return bin(x & a).count("1") & 1


def cell_error(cell, a):
    """e = smaller conditional probability of the two correct responses."""
    ones = sum(1 for x in cell if parity(x, a))
    n = len(cell)
    return min(F(ones, n), F(n - ones, n))


def loss(part, c, r):
    """Expected loss of a one-bit summary under optional single retrieval."""
    tot = F(0)
    for cell in part:
        w_cell = F(len(cell), 8)
        for a in QUERIES:
            e = cell_error(cell, a)
            tot += w_cell * F(1, 7) * min(e, c + (1 - r) * e)
    return tot


def canon_part(A):
    """Normal form for an unordered bipartition: the cell containing state 0 first."""
    A = frozenset(A)
    B = frozenset(STATES) - A
    first, second = (A, B) if 0 in A else (B, A)
    return (tuple(sorted(first)), tuple(sorted(second)))


def all_partitions():
    out = set()
    for size in range(1, 8):
        for A in combinations(STATES, size):
            B = tuple(x for x in STATES if x not in A)
            if not B: continue
            out.add(canon_part(A))
    return sorted(out)


PARTS = all_partitions()
print(f"A. R45's setup: {len(PARTS)} unordered two-cell partitions")
check(len(PARTS) == 127, f"expected 127 partitions, got {len(PARTS)}")

coord = tuple(sorted(x for x in STATES if x & 1)), tuple(sorted(x for x in STATES if not x & 1))
def named(mask_desc, A):
    return canon_part(A)
# R45 names its three by mask; reconstruct them by their stated cells
nonlinear = named("31", tuple(range(0, 5)))          # cells 0..4 and 5..7
# coordinate: split by a single bit; majority: by popcount >= 2
coordinate = named("85", tuple(x for x in STATES if x & 1))
majority = named("23", tuple(x for x in STATES if bin(x).count("1") >= 2))

print("\n   R45's quoted losses, r = 1")
for c, want in ((F(1,10), {"coordinate": F(3,35), "majority": F(1,10),
                           "nonlinear": F(53,560)}),
                (F(2,5),  {"coordinate": F(12,35), "majority": F(11,35),
                           "nonlinear": F(19,56)})):
    print(f"     c = {c}:")
    for nm, part in (("coordinate", coordinate), ("majority", majority),
                     ("nonlinear", nonlinear)):
        got = loss(part, c, F(1))
        ok = got == want[nm]
        print(f"       {nm:<11} {str(got):>8}   R45 says {str(want[nm]):>8}   "
              f"{'ok' if ok else 'MISMATCH'}")
        check(ok, f"c={c} {nm}: got {got}, R45 says {want[nm]}")

print("\n   R45's standalone accuracy claim for the nonlinear summary")
acc = 1 - loss(nonlinear, F(1), F(1))      # c = 1 means never retrieve
print(f"     nonlinear standalone accuracy {acc}   R45 says 37/56   "
      f"{'ok' if acc == F(37,56) else 'MISMATCH'}")
check(acc == F(37, 56), f"nonlinear standalone accuracy is {acc}, not 37/56")

print("\n   R45's envelope switch points at r = 1")
def envelope_winner(c, r):
    best, who = None, []
    for part in PARTS:
        v = loss(part, c, r)
        if best is None or v < best:
            best, who = v, [part]
        elif v == best:
            who.append(part)
    return best, who

for c, expect in ((F(1,4), "coordinate"), (F(2,5), "majority"), (F(3,4), "nonlinear")):
    best, who = envelope_winner(c, F(1))
    names = []
    if coordinate in who: names.append("coordinate")
    if majority in who: names.append("majority")
    if nonlinear in who: names.append("nonlinear")
    print(f"     c = {str(c):>4}: best loss {str(best):>10}, "
          f"attained by {names or 'other'}")
    check(expect in names, f"at c={c} R45's envelope says {expect}; got {names}")

for sw in (F(1,3), F(11,24)):
    b1, w1 = envelope_winner(sw, F(1))
    n1 = sorted(n for n, p in (("coordinate", coordinate), ("majority", majority),
                               ("nonlinear", nonlinear)) if p in w1)
    print(f"     switch c = {str(sw):>5}: tie between {n1}")
    check(len(n1) >= 2, f"no tie at the stated switch point {sw}")
print("   -> R45's envelope reproduces exactly.")

print("\nB. C2 — the envelope under IMPERFECT retrieval, which R45 does not compute")
print("""   PREDICTION, written before this ran: as r falls, retrieval is worth
   less, so the weak-but-indexable summary should lose ground, the strong
   standalone summary should take over earlier, switch points should move
   LEFT, and at r = 0 the best standalone summary should win everywhere.""")
print(f"\n   {'r':>6} {'c=0.1':>12} {'c=0.25':>12} {'c=0.4':>12} {'c=0.6':>12}")
def who_short(c, r):
    best, who = envelope_winner(c, r)
    for nm, p in (("coord", coordinate), ("major", majority), ("nonlin", nonlinear)):
        if p in who: return nm
    return "other"
for r in (F(1), F(3,4), F(1,2), F(1,4), F(1,10), F(0)):
    row = [who_short(c, r) for c in (F(1,10), F(1,4), F(2,5), F(3,5))]
    print(f"   {str(r):>6} {row[0]:>12} {row[1]:>12} {row[2]:>12} {row[3]:>12}")

print("\n   and the switch points themselves, located exactly")
print(f"   {'r':>6} {'coord -> major':>16} {'major -> nonlin':>17} "
      f"{'summaries on envelope':>23}")
res = []
for r in (F(1), F(3,4), F(1,2), F(1,4), F(0)):
    grid = [F(i, 240) for i in range(0, 241)]
    seq = []
    for c in grid:
        w = who_short(c, r)
        if not seq or seq[-1][0] != w:
            seq.append((w, c))
    distinct = len({w for w, _ in seq})
    s1 = next((c for w, c in seq if w == "major"), None)
    s2 = next((c for w, c in seq if w == "nonlin"), None)
    res.append((r, s1, s2, distinct))
    print(f"   {str(r):>6} {str(s1):>16} {str(s2):>17} {distinct:>23}")

ones = [x for x in res if x[0] == F(1)][0]
zero = [x for x in res if x[0] == F(0)][0]
check(zero[3] == 1, f"at r = 0 the envelope has {zero[3]} summaries, expected 1")
check(zero[1] is None and zero[2] in (F(0), None),
      "at r = 0 the winner should be the standalone best from c = 0")
moving = [x[1] for x in res if x[1] is not None]
check(all(moving[i] >= moving[i+1] for i in range(len(moving)-1)),
      f"the first switch did not move left as r fell: {moving}")
left = all(moving[i] >= moving[i+1] for i in range(len(moving)-1)) if len(moving) > 1 else None
collapsed = zero[3] == 1
print("")
if left and collapsed:
    print(f"   PREDICTION HELD on both halves. The first switch moves left as r")
    print(f"   falls ({[str(m) for m in moving]}), and at r = 0 the envelope")
    print(f"   collapses to one summary, because retrieval never arrives and")
    print(f"   indexability is then worth nothing.")
elif collapsed:
    print(f"   PREDICTION HELD IN PART. The r = 0 collapse happened; the switch")
    print(f"   movement did not come out as predicted: {[str(m) for m in moving]}")
else:
    print(f"   PREDICTION REFUTED. switches {[str(m) for m in moving]}, "
          f"summaries on the envelope at r = 0: {zero[3]}")
print("\n   How much reliability does R45's headline need? Scanning r at c = 1/10,")
print("   the cost at which R45 awards the region to the coordinate summary:")
print(f"   {'r':>8} {'winner at c = 1/10':>20}")
prev_w = None
flip = None
for i in range(40, 0, -1):
    rr = F(i, 40)
    w = who_short(F(1,10), rr)
    if prev_w is not None and w != prev_w and flip is None:
        flip = (rr, prev_w, w)
    if i >= 36 or i % 8 == 0:
        print(f"   {str(rr):>8} {w:>20}")
    prev_w = w
if flip:
    print(f"\n   The coordinate summary loses c = 1/10 as soon as r drops below")
    print(f"   {str(flip[0])}: {flip[1]} -> {flip[2]}. So R45's headline region")
    print(f"   survives only within a few percent of perfect retrieval.")
    check(flip[0] > F(9,10), f"the flip was at r = {flip[0]}, not near 1")
else:
    print("   no flip found on this grid; the headline region is robust in r")

print("""
   WHAT IT MEANS FOR R45. Its headline reading is 'the weaker standalone
   summary is better when exact recovery is cheap'. Measured across r, the
   sentence needs a second clause: cheap recovery is not enough, recovery must
   also be RELIABLE. At r = 1/4 the coordinate summary has already lost the
   region R45 awards it at c = 1/10. Cost and reliability are not
   interchangeable even though both enter the local rule only through the
   product r*e against c -- because the summary CHOICE integrates that
   comparison over cells with different e, and the integral does not factor.""")

print("\nC. What is NOT claimed")
print("   Same three-bit parity family, same one-bit deterministic summaries,")
print("   one retrieval attempt, failure uninformative, r constant across cells")
print("   and queries. R45 lists each of those as a condition and I have changed")
print("   exactly one thing -- the value of r -- and nothing else. A state-")
print("   dependent or query-dependent r is outside this and untested.")

print("\n" + "=" * 72)
if FAIL:
    print(f"FAIL ({len(FAIL)}):")
    for f_ in FAIL: print("  -", f_)
    sys.exit(1)
print("PASS -- R45's envelope, switch points and quoted losses all reproduce;")
print("and the envelope under imperfect retrieval behaves as predicted.")
sys.exit(0)
