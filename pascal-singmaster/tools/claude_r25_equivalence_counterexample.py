#!/usr/bin/env python3
"""
R25: the counterexample that destroys R24's central claim, verified here.

R24 asserted that W = 0 is EXACTLY the condition _diff = 0, and built an
unconditional exclusion of t != +-1 (mod 6) on top of it. THOTH/TOTO and HORUS
produced counterexamples within the hour. They are right.

W is 24/t times the coefficient of Q^(2t-2) in the endpoint polynomial, not the
polynomial. W = 0 makes that one coefficient vanish; for t >= 2 the next
coefficient is +t(t^2-1)/24 > 0, so the polynomial does not vanish and the
binomial equality does not hold.

This file does three things, all of which R24 should have done:
  1. verifies both counterexamples against REAL binomial coefficients;
  2. measures how much discriminating power R24's equivalence check had --
     the answer is none past t = 1;
  3. carries the 94163-triple census whose certificate R24 cited but never
     committed, which was its own evidence-binding failure.

Exact integers. No network.
"""
from math import comb

def W_of(n, k, t):
    v, w = n + k + 1, n - k - t
    return 6 * v * v - 30 * w * w - 24 * w + 5 * t * t - 5

def diff(n, k, t):
    a = 1
    for i in range(t):
        a *= (n - i)
    for j in range(1, t + 1):
        a *= (k + j)
    b = 1
    for r in range(2 * t):
        b *= (n - k - r)
    return a - b

print("1. The counterexamples, against real binomial coefficients")
print("=" * 78)
ok = True
for n, k, t in [(113, 34, 13), (236, 74, 23)]:
    W, d = W_of(n, k, t), diff(n, k, t)
    v, w = n + k + 1, n - k - t
    x = 5 * w + 2
    eq = comb(n, k) == comb(n - t, k + t)
    print(f"   (n,k,t)=({n},{k},{t})")
    print(f"      W = {W}   x^2-5v^2 = {x*x-5*v*v}   (25t^2-1)/6 = {(25*t*t-1)//6}")
    print(f"      C({n},{k}) == C({n-t},{k+t}) ?  {eq}")
    print(f"      _diff != 0 ?  {d != 0}      admissibility n-2k-3t = {n-2*k-3*t}")
    print(f"      => W = 0 AND NOT A SOLUTION: {W == 0 and not eq}")
    ok &= (W == 0 and not eq and d != 0)
print(f"   both counterexamples confirmed: {ok}")

print()
print("2. How much power did R24's equivalence check have?")
print("=" * 78)
tot = w0 = d0 = agree = 0
for t in range(1, 7):
    for n in range(2 * t + 2, 260):
        for k in range(0, (n - 3 * t) // 2 + 1):
            if n - k - 2 * t < 0:
                continue
            tot += 1
            a, b = W_of(n, k, t) == 0, diff(n, k, t) == 0
            w0 += a
            d0 += b
            agree += (a == b)
print(f"   triples examined        : {tot}")
print(f"   W = 0 points            : {w0}")
print(f"   _diff = 0 points        : {d0}")
print(f"   agreements              : {agree}  ({100*agree/tot:.3f}%)")
print(f"   BOTH PREDICATES FALSE   : {tot - w0} of {tot}  "
      f"({100*(tot-w0)/tot:.3f}%)")
print()
print("   The check agreed because almost nothing in the box was true, not")
print("   because the claim held. Every W = 0 point it saw was one of the two")
print("   t = 1 roots, so it had ZERO power to separate the hypotheses for any")
print("   t >= 2 -- which is precisely the defect the detector re-audit had")
print("   diagnosed in this same lane two hours earlier.")

print()
print("3. What survives")
print("=" * 78)
print("   The algebra from W = 0 to x^2 - 5v^2 = (25t^2-1)/6 is exact and")
print("   unaffected: it is a rewriting of W = 0, and W = 0 is still a")
print("   necessary condition for the Q^(2t-2) coefficient to vanish.")
print("   What is destroyed is the claim that W = 0 characterises SOLUTIONS,")
print("   and therefore the unconditional mod-6 exclusion built on it.")
print()
for t in (1, 13, 23):
    pts = [(n, k) for n in range(2 * t + 2, 260)
           for k in range(0, (n - 3 * t) // 2 + 1)
           if n - k - 2 * t >= 0 and W_of(n, k, t) == 0]
    sols = [p for p in pts if diff(p[0], p[1], t) == 0]
    print(f"   t={t:>3}: W=0 points in n<260: {len(pts):>2}   of which solutions: {len(sols)}")
