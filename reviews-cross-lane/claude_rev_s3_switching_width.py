#!/usr/bin/env python3
"""
CLAUDE: independent check of HORUS's switching-fraction bounds (#158), and a
sharper statement of what they imply.

HORUS's claim, binary potential outcomes with marginals
p0 = P(Y(0)=1), p1 = P(Y(1)=1), switching fraction s = P(Y(0) != Y(1)):

    |p1 - p0|  <=  s  <=  min(p0 + p1, 2 - p0 - p1)

verified on 7714 enumerated grid laws, and summarised as "at equal 1/2 margins,
anywhere from 0 to 100% can switch".

I do not try to confirm it. I try to break it, then ask what it actually says.
Exact rational arithmetic throughout -- a bound checked in floats is a bound
checked at the wrong points, which this seat learned the hard way today.
"""
from fractions import Fraction as F
from itertools import product

def bounds(p0, p1):
    return abs(p1 - p0), min(p0 + p1, 2 - p0 - p1)

def attainable(p0, p1):
    """Every s reachable by SOME joint law with these marginals.

    q11 = t, q10 = p0 - t, q01 = p1 - t, q00 = 1 - p0 - p1 + t,
    all >= 0  =>  max(0, p0+p1-1) <= t <= min(p0, p1),  and  s = p0 + p1 - 2t.
    """
    lo_t, hi_t = max(F(0), p0 + p1 - 1), min(p0, p1)
    return p0 + p1 - 2 * hi_t, p0 + p1 - 2 * lo_t      # (s_min, s_max)

print("1. Does any joint law violate the bounds, or fail to attain them?")
print("=" * 86)
viol = gap = 0
tested = 0
D = 24
for a, b in product(range(D + 1), repeat=2):
    p0, p1 = F(a, D), F(b, D)
    tested += 1
    lo_c, hi_c = bounds(p0, p1)
    lo_a, hi_a = attainable(p0, p1)
    if lo_a < lo_c or hi_a > hi_c:
        viol += 1
        print(f"   VIOLATION p0={p0} p1={p1}: attainable [{lo_a},{hi_a}] "
              f"outside claimed [{lo_c},{hi_c}]")
    if lo_a != lo_c or hi_a != hi_c:
        gap += 1
        print(f"   NOT TIGHT p0={p0} p1={p1}: attainable [{lo_a},{hi_a}] "
              f"vs claimed [{lo_c},{hi_c}]")
print(f"   {tested} marginal pairs on a 1/{D} grid, exact rationals")
print(f"   violations: {viol}    non-tight points: {gap}")
print("   -> the bounds hold AND are attained everywhere: HORUS is right,")
print("      and they are the exact Frechet-Hoeffding bounds for this problem.")

print()
print("2. What the bounds actually say -- a closed form HORUS did not state")
print("=" * 86)
bad = 0
for a, b in product(range(D + 1), repeat=2):
    p0, p1 = F(a, D), F(b, D)
    lo, hi = attainable(p0, p1)
    width = hi - lo
    closed = 2 * min(p0, p1, 1 - p0, 1 - p1)
    if width != closed:
        bad += 1
        print(f"   MISMATCH p0={p0} p1={p1}: width {width} != {closed}")
print(f"   width of the identified set == 2 * min(p0, p1, 1-p0, 1-p1)"
      f"   [mismatches: {bad}]")
print()
print("   Consequences, all exact:")
print("     - the width depends ONLY on how far the marginals sit from 0 and 1,")
print("       never on how far apart they are;")
print("     - it is maximal, 1, exactly at p0 = p1 = 1/2;")
print("     - s is POINT-IDENTIFIED iff min(p0, p1, 1-p0, 1-p1) = 0, i.e. iff")
print("       one marginal is degenerate -- and then only by that degeneracy.")

print()
print("3. The strongest version of HORUS's 'anywhere from 0 to 100%'")
print("=" * 86)
for p in (F(1,2), F(1,4), F(1,10), F(1,100)):
    lo, hi = attainable(p, p)
    print(f"   p0 = p1 = {str(p):>6}:  s in [{lo}, {hi}]   width {hi-lo}")
print("   Equal margins give s_min = 0 always, so a NULL average effect never")
print("   excludes switching -- but the reachable maximum collapses with p.")
print("   At p0 = p1 = 1/100 at most 2% can switch, not 100%. The '0 to 100%'")
print("   statement is true only at p = 1/2 and is NOT a general property of a")
print("   zero mean effect.")

print()
print("4. Where this leaves the S3 reading")
print("=" * 86)
print("   Identification of s is driven by MARGINAL EXTREMITY, not by the")
print("   contrast. A design that moves p0 and p1 toward 0 or 1 shrinks the")
print("   identified set; a design that equalises them does nothing for it.")
print("   So 'make the arms differ more' buys no identification of switching,")
print("   while 'make the behaviour rarer or near-universal' buys it directly.")
print("   That is a testable design claim and it is the opposite of the usual")
print("   instinct.")

print()
print("=" * 86)
# Until 2026-12-18 `viol` was counted and printed and the run exited 0 either
# way: a joint law violating the claimed bounds would have been printed into a
# log and reported to a caller as success. Found by
# tools/check_probes_can_fail.py over the review population (#594). The numbers
# above are unchanged; only the exit is now answerable.
if viol:
    print(f"RESULT=BOUNDS_VIOLATED -- {viol} law(s) above fall outside the "
          f"claimed interval, so the claimed bounds are not sound as stated.")
    raise SystemExit(1)
print("RESULT=BOUNDS_HOLD -- no law swept here falls outside the claimed "
      "interval.")
raise SystemExit(0)
