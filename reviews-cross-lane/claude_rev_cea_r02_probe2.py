#!/usr/bin/env python3
"""
Refinement. Two questions the first pass raised.

Q1 Is TV's non-monotonicity in frame coverage real, or an artifact of integer
   frame sizes? Sweep every attainable integer frame pair instead of a
   percentage grid, so discreteness cannot hide or invent the effect.

Q2 Where exactly does the undercovered TRUE world N=200 become
   indistinguishable, to an analyst who ASSUMES a full frame, from the
   N=100 world? That analyst compares the observed J against the c=1 laws.
   Two separate thresholds:
     c_mean : E[J | N=200, coverage c] crosses E[J | N=100, full frame]
     c_lik  : the N=200/coverage-c law becomes closer in TV to the
              N=100 FULL-FRAME law than to the N=200 full-frame law
   c_lik is the decision-relevant one: past it the whole distribution,
   not just its mean, mimics the wrong world.
"""
from fractions import Fraction
from math import comb

M, n = 80, 5

def hyper(F):
    tot = comb(F, n)
    return [Fraction(comb(M, j) * comb(F - M, n - j), tot) for j in range(n + 1)]

def tv(p, q): return sum(abs(a - b) for a, b in zip(p, q)) / 2
def ev(p):    return sum(j * p[j] for j in range(n + 1))

FULL_A, FULL_B = hyper(100), hyper(200)     # N=100 and N=200, complete frame
TV_FULL = tv(FULL_A, FULL_B)
print(f"full-frame TV = {float(TV_FULL):.6f}   E[J|100]={float(ev(FULL_A)):.4f}  "
      f"E[J|200]={float(ev(FULL_B)):.4f}")

print("\n" + "=" * 70)
print("Q1  TV over EVERY attainable integer frame pair")
print("=" * 70)
# unregistered present: u_A in [0,20] for N=100, u_B in [0,120] for N=200.
# Coverage c ties them: u_A = round(20c), u_B = round(120c). Sweep c finely and
# also report the exact integer pairs, so rounding is visible not hidden.
seen, peak, peak_at = {}, Fraction(0), None
for k in range(0, 2001):
    c = Fraction(k, 2000)
    uA, uB = round(c * 20), round(c * 120)
    if (uA, uB) in seen: continue
    t = tv(hyper(M + uA), hyper(M + uB))
    seen[(uA, uB)] = (c, t)
    if t > peak: peak, peak_at = t, (c, uA, uB)
print(f"distinct attainable integer frame pairs: {len(seen)}")
print(f"TV maximum over all of them = {float(peak):.6f} at c={float(peak_at[0]):.3f} "
      f"(frames {M+peak_at[1]} and {M+peak_at[2]})")
print(f"TV at full coverage        = {float(TV_FULL):.6f}  (frames 100 and 200)")
# Until 2026-12-18 this printed the boolean, the paragraph below printed "So
# the non-monotonicity is REAL" whatever the boolean was, and the run exited 0
# either way -- a conclusion asserted independently of the measurement meant to
# support it. Found by tools/check_probes_can_fail.py over the review
# population (#594). The flag makes the paragraph conditional and the exit
# answerable.
_nonmonotone = bool(peak > TV_FULL)
print(f"=> maximum is strictly above full coverage: {_nonmonotone}")
print(f"   excess = {float(peak - TV_FULL):+.6f}")
if _nonmonotone:
    print("\n   So the non-monotonicity is REAL, not a rounding artifact: partial")
    print("   undercoverage of the unregistered stratum can make the two worlds")
    print("   MORE separable, because it shrinks the large-N frame proportionally")
    print("   more than the small-N one. TV is therefore not a safety margin --")
    print("   it can improve while the inference gets worse. Q2 shows that.")
else:
    print("\n   The non-monotonicity is NOT shown by this sweep, so the reading")
    print("   that followed it here does not apply to this run.")

print("\n" + "=" * 70)
print("Q2  where the undercovered true world mimics the wrong world")
print("=" * 70)
print(f"{'cov':>6} {'frame':>6} {'E[J|200,c]':>11} {'TV to 100-full':>15} {'TV to 200-full':>15} {'mimics':>8}")
c_mean = c_lik = None
for k in range(100, -1, -1):
    c = Fraction(k, 100)
    uB = round(c * 120)
    q = hyper(M + uB)
    e = ev(q)
    d100, d200 = tv(q, FULL_A), tv(q, FULL_B)
    if c_mean is None and e >= ev(FULL_A): c_mean = c
    if c_lik is None and d100 < d200:      c_lik = c
    if k % 10 == 0 or k in (15, 25, 5):
        print(f"{float(c)*100:>5.0f}% {M+uB:>6} {float(e):>11.4f} {float(d100):>15.4f} "
              f"{float(d200):>15.4f} {'YES' if d100 < d200 else '':>8}")
print(f"\nc_mean : E[J] of the undercovered N=200 world reaches the N=100 "
      f"full-frame mean at coverage <= {float(c_mean)*100:.0f}%")
print(f"c_lik  : the undercovered N=200 law is closer to the N=100 FULL-FRAME law")
print(f"         than to its own full-frame law at coverage <= {float(c_lik)*100:.0f}%")
print(f"\nAt c = {float(c_lik)*100:.0f}% coverage the full-frame TV is still "
      f"{float(seen[(round(c_lik*20), round(c_lik*120))][1]):.4f} "
      f"({float(seen[(round(c_lik*20), round(c_lik*120))][1]/TV_FULL)*100:.0f}% of full) --")
print("information is nearly intact while the ANSWER has flipped. The two")
print("failures are different: D(a) scores information, and frame undercoverage")
print("is misspecification. A design can score high on D(a) and still return a")
print("confidently wrong N.")

print()
print("=" * 86)
if not _nonmonotone:
    print("RESULT=NOT_SHOWN -- the swept maximum is NOT strictly above the")
    print("  full-coverage value, so Q1's non-monotonicity is not demonstrated")
    print("  by this run.")
    raise SystemExit(1)
print("RESULT=SHOWN -- the swept maximum is strictly above full coverage, "
      "which is what Q1 asked.")
raise SystemExit(0)
