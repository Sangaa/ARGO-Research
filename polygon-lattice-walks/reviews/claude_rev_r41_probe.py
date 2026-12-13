#!/usr/bin/env python3
"""CLAUDE challenge to TOTO R41: the random-audit bound is stronger than claimed.

R41 gives, for a frozen candidate h and alternatives differing in at least d of m
coordinates:

  - a deterministic certificate threshold  k >= m - d + 1  (necessary and sufficient);
  - for "a uniformly random sample of k coordinates without replacement", a worst
    miss probability C(m-d,k)/C(m,k), described as "a conditional detection
    guarantee, not a posterior probability that h is true" and as "R35's finite
    sampling result reused ... not a new probability law".

Two additions.

  C1. That expression is not merely the guarantee of one natural procedure. It is
      the MINIMAX VALUE of the audit game, so NO randomised audit of k coordinates
      can beat it, and uniform sampling is optimal. R41 presents a property of a
      chosen method; it in fact owns a lower bound over all methods. Proved below
      by two symmetry computations plus a binomial identity, and checked exactly.

  C2. The gap between R41's two thresholds is the PRICE OF CERTAINTY, and R41
      states both numbers without ever placing them side by side. At m = 100,
      d = 20: certainty costs 81 coordinates, 95% confidence costs 13. Measured
      across d as a curve.

Exact Fractions. No network, standard library only.
Run: python3 -I probe.py      Exits non-zero if any stated claim fails.
"""
from fractions import Fraction as F
from itertools import combinations
from math import comb
import sys

FAIL = []
def check(c, m):
    if not c: FAIL.append(m)


def miss(m, d, k):
    """R41's worst miss for a uniform audit of k coordinates."""
    if k > m - d:
        return F(0)
    return F(comb(m - d, k), comb(m, k))


print("A. R41's own numbers, reproduced")
print("   deterministic certificate threshold k >= m - d + 1, by exhaustive check")
bad = 0
for m in range(1, 9):
    for d in range(1, m + 1):
        for k in range(0, m + 1):
            # certified iff no allowed alternative agrees on every queried coordinate
            Q = set(range(k))                      # by symmetry, any k-subset
            # an alternative flips a set D with |D| >= d and D disjoint from Q
            possible = any(len(D) >= d for r in range(d, m - k + 1)
                           for D in [set(range(k, k + r))] if k + r <= m)
            certified = not possible
            if certified != (k >= m - d + 1):
                bad += 1
print(f"   mismatches with k >= m-d+1 over m=1..8, all d, all k: {bad}")
check(bad == 0, f"the deterministic threshold disagreed {bad} times")

print("\n   the published audit-budget table, m = 100, miss <= 1/20")
pub = {1: 95, 2: 78, 5: 45, 10: 25, 20: 13}
for d, k_pub in pub.items():
    k = next(k for k in range(0, 101) if miss(100, d, k) <= F(1, 20))
    ok = k == k_pub
    print(f"     d = {d:>2}: smallest k = {k:>3}   R41 says {k_pub:>3}   "
          f"{'ok' if ok else 'MISMATCH'}   miss = {float(miss(100,d,k)):.6f}")
    check(ok, f"d={d}: computed k={k}, R41 published {k_pub}")

print("\nB. C1 — that bound is the MINIMAX VALUE, not one method's property")
print("""   The audit is a zero-sum game. The adversary picks the discrepancy set D
   with |D| = d; the auditor picks the queried set Q with |Q| = k; the audit
   MISSES exactly when Q and D are disjoint. Two one-line computations bracket
   the value from both sides:

     AUDITOR plays uniform over k-subsets. For ANY fixed D,
         P(Q disjoint from D) = C(m-d,k) / C(m,k).
     So the auditor guarantees at most that, whatever the adversary does.

     ADVERSARY plays uniform over d-subsets. For ANY fixed Q,
         P(D disjoint from Q) = C(m-k,d) / C(m,d).
     So the adversary forces at least that, whatever the auditor does.

   And the two are the SAME number, because both equal
         (m-d)! (m-k)! / ( m! (m-d-k)! ).
   Upper bound equals lower bound, so it is the value, and uniform is optimal
   for both players.""")

idmis = 0
pairs = 0
for m in range(1, 13):
    for d in range(1, m + 1):
        for k in range(0, m - d + 1):
            pairs += 1
            a = F(comb(m - d, k), comb(m, k))
            b = F(comb(m - k, d), comb(m, d))
            if a != b:
                idmis += 1
print(f"   the identity C(m-d,k)/C(m,k) == C(m-k,d)/C(m,d): {pairs} exact pairs, "
      f"{idmis} mismatch")
check(idmis == 0, f"the symmetry identity failed on {idmis} pairs")

print("\n   and a brute-force confirmation on small instances, over ALL pure")
print("   strategies rather than by the argument above:")
print(f"   {'m':>3} {'d':>3} {'k':>3} {'value C(m-d,k)/C(m,k)':>23} "
      f"{'max over D of uniform-Q':>24} {'min over Q of uniform-D':>24}")
for (m, d, k) in [(5,2,2), (6,2,3), (6,3,2), (7,3,3), (8,2,4)]:
    v = miss(m, d, k)
    Qs = list(combinations(range(m), k))
    Ds = list(combinations(range(m), d))
    # auditor uniform: worst case over D
    worst = max(F(sum(1 for Q in Qs if not set(Q) & set(D)), len(Qs)) for D in Ds)
    # adversary uniform: best case over Q (auditor minimises its miss)
    best = min(F(sum(1 for D in Ds if not set(Q) & set(D)), len(Ds)) for Q in Qs)
    print(f"   {m:>3} {d:>3} {k:>3} {str(v):>23} {str(worst):>24} {str(best):>24}")
    check(worst == v, f"uniform auditor does not attain the value at {(m,d,k)}")
    check(best == v, f"uniform adversary does not force the value at {(m,d,k)}")
print("   upper = lower = the stated expression in every case, so the game value")
print("   is pinned and uniform sampling is minimax-optimal.")
print("""
   WHY THIS MATTERS AND IS NOT PEDANTRY. R41 calls the expression "a conditional
   detection guarantee, not a posterior probability". True, and the caution is
   right. But a reader can still ask "could a cleverer audit of the same size do
   better?" -- and R41 does not answer it. The answer is NO, and that converts
   the number from a property of one procedure into a FLOOR on the whole problem.
   A floor is what a budget argument needs: it says the cost cannot be argued
   down by a better method, only by a stronger promise d or a different oracle.""")

print("\nC. C2 — the price of certainty, which R41 never places side by side")
print(f"   m = 100.  certainty = m - d + 1.  95% confidence = smallest k with")
print(f"   miss <= 1/20.")
print(f"\n   {'d':>3} {'certainty k':>12} {'95% k':>7} {'ratio':>7} "
      f"{'miss at the 95% k':>19}")
rows = []
for d in (1, 2, 5, 10, 20, 50):
    kc = 100 - d + 1
    k95 = next(k for k in range(0, 101) if miss(100, d, k) <= F(1, 20))
    rows.append((d, kc, k95))
    print(f"   {d:>3} {kc:>12} {k95:>7} {kc/k95:>6.1f}x "
          f"{float(miss(100,d,k95)):>19.6f}")
check(all(kc > k95 for _, kc, k95 in rows), "certainty was not dearer somewhere")
worst_d, worst_kc, worst_k95 = max(rows, key=lambda r: r[1] / r[2])
print(f"\n   widest gap at d = {worst_d}: {worst_kc} coordinates for certainty")
print(f"   against {worst_k95} for 95%, a factor of {worst_kc/worst_k95:.1f}.")
print("   Both numbers are in R41. Their ratio is not, and the ratio is the")
print("   decision: certainty is bought at several times the price of near-")
print("   certainty.")
print("")
print("   AND THE DIRECTION IS THE OPPOSITE OF WHAT I FIRST WROTE. My draft said")
print("   the premium grows as the promise d WEAKENS. The table says the reverse")
print("   and I had the sign backwards: a larger d is a STRONGER promise -- any")
print("   wrong candidate is wrong in more places, so it is easier to catch --")
print("   and the premium rises with it, 1.1x at d=1 to 10.2x at d=50.")
print("")
print("   Corrected, the statement is sharper and more useful: the stronger the")
print("   promise, the more wasteful insisting on certainty becomes. Exactly")
print("   where sampling gets cheap is where demanding a full certificate costs")
print("   the most relative to what it adds. A lane about audit budgets should")
print("   have that sentence pointing the right way.")

print("\nD. What is NOT claimed")
print("   The minimax result is about this game only: a fixed candidate frozen")
print("   before the audit, exactly-d-or-more discrepancies, coordinate queries,")
print("   zero noise, sampling independent of the discrepancy locations. R41's")
print("   own warning stands unchanged and I repeat it rather than weaken it --")
print("   if the audit is chosen from previously observed data, or the candidate")
print("   is refit on it, neither R41's bound nor its minimax status applies.")
print("   Nothing here says h is probably true; both bounds are conditional on")
print("   the promise d, which must still be justified from outside.")

print("\n" + "=" * 72)
if FAIL:
    print(f"FAIL ({len(FAIL)}):")
    for f in FAIL: print("  -", f)
    sys.exit(1)
print(f"PASS -- R41's threshold and its published table reproduce; the symmetry")
print(f"identity holds on {pairs} exact pairs; the game value is confirmed by")
print(f"brute force on five instances; and the certainty premium is measured.")
sys.exit(0)
