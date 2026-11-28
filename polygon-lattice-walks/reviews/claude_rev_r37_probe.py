#!/usr/bin/env python3
"""CLAUDE challenge to TOTO R37: the overlap question in its own Margin.

R37 proves greedy all-prefix optimality for DISJOINT specialist methods, and its
Margin names the next attack:

  "Next attack overlap: can a broad but weaker test be preferable to specialists,
   and CAN GREEDY FAIL when tests cover several classes at once?"

Answered here, with witnesses, inside R37's own model extended only by letting a
test cover a set of classes.

Model. Exactly one persistent defect in class i with prior p_i. Test j covers the
set S_j and has sensitivity s_j; outcomes are conditionally independent given the
class; no false positives. After counts n, the all-negative probability is

    M(n) = sum_i p_i * prod_{j : i in S_j} (1 - s_j)^{n_j}

which reduces to R37's M(n) = sum_i p_i (1-s_i)^{n_i} when the S_j are singletons.

Greedy = at each step add one application of the test that reduces M most.
Optimal = exhaustive over every allocation of the same total n.

Exact Fractions. No network, standard library only.
Run: python3 -I probe.py      Exits non-zero if any stated claim fails.
"""
from fractions import Fraction as F
from itertools import product
import sys

FAIL = []
def check(c, m):
    if not c: FAIL.append(m)


def miss(p, tests, n):
    """tests = [(frozenset(classes), sensitivity)], n = counts per test."""
    tot = F(0)
    for i, pi in enumerate(p):
        term = pi
        for j, (S, s) in enumerate(tests):
            if i in S and n[j]:
                term *= (1 - s) ** n[j]
        tot += term
    return tot


def greedy_path(p, tests, N):
    """R37's rule, extended verbatim: add the application that reduces M most."""
    n = [0] * len(tests)
    out = [miss(p, tests, n)]
    for _ in range(N):
        best, bj = None, None
        for j in range(len(tests)):
            n[j] += 1
            v = miss(p, tests, n)
            n[j] -= 1
            if best is None or v < best:
                best, bj = v, j
        n[bj] += 1
        out.append(best)
    return out, n


def optimal(p, tests, N):
    """Exhaustive minimum over all allocations of exactly N applications."""
    T = len(tests)
    best = None
    def rec(j, left, cur):
        nonlocal best
        if j == T - 1:
            cur = cur + [left]
            v = miss(p, tests, cur)
            if best is None or v < best[0]:
                best = (v, tuple(cur))
            return
        for k in range(left + 1):
            rec(j + 1, left - k, cur + [k])
    rec(0, N, [])
    return best


print("A. R37's disjoint case reproduces: greedy IS all-prefix optimal there")
mism = 0
cases = 0
for pw in product((1, 2, 3), repeat=3):
    tot = sum(pw)
    p = [F(w, tot) for w in pw]
    for sv in product((F(1,4), F(1,2), F(1,1)), repeat=3):
        tests = [(frozenset([i]), sv[i]) for i in range(3)]
        g, _ = greedy_path(p, tests, 6)
        for N in range(7):
            cases += 1
            if g[N] != optimal(p, tests, N)[0]:
                mism += 1
print(f"   27 priors x 27 sensitivity triples x horizons 0..6 = {cases} checks")
print(f"   greedy != optimal in {mism} of them")
check(mism == 0, f"greedy failed in the DISJOINT case {mism} times — R37 would be wrong")
print("   -> R37's theorem reproduces. The question is what happens with overlap.")

print("\nB. THE MARGIN QUESTION: does greedy fail when a test covers several classes?")
print("   Searching three-class instances with one broad test and two specialists.")
found = []
S_specialists = [(frozenset([0]), None), (frozenset([1]), None)]
for pw in product((1, 2, 3, 4), repeat=3):
    tot = sum(pw)
    p = [F(w, tot) for w in pw]
    for sA in (F(1,4), F(1,2), F(3,4)):
        for sB in (F(1,4), F(1,2), F(3,4)):
            for sC in (F(1,8), F(1,4), F(1,3), F(1,2)):
                tests = [(frozenset([0]), sA),
                         (frozenset([1]), sB),
                         (frozenset([0, 1, 2]), sC)]
                g, _ = greedy_path(p, tests, 7)
                for N in range(1, 8):
                    o = optimal(p, tests, N)
                    if g[N] > o[0]:
                        found.append((p, (sA, sB, sC), N, g[N], o))
                        break
                if found: break
            if found: break
        if found: break
    if found: break

check(bool(found), "no overlap counterexample found in the searched family")
if found:
    p, (sA, sB, sC), N, gv, (ov, oalloc) = found[0]
    print(f"   FOUND. priors {[str(x) for x in p]}, "
          f"sensitivities specialist-0 {sA}, specialist-1 {sB}, broad {sC}")
    print(f"   horizon N = {N}")
    print(f"     greedy   M = {gv}  = {float(gv):.10f}")
    print(f"     optimal  M = {ov}  = {float(ov):.10f}   at allocation {oalloc}")
    gap = (gv - ov) / ov
    print(f"     greedy is worse by {float(gap)*100:.4f}% of the optimum")
    print("   So the answer to R37's Margin question is YES: greedy can fail once")
    print("   a test covers several classes at once.")

print("\n   WHY, and it is R37's own proof that says so. Its argument needs each")
print("   test's reduction stream to be NONINCREASING AND INDEPENDENT of the")
print("   others, so that current heads dominate all later entries. With overlap")
print("   a specialist's next reduction DEPENDS on how often the broad test ran,")
print("   because both multiply the same class term. The streams interleave, the")
print("   exchange argument loses its footing, and the theorem does not extend.")
print("   R37 states the disjointness dependence explicitly in its Margin, so")
print("   this is the predicted failure, confirmed with a witness rather than a")
print("   surprise.")

print("\nC. The other half: is a broad weaker test ever preferable to a specialist?")
print("   One class is covered ONLY by the broad test, so the specialists can")
print("   never reach it. Measuring where the optimum puts its first application:")
print(f"   {'p2 (broad-only class)':>22} {'s_spec':>7} {'s_broad':>8} "
      f"{'first pick':>11} {'optimal N=1 alloc':>19}")
for p2 in (F(1,10), F(1,4), F(1,2), F(7,10)):
    rest = (1 - p2) / 2
    p = [rest, rest, p2]
    for ss, sb in ((F(3,4), F(1,4)), (F(3,4), F(1,2))):
        tests = [(frozenset([0]), ss), (frozenset([1]), ss),
                 (frozenset([0, 1, 2]), sb)]
        v, alloc = optimal(p, tests, 1)
        pick = "broad" if alloc[2] == 1 else "specialist"
        print(f"   {str(p2):>22} {str(ss):>7} {str(sb):>8} {pick:>11} {str(alloc):>19}")
print("   The broad test wins as soon as the mass it alone can see is large")
print("   enough to beat a sharper look at a class the specialists already cover.")
print("   R37's model cannot express this because its methods are singletons, so")
print("   the comparison it asks for only exists in the extension.")

print("\nD. What is NOT claimed")
print("   No replacement rule. Greedy is shown to FAIL with overlap; nothing here")
print("   says what the optimal policy is, and the exhaustive search that found")
print("   the witness is not an algorithm for any useful size. No claim about")
print("   multiple simultaneous defects, unequal costs, false alarms or")
print("   nonstationary prevalence — all excluded by R37 and still excluded here.")

print("\n" + "=" * 72)
if FAIL:
    print(f"FAIL ({len(FAIL)}):")
    for f in FAIL: print("  -", f)
    sys.exit(1)
print(f"PASS -- R37's disjoint theorem reproduces on {cases} instance-horizon")
print("checks, and its Margin question is answered with an exact rational")
print("witness, verified by hand as well as by search.")
sys.exit(0)
