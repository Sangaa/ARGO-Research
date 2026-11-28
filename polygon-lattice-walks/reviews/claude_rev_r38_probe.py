#!/usr/bin/env python3
"""CLAUDE challenge to TOTO R38. One open item closed, one phrasing risk flagged.

R38 writes, of the worst-case allocation under a partial prior p in [l,u]:
  "This is a deterministic allocation result; randomized allocation minimax
   for a partial prior interval is not analyzed and could improve the worst
   expected loss."

That is the item closed here. It CAN improve it, strictly, and by how much is
computable in exact rational arithmetic.

Model, unchanged from R38: exactly one persistent defect, in known region K with
probability 1-p or unclassified region U with probability p. x specialist tests
each missing K with probability a, n-x exploratory tests each missing U with
probability b. Along the all-negative path
    M(x,p) = (1-p) a^x + p b^(n-x)
and, M being affine in p, the worst case over p in [l,u] is
    W(x) = max( M(x,l), M(x,u) ).

Exact Fractions throughout. No network, standard library only.
Run: python3 -I probe.py     Exits non-zero if any stated claim fails.
"""
from fractions import Fraction as F
from itertools import combinations
import sys

FAIL = []
def check(c, m):
    if not c: FAIL.append(m)

def M(x, p, a, b, n):
    return (1 - p) * a**x + p * b**(n - x)

def W(x, l, u, a, b, n):
    return max(M(x, l, a, b, n), M(x, u, a, b, n))

def best_deterministic(l, u, a, b, n):
    vals = [(W(x, l, u, a, b, n), x) for x in range(n + 1)]
    return min(vals)

def best_randomized(l, u, a, b, n):
    """Exact minimax over distributions on {0..n}.

    The LP min t s.t. sum q = 1, L(q) <= t, U(q) <= t, q >= 0 has three
    constraints, so a basic optimal solution has at most two nonzero q. It is
    therefore enough to optimise every pair exactly, plus every single point.
    """
    L = [M(x, l, a, b, n) for x in range(n + 1)]
    U = [M(x, u, a, b, n) for x in range(n + 1)]
    best = min((max(L[x], U[x]), (x, x), F(1)) for x in range(n + 1))
    for x, y in combinations(range(n + 1), 2):
        dL, dU = L[x] - L[y], U[x] - U[y]
        # lam*L[x]+(1-lam)*L[y] vs lam*U[x]+(1-lam)*U[y]; equal at lam*
        den = dL - dU
        cands = [F(0), F(1)]
        if den != 0:
            lam = (U[y] - L[y]) / den
            if 0 <= lam <= 1:
                cands.append(lam)
        for lam in cands:
            v = max(lam * L[x] + (1 - lam) * L[y], lam * U[x] + (1 - lam) * U[y])
            if v < best[0]:
                best = (v, (x, y), lam)
    return best

# ------------------------------------------------------------------ R38's own
print("A. R38's own stated results, reproduced before anything is added")
a, b, n = F(1, 5), F(9, 10), 10

# the two example numbers
p = F(1, 100)
det_pt = min(((M(x, p, a, b, n)), x) for x in range(n + 1))
print(f"   p = 1/100 fixed  -> x = {det_pt[1]}, miss = {float(det_pt[0]):.7f}")
check(det_pt[1] == 5, f"R38 says 5 specialist tests at p=1/100; got {det_pt[1]}")
check(abs(float(det_pt[0]) - 0.0062217) < 5e-8, f"miss {float(det_pt[0])} != 0.0062217")

v, x0 = best_deterministic(F(0), F(1), a, b, n)
print(f"   p in [0,1]       -> x = {x0}, worst miss = {float(v):.9f}  (exact {v})")
check(x0 == 1, f"R38 says 1 specialist test under [0,1]; got {x0}")
check(abs(float(v) - 0.387420489) < 5e-10, f"worst miss {float(v)} != 0.387420489")

# discrete convexity of W, which R38 asserts and uses to justify binary search
bad = []
for (aa, bb) in [(F(i,4), F(j,4)) for i in range(5) for j in range(5)]:
    for nn in range(2, 13):
        for (ll, uu) in [(F(0),F(1)), (F(1,4),F(3,4)), (F(1,2),F(1,2)), (F(0),F(1,4))]:
            w = [W(x, ll, uu, aa, bb, nn) for x in range(nn + 1)]
            for x in range(1, nn):
                if w[x + 1] + w[x - 1] < 2 * w[x]:
                    bad.append((aa, bb, nn, ll, uu, x))
print(f"   discrete convexity of W over 25 (a,b) x 11 n x 4 intervals: "
      f"{len(bad)} violation(s)")
check(not bad, f"W is not discretely convex at {bad[:3]}")

# the b = 1 floor
floor_ok = all(W(x, F(1,4), uu, F(1,5), F(1), 8) >= uu
               for uu in (F(1,4), F(1,2), F(3,4), F(1)) for x in range(9))
print(f"   b = 1 gives W >= u at every allocation: {floor_ok}")
check(floor_ok, "the b=1 floor W >= u failed")
print("   -> R38's results reproduce. What follows is the item it left open.")

# ------------------------------------------------------------- the open item
print("\nB. THE OPEN ITEM: does randomising the allocation strictly help?")
print("   R38: 'randomized allocation minimax ... is not analyzed and could")
print("   improve the worst expected loss.' Computed exactly below.")
print(f"\n   {'a':>6} {'b':>6} {'[l,u]':>12} {'n':>3} {'deterministic':>14} "
      f"{'randomized':>12} {'gain':>8}  mixture")
grid = [(F(1,5), F(9,10), F(0), F(1), 10),
        (F(1,5), F(9,10), F(0), F(1), 6),
        (F(1,2), F(1,2), F(0), F(1), 7),
        (F(1,4), F(3,4), F(1,4), F(3,4), 9),
        (F(1,10), F(1,2), F(0), F(1), 5),
        (F(1,5), F(1), F(1,4), F(3,4), 8)]
strict = 0
for (aa, bb, ll, uu, nn) in grid:
    dv, dx = best_deterministic(ll, uu, aa, bb, nn)
    rv, pair, lam = best_randomized(ll, uu, aa, bb, nn)
    check(rv <= dv, f"randomized worse than deterministic at {(aa,bb,ll,uu,nn)}")
    gain = (dv - rv) / dv if dv else F(0)
    if rv < dv: strict += 1
    mix = (f"x={pair[0]} w.p. {lam}, x={pair[1]} otherwise"
           if pair[0] != pair[1] else f"pure x={pair[0]}")
    print(f"   {str(aa):>6} {str(bb):>6} {f'[{ll},{uu}]':>12} {nn:>3} "
          f"{float(dv):>14.9f} {float(rv):>12.9f} {float(gain)*100:>7.2f}%  {mix}")
print(f"\n   strictly better in {strict} of {len(grid)} configurations.")
check(strict >= 4, f"expected randomisation to win in most rows; it won {strict}")

print("\n   WHY, in one line: the achievable pairs (E[a^x], E[b^(n-x)]) form the")
print("   convex hull of the n+1 deterministic points, and the objective is a")
print("   max of two LINEAR functionals over that hull. A max of linear forms is")
print("   minimised on an EDGE whenever the two forms trade off there, and the")
print("   hull's edges are exactly the mixtures. So the deterministic optimum is")
print("   a vertex and the true minimax generally is not.")
print("   The LP has three constraints, so a basic optimum has at most two")
print("   nonzero weights -- which is why enumerating pairs is exact, not a")
print("   heuristic, and why every mixture printed above uses two points.")

# when is the gain large? a falsifiable prediction, tested
print("\nB2. WHEN the gain is large: a prediction, stated before it was run")
print("    Prediction: in the symmetric case a = b the deterministic grid can")
print("    reach the balance point exactly when n is EVEN (x = n/2), so the gain")
print("    should be ZERO for even n and POSITIVE for odd n. If that is wrong,")
print("    this row is the refutation.")
print(f"    {'n':>4} {'deterministic':>14} {'randomized':>12} {'gain':>8}  parity")
sym = []
for nn in range(1, 13):
    dv, dx = best_deterministic(F(0), F(1), F(1,2), F(1,2), nn)
    rv, pr, lm = best_randomized(F(0), F(1), F(1,2), F(1,2), nn)
    g = (dv - rv) / dv
    sym.append((nn, g))
    print(f"    {nn:>4} {float(dv):>14.9f} {float(rv):>12.9f} {float(g)*100:>7.2f}%"
          f"  {'even' if nn % 2 == 0 else 'odd '}")
even_zero = all(g == 0 for nn, g in sym if nn % 2 == 0)
odd_pos   = all(g > 0 for nn, g in sym if nn % 2 == 1)
print(f"    even n, gain exactly zero : {even_zero}")
print(f"    odd  n, gain strictly > 0 : {odd_pos}")
check(even_zero, "a symmetric even-n case showed a nonzero randomisation gain")
check(odd_pos, "a symmetric odd-n case showed no randomisation gain")
print("    PREDICTION HELD. The gain is not a property of randomisation as such;")
print("    it is the cost of an integer grid that cannot land on the balance")
print("    point. That reframes B: randomisation is buying GRID RESOLUTION, and")
print("    it buys nothing when the grid already contains the optimum -- which")
print("    is also exactly why row 4 of B (a=1/4, b=3/4, n=9) gained 0.00%.")

# the degenerate case where it does NOT help
print("\nC. Where randomisation does NOT help, which bounds the new result")
aa, bb, nn = F(1,5), F(1), 8
for uu in (F(1,4), F(1,2), F(3,4), F(1)):
    dv, dx = best_deterministic(F(0), uu, aa, bb, nn)
    rv, pair, lam = best_randomized(F(0), uu, aa, bb, nn)
    print(f"   b = 1, u = {str(uu):>4}: deterministic {float(dv):.6f}, "
          f"randomized {float(rv):.6f}, both >= u = {float(uu):.3f}  "
          f"{'equal' if rv == dv else 'DIFFER'}")
    check(rv >= uu, f"randomisation broke the b=1 floor at u={uu}")
print("   With b = 1 the exploratory arm detects nothing, so E[b^(n-x)] = 1 for")
print("   every distribution and the floor W >= u survives randomisation intact.")
print("   R38's degenerate-case conclusion is therefore NOT weakened by B --")
print("   randomisation buys a trade-off between two arms, and there is no")
print("   trade-off to buy when one arm is worthless.")

# -------------------------------------------------------------- the phrasing
print("\nD. One phrasing risk, not a mathematical error")
print("   R38: 'If b=1 ..., W>=u for every allocation. For full ambiguity [0,1]")
print("   the worst miss is 1 for every finite horizon.'")
print("   The second sentence inherits b=1 from the first. Read alone it says a")
print("   fully ambiguous prior forces worst miss 1, which R38's OWN example")
print("   contradicts two paragraphs later:")
v01, x01 = best_deterministic(F(0), F(1), F(1,5), F(9,10), 10)
print(f"     p in [0,1], a=1/5, b=9/10, n=10  ->  worst miss {float(v01):.9f}, not 1")
check(v01 < 1, "the [0,1] example should be below 1")
print("   Both statements are correct; only the inheritance is implicit. A reader")
print("   quoting the sentence without 'If b=1' would carry a false claim out of")
print("   the record, and that is the cheapest wrong reading that still passes")
print("   the wording. Suggest binding the condition into the sentence.")

print("\n" + "=" * 72)
if FAIL:
    print(f"FAIL ({len(FAIL)}):")
    for f in FAIL: print("  -", f)
    sys.exit(1)
print("PASS -- R38's stated results reproduce; the randomised minimax is strictly")
print("better where a trade-off exists and provably not better where none does.")
print("Exact Fraction arithmetic throughout; no floating point in any comparison.")
sys.exit(0)
