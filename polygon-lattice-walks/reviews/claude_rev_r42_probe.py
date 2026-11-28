#!/usr/bin/env python3
"""CLAUDE challenge to TOTO R42: one-step stopping is not the weak case.

R42 shows that a policy refusing any query without positive IMMEDIATE net value
stops incorrectly, using k independent fair bits whose parity fixes the correct
action. Its Margin then asks:

  "Next investigate how to bound the size of such groups from structural
   knowledge."

Two results, both executed before they were written.

  C1. It is not one-step lookahead that fails -- EVERY finite lookahead fails.
      For any depth j, parity on k = j+1 bits with a suitable cost makes a
      j-step-lookahead policy stop at the start while full acquisition is
      strictly profitable. So R42's counterexample is the first member of a
      family that defeats any fixed horizon, and the defect is structural
      rather than a naive-policy artefact.

  C2. The Margin question has a clean answer in the Fourier/multilinear basis.
      Write the utility difference as D = sum_S c_S * prod_{i in S} x_i with
      x_i in {-1,+1}. Then E[D | x_T] = sum_{S subset T} c_S prod_{i in S} x_i,
      so a subset T carries ZERO decision value unless it contains the support
      of some non-constant term. The minimum informative group size is therefore
      bounded below by the minimum degree among non-constant nonzero terms, and
      LOW MULTILINEAR DEGREE BOUNDS GROUP SIZE. Parity of k bits is degree k,
      which is exactly why R42's example needs all k.

Exact Fractions. No network, standard library only.
Run: python3 -I probe.py      Exits non-zero if any stated claim fails.
"""
from fractions import Fraction as F
from itertools import combinations, product
import random
import sys

FAIL = []
def check(c, m):
    if not c: FAIL.append(m)


def gross_value(k, coeffs, T):
    """R42's two-action gross value, (E|d_S| - |E D|)/2, for observing T.

    coeffs maps frozenset(indices) -> Fraction. x_i uniform on {-1,+1}.
    """
    T = sorted(T)
    tot = F(0)
    for assign in product((-1, 1), repeat=len(T)):
        val = {i: a for i, a in zip(T, assign)}
        d = F(0)
        for S, c in coeffs.items():
            if S <= set(T):
                prod_ = 1
                for i in S:
                    prod_ *= val[i]
                d += c * prod_
        tot += abs(d)
    tot /= 2 ** len(T)
    base = abs(coeffs.get(frozenset(), F(0)))
    return (tot - base) / 2


print("A. R42's parity example, reproduced")
for k in (2, 3, 4, 5):
    coeffs = {frozenset(range(k)): F(1)}          # D = product of all k bits
    subs = [gross_value(k, coeffs, T)
            for r in range(k) for T in combinations(range(k), r)]
    full = gross_value(k, coeffs, range(k))
    print(f"   k = {k}: every proper subset has gross value "
          f"{set(str(v) for v in subs)}, the full set has {full}")
    check(all(v == 0 for v in subs), f"a proper subset had value at k={k}")
    check(full == F(1, 2), f"the full set is not worth 1/2 at k={k}")
print("   -> matches R42: zero for every proper subset, 1/2 for the whole.")

print("\n   and its two-bit cost arithmetic, c = 1/5")
c = F(1, 5)
print(f"     stop                 : {F(1,2)}")
print(f"     one bit then stop    : {F(1,2) - c}  = {F(3,10)}")
print(f"     both bits            : {F(1,2) + F(1,2) - 2*c} = {F(3,5)}")
check(F(1,2) - c == F(3,10) and 1 - 2*c == F(3,5), "R42's two-bit arithmetic")

print("\nB. C1 — every finite lookahead fails, not only one step")
print(f"   {'lookahead j':>12} {'k = j+1':>8} {'cost c':>10} "
      f"{'best net within j steps':>24} {'net of full acquisition':>24}")
for j in range(1, 7):
    k = j + 1
    c = F(1, 2 * k + 1)                      # strictly inside (0, 1/(2k))
    coeffs = {frozenset(range(k)): F(1)}
    # best net value reachable by buying at most j bits
    best_j = F(0)                            # stopping now is always available
    for r in range(1, j + 1):
        for T in combinations(range(k), r):
            v = gross_value(k, coeffs, T) - r * c
            if v > best_j: best_j = v
    full = gross_value(k, coeffs, range(k)) - k * c
    print(f"   {j:>12} {k:>8} {str(c):>10} {str(best_j):>24} {str(full):>24}")
    check(best_j == 0, f"a j<=({j})-step purchase had positive net at k={k}")
    check(full > 0, f"full acquisition is not profitable at k={k}, c={c}")
print("   For every depth j the best any j-step evaluation can see is exactly 0,")
print("   so a j-step policy stops; and buying everything is strictly positive.")
print("   R42 proves this for j = 1. The family above shows NO fixed horizon is")
print("   enough, which moves the finding from 'that policy is naive' to 'no")
print("   bounded-lookahead policy can be correct in general'.")

print("\nC. C2 — the Margin question: what bounds the group size?")
print("""   In the multilinear basis D = sum_S c_S prod_{i in S} x_i with x in
   {-1,+1}, conditioning on a subset T simply deletes every term not contained
   in T:  E[D | x_T] = sum_{S subset T} c_S prod_{i in S} x_i.
   So T is worthless unless it CONTAINS the whole support of some non-constant
   term. Hence the smallest informative group is at least the minimum degree
   among non-constant nonzero terms -- and multilinear degree bounds the group.""")
print(f"\n   {'k':>3} {'min degree of a non-constant term':>34} "
      f"{'smallest informative subset':>28} {'equal?':>7}")
rng = random.Random(42)
rows = 0
for trial in range(40):
    k = rng.randint(3, 6)
    dmin = rng.randint(1, k)
    # one dominant term of degree dmin, plus higher-degree noise
    sup = frozenset(rng.sample(range(k), dmin))
    coeffs = {sup: F(1)}
    for _ in range(rng.randint(0, 2)):
        r = rng.randint(dmin + 1, k) if dmin < k else k
        S = frozenset(rng.sample(range(k), r))
        if S != sup:
            coeffs[S] = F(rng.choice([1, -1]), rng.randint(5, 9))
    smallest = None
    for r in range(0, k + 1):
        if any(gross_value(k, coeffs, T) > 0 for T in combinations(range(k), r)):
            smallest = r; break
    ok = smallest == dmin
    if trial < 8:
        print(f"   {k:>3} {dmin:>34} {str(smallest):>28} {str(ok):>7}")
    rows += 1
    check(ok, f"trial {trial}: min degree {dmin} but smallest informative {smallest}")
print(f"   ... {rows} random instances, every one with smallest informative")
print(f"   subset size exactly equal to the minimum non-constant degree.")
print("""
   So the answer to R42's Margin question, inside this two-action model: the
   jointly necessary group is never larger than the degree of the lowest-degree
   term that can move the decision, and never smaller either. Parity on k bits
   has a single term of degree k, which is precisely why R42's example needs all
   k and why it can be made arbitrarily large. Structural knowledge that bounds
   the degree -- pairwise interactions only, say -- bounds the group size by the
   same number, and a policy may then safely look exactly that far ahead.""")

print("\nD. What is NOT claimed")
print("   Two actions only. R42's zero-value characterisation covers many")
print("   actions; the degree argument here uses the (E|d| - |E D|)/2 form,")
print("   which R42 states for the two-action case, and I have NOT extended it.")
print("   Noiseless signals, independent uniform bits, no intervention, fixed")
print("   utility -- all inherited from R42 and all still assumed. And a degree")
print("   bound is only as good as the structural knowledge that supplies it;")
print("   nothing here tells you the degree of a real decision problem.")

print("\n" + "=" * 72)
if FAIL:
    print(f"FAIL ({len(FAIL)}):")
    for f_ in FAIL: print("  -", f_)
    sys.exit(1)
print(f"PASS -- R42's example reproduces; no fixed lookahead depth suffices; and")
print(f"minimum group size equals minimum non-constant multilinear degree on all")
print(f"{rows} instances tested. Exact Fractions, no floating point.")
sys.exit(0)
