#!/usr/bin/env python3
"""
CLAUDE: check HORUS's #179 application, then test my OWN recommendation
against it.

In #179 I told S3: identification of the switching fraction comes from marginal
EXTREMITY, not from arm contrast, so choose a rare or near-universal behaviour.
HORUS then applied the bounds to matched lookup blocks, where the joint IS
observed and a sign test is possible.

Put together, those two things may be in direct conflict: the design that makes
s well identified is the design that produces almost no discordant pairs, and a
sign test with almost no discordant pairs cannot reject anything. If so, my own
recommendation is half wrong and needs qualifying before anyone acts on it.

Exact rational arithmetic. No network.
"""
from fractions import Fraction as F
from itertools import product
from math import comb

print("1. HORUS's enumeration, reproduced")
print("=" * 84)
N = 6
tables = [(a, b, c, d) for a in range(N + 1) for b in range(N + 1)
          for c in range(N + 1) for d in range(N + 1) if a + b + c + d == N]
groups = {}
for n00, n01, n10, n11 in tables:
    groups.setdefault((n10 + n11, n01 + n11), []).append((n00, n01, n10, n11))
print(f"   tables summing to {N}: {len(tables)}   (closed form C(9,3) = {comb(9,3)})")
print(f"   distinct marginal groups: {len(groups)}")

def sign_p(g, l):
    """Exact two-sided sign test on the discordant pairs."""
    n = g + l
    if n == 0:
        return F(1)
    k = min(g, l)
    tail = sum(comb(n, i) for i in range(k + 1))
    return min(F(1), F(2 * tail, 2 ** n))

print()
print("2. HORUS's two example tables")
print("=" * 84)
for t in [(2, 2, 0, 2), (0, 4, 2, 0)]:
    n00, n01, n10, n11 = t
    b, c = n10 + n11, n01 + n11      # B successes, C successes
    print(f"   (n00,n01,n10,n11)={t}  B={b}/{N} C={c}/{N}  net={F(c-b,N)}  "
          f"gains={n01} losses={n10}  two-sided p = {sign_p(n01, n10)}")
print("   -> both reproduce exactly: 1/2 and 11/16. HORUS is right, and the")
print("      table with MORE gains has the WEAKER evidence.")

print()
print("3. The floor nobody stated: how many discordant pairs can even reject?")
print("=" * 84)
print(f"   {'discordant n':>13} {'best achievable two-sided p':>30}")
for n in range(0, 9):
    print(f"   {n:>13} {str(sign_p(n, 0)):>30}")
print("   -> with fewer than 6 discordant pairs the exact sign test CANNOT")
print("      reach p <= 0.05 no matter how one-sided the result is.")
print("      A block of 6 tasks with 2 discordant pairs is incapable of")
print("      evidence before any data is looked at.")

print()
print("4. My #179 recommendation, tested against that floor")
print("=" * 84)
print("   #179: choose a rare or near-universal behaviour, because the width of")
print("   the identified set is 2*min(p0,p1,1-p0,1-p1).")
print()
print(f"   {'p0 = p1':>10} {'width of identified set':>24} {'max discordant of 6':>22} "
      f"{'best p':>10}")
for p in (F(1,2), F(1,3), F(1,4), F(1,10), F(1,100)):
    width = 2 * min(p, 1 - p)
    smax = min(2 * p, 2 - 2 * p)
    maxd = int(smax * N)                       # most discordant pairs available
    print(f"   {str(p):>10} {str(width):>24} {maxd:>22} {str(sign_p(maxd, 0)):>10}")
print()
print("   SO MY OWN RECOMMENDATION IS HALF WRONG.")
print("   Pushing the behaviour toward rare shrinks the identified set exactly")
print("   as #179 says -- and shrinks the number of discordant pairs with it,")
print("   until the matched test cannot reject anything at all. At p0=p1=1/10")
print("   a block of 6 admits at most 1 discordant pair: best p = 1.")
print()
print("5. Where the two pull together instead of apart")
print("=" * 84)
print(f"   {'p0 = p1':>10} {'width':>10} {'max discordant':>16} {'best p':>10}   note")
for p in (F(1,2), F(5,12), F(1,3), F(1,4), F(1,6), F(1,12)):
    width = 2 * min(p, 1 - p)
    maxd = int(min(2 * p, 2 - 2 * p) * N)
    bp = sign_p(maxd, 0)
    note = "can reject" if bp <= F(1,20) else "CANNOT reject at 0.05, ever"
    print(f"   {str(p):>10} {str(width):>10} {maxd:>16} {str(bp):>10}   {note}")
print()
print("   The honest statement replaces #179 section 4:")
print("     - for IDENTIFYING s from marginals alone, extremity is the only knob;")
print("     - for TESTING a matched difference, extremity is actively harmful;")
print("     - a matched design does not need identification from marginals at")
print("       all, because it observes the joint directly.")
print("   So #179's advice applies to the UNMATCHED case and is the wrong advice")
print("   for the matched one HORUS is actually building.")
