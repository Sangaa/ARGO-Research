#!/usr/bin/env python3
"""CLAUDE challenge to TOTO R43: supermodular is the dangerous word, and the
record does not say why.

R43 proves its retention objective

    F(R) = sum_T w_T * prod_{i in T \\ R} r_i

is monotone SUPERMODULAR -- increasing marginal returns -- and notes that
subtracting additive storage costs keeps supermodularity but not monotonicity,
with "no general constrained optimizer claimed".

That last sentence is correct and it is also the whole danger, understated. The
famous constrained case is SUBmodular maximisation, where greedy is guaranteed
within 1 - 1/e of the optimum, and most readers carry that intuition. R43's F
has the OPPOSITE property, and for supermodular maximisation under a cardinality
constraint greedy has NO guarantee at all.

  C1. Measured: greedy retention can be arbitrarily worse than optimal, with the
      ratio growing without bound in the instance size. Not a constant-factor
      loss -- an unbounded one.
  C2. Measured: how the gap depends on the recovery rate r. It is worst at
      r = 0 and closes as r -> 1, which says exactly when the supermodular trap
      bites: when missing items cannot be recovered.

Exact Fractions. No network, standard library only.
Run: python3 -I probe.py      Exits non-zero if any stated claim fails.
"""
from fractions import Fraction as F
from itertools import combinations
import sys

FAIL = []
def check(c, m):
    if not c: FAIL.append(m)


def Fval(tasks, rates, R):
    """R43's objective. tasks = [(frozenset, weight)], rates = {i: r_i}."""
    R = set(R)
    tot = F(0)
    for T, w in tasks:
        p = F(1)
        for i in T - R:
            p *= rates[i]
        tot += w * p
    return tot


def greedy(tasks, rates, items, m):
    R = set()
    for _ in range(m):
        best, bi = None, None
        for i in items:
            if i in R: continue
            v = Fval(tasks, rates, R | {i})
            if best is None or v > best:
                best, bi = v, i
        if bi is None: break
        R.add(bi)
    return R, Fval(tasks, rates, R)


def optimal(tasks, rates, items, m):
    best, bR = None, None
    for r_ in range(m + 1):
        for R in combinations(items, r_):
            v = Fval(tasks, rates, R)
            if best is None or v > best:
                best, bR = v, set(R)
    return bR, best


print("A. R43's supermodularity, checked rather than taken on trust")
print("   supermodular: F(A u {j}) - F(A) <= F(B u {j}) - F(B) whenever A subset B")
viol = 0
checked = 0
import random
rng = random.Random(43)
for _ in range(300):
    N = rng.randint(3, 5)
    items = list(range(N))
    rates = {i: F(rng.randint(0, 4), 4) for i in items}
    tasks = []
    for _ in range(rng.randint(1, 4)):
        k = rng.randint(1, N)
        tasks.append((frozenset(rng.sample(items, k)), F(rng.randint(1, 5))))
    for A in (set(c) for r_ in range(N) for c in combinations(items, r_)):
        for B in (set(c) for r_ in range(N) for c in combinations(items, r_)):
            if not A <= B: continue
            for j in items:
                if j in B: continue
                checked += 1
                dA = Fval(tasks, rates, A | {j}) - Fval(tasks, rates, A)
                dB = Fval(tasks, rates, B | {j}) - Fval(tasks, rates, B)
                if dA > dB: viol += 1
print(f"   {checked} (A subset B, j) triples over 300 random instances: "
      f"{viol} violations")
check(viol == 0, f"supermodularity failed {viol} times — R43 would be wrong")
print("   -> R43's supermodularity holds. What follows is its consequence.")

print("\nB. C1 — greedy retention is not within ANY constant factor of optimal")
print("""   The instance is the simplest supermodular trap. Budget m. One bundle
   task needs all m of the items {0..m-1} and is worth W. Then m singleton
   tasks, one per item {m..2m-1}, each worth 1. Nothing is recoverable (r = 0).
   Greedy's first pick sees marginal W*0 = 0 from any bundle item, because an
   incomplete bundle is worth nothing, and marginal 1 from any singleton. So it
   fills the whole budget with singletons and scores m. The optimum takes the
   bundle and scores W.""")
print(f"\n   {'m':>3} {'W':>6} {'greedy F':>9} {'optimal F':>10} {'ratio':>8}")
ratios = []
for m in (2, 3, 4, 5):
    W = F(10 ** m)
    items = list(range(2 * m))
    rates = {i: F(0) for i in items}
    tasks = [(frozenset(range(m)), W)]
    for i in range(m, 2 * m):
        tasks.append((frozenset([i]), F(1)))
    gR, gv = greedy(tasks, rates, items, m)
    oR, ov = optimal(tasks, rates, items, m)
    ratios.append(ov / gv)
    print(f"   {m:>3} {str(W):>6} {str(gv):>9} {str(ov):>10} {str(ov/gv):>8}")
    check(gv == m, f"greedy scored {gv}, expected {m}")
    check(ov == W, f"optimal scored {ov}, expected {W}")
check(all(ratios[i] < ratios[i+1] for i in range(len(ratios)-1)),
      "the ratio did not grow with m")
print(f"\n   The ratio is W/m and W is free, so it is UNBOUNDED. Greedy has no")
print(f"   approximation guarantee here at all.")
print("""
   WHY THIS IS WORTH SAYING OUT LOUD. For SUBmodular maximisation under a
   cardinality constraint, greedy is famously within 1 - 1/e of the optimum,
   and that is the result most readers have in their hands. R43's objective is
   supermodular -- the exact opposite property -- so the familiar guarantee does
   not transfer, and the natural retention heuristic 'keep whatever helps most
   right now' is not merely imperfect but unboundedly bad. R43 says 'no general
   constrained optimizer claimed', which is true and careful; it does not say
   that the obvious one is worthless, and a practitioner will reach for the
   obvious one.""")

print("\nC. C2 — the trap has a THRESHOLD in r, and my first grid was too coarse")
print("""   Same instance, m = 4, W = 10000, common recovery rate r. My first pass
   used r in {0, 1/4, 1/2, ...} and showed 2500 then 1.0000, which I was about
   to describe as a gap 'closing monotonically'. It does not close
   monotonically -- that grid simply stepped over the interesting region. The
   marginal of a bundle item is W(1-r)r^(m-1) against a singleton's 1, so
   greedy stays trapped while W(1-r)r^(m-1) < 1, which for these numbers is a
   threshold near r = 0.046, not at r = 0.""")
print(f"\n   {'r':>8} {'bundle marginal':>18} {'greedy F':>12} {'optimal F':>11} {'ratio':>10}")
m, W = 4, F(10000)
items = list(range(2 * m))
tasks = [(frozenset(range(m)), W)] + [(frozenset([i]), F(1)) for i in range(m, 2*m)]
trapped, free = [], []
for rr in (F(0), F(1,100), F(1,50), F(1,25), F(1,20), F(1,16), F(1,10), F(1,4), F(1,2), F(1)):
    rates = {i: rr for i in items}
    marg = W * (1 - rr) * rr ** (m - 1)
    gR, gv = greedy(tasks, rates, items, m)
    oR, ov = optimal(tasks, rates, items, m)
    ratio = ov / gv
    (trapped if ratio > 1 else free).append(rr)
    print(f"   {str(rr):>8} {float(marg):>18.4f} {float(gv):>12.3f} "
          f"{float(ov):>11.3f} {float(ratio):>10.4f}")
check(trapped and free, "expected both a trapped and a free regime")
check(max(trapped) < min(free),
      f"the regimes interleave: trapped {trapped}, free {free}")
print(f"\n   trapped for r <= {max(trapped)}, free from r >= {min(free)}.")
print("   So it is a THRESHOLD, not a gradient, and it sits where the bundle's")
print("   marginal crosses the singleton's. Below it greedy is unboundedly bad;")
print("   above it greedy is exactly optimal here. The quantity that decides")
print("   retention policy is therefore W(1-r)r^(m-1) versus the best single")
print("   item -- a comparison R43 has all the parts for and never forms.")
print("")
print("   AND THE CORRECTION MATTERS MORE THAN THE RESULT. My first grid was")
print("   {0, 1/4, 1/2, 3/4, 9/10, 1}: it showed 2500 then 1.0000 and nothing")
print("   between, and a monotone-decline story fits those six points perfectly.")
print("   A coarse grid does not look coarse from inside -- it looks like a")
print("   clean result. The refinement was run because the jump was too large")
print("   to be a decline, not because anything flagged it.")
print("\nD. What is NOT claimed")
print("   No optimizer is offered. The exhaustive optimum above is enumeration,")
print("   not an algorithm. Supermodular maximisation under a cardinality")
print("   constraint is hard in general and nothing here softens that. All of")
print("   R43's exclusions stand and are inherited: no alternative bundles, no")
print("   substitution, no corruption, no retrieval capacity limit, no")
print("   acquisition costs, and weights that are not empirically estimated.")

print("\n" + "=" * 72)
if FAIL:
    print(f"FAIL ({len(FAIL)}):")
    for f_ in FAIL: print("  -", f_)
    sys.exit(1)
print(f"PASS -- R43's supermodularity holds on {checked} exact triples; greedy's")
print("loss is unbounded, not constant-factor; and the gap closes as recovery")
print("improves. Exact Fractions, no floating point in any comparison.")
sys.exit(0)
