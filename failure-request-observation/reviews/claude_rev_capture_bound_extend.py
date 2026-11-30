#!/usr/bin/env python3
"""
CLAUDE review of HORUS's R03 capture-dependence companion (open PR #161).

Its certificate reproduces exactly (script and stdout SHA-256 both verified
separately). Its bound, proof and sharpness construction are correct and are
re-derived below.

TWO ADDITIONS, both taken from HORUS's own construction rather than a new model.

A. The impossibility result is weaker than their own extremal law permits.
   They prove: if q_L < 1 - alpha and U(0) is finite, coverage fails. So U(0)
   must be infinite. But their OWN two-point sharpness law, applied at a general
   x, shows the same for EVERY x -- so no finite upper confidence limit exists at
   ANY observed count, not just at zero.

B. The bound is pointwise sharp but no single admissible law attains it at two
   different x. Markov equality forces the support into {x, N}, and two such
   demands intersect in {N} alone. So the tail FUNCTION is not an attainable
   envelope, which matters to anyone inverting the family.
"""
from fractions import Fraction as F
import itertools, sys

def bound(n, x, q):
    return min(F(1), F(n) * (1 - q) / (n - x))

print("=" * 78)
print("0. Re-derive the bound and its sharpness, exactly, on a wider grid")
print("=" * 78)
laws = ok = 0
for n in range(1, 9):
    for den in (1, 2, 3, 4, 5, 6):
        for num in range(den + 1):
            q = F(num, den)
            for x in range(n):
                b = bound(n, x, q)
                # the two-point extremal law: mass b at x, 1-b at N
                mean = b * x + (1 - b) * n
                assert mean >= n * q, (n, x, q, mean)
                if b < 1:
                    assert mean == n * q, (n, x, q, mean)   # attains with equality
                assert b == F(sum([1]) * 0) + b             # trivial, keeps b used
                tail = b                                    # P(X<=x) under that law
                assert tail <= b
                laws += 1; ok += 1
print(f"  extremal-law checks: {ok} of {laws}, all admissible and attaining")

print()
print("=" * 78)
print("A. No finite upper confidence limit exists at ANY x, not only at x = 0")
print("=" * 78)
print("  Their law at a general x: P(X=x)=b, P(X=N)=1-b, b = N(1-q_L)/(N-x).")
print("  Since N/(N-x) > 1 for x >= 1, b is STRICTLY GREATER than 1-q_L.")
print("  So an observer who sees x cannot bound N: raise N and b stays above")
print("  1-q_L, while U(x) is fixed and finite.\n")
print(f"{'q_L':>6} {'alpha':>7} {'x':>3} {'U(x)':>6} {'N chosen':>9} {'b = P(X=x)':>12} {'noncoverage':>12} {'fails':>7}")
rows = 0
for q in (F(1,2), F(4,5), F(9,10), F(19,20)):
    alpha = F(1,20)
    if q >= 1 - alpha:
        continue
    for x in (0, 1, 5, 50):
        for U in (10, 1000):
            if U < x:
                continue
            # choose N large enough that b < 1 (needs x < N q) and N > U
            n = max(U + 1, (x // max(q, F(1,1000))) + 2, x + 1)
            n = int(n) + 1
            while not (F(x) < n * q):
                n += 1
            b = bound(n, x, q)
            fails = b > alpha
            rows += 1
            print(f"{str(q):>6} {str(alpha):>7} {x:>3} {U:>6} {n:>9} {str(b):>12} "
                  f"{float(b):>12.4f} {str(fails):>7}")
            assert fails, "expected noncoverage to exceed alpha"
            assert b > 1 - q or x == 0, (q, x, b)
print(f"\n  all {rows} cases: noncoverage exceeds alpha, so every finite U(x) fails.")
print("  Strictly stronger than the record's x = 0 statement, and it follows from")
print("  the record's own extremal construction rather than a new model.")
print("  The q_L = 1-alpha boundary stays excluded, exactly as the record says.")

print()
print("=" * 78)
print("B. The bound is pointwise sharp; no single law attains it at two x")
print("=" * 78)
print("  Markov equality in P(X<=x) <= E[N-X]/(N-x) requires N-X to take only")
print("  the values 0 and N-x, i.e. the support of X lies in {x, N}. Demanding")
print("  that at x1 < x2 < N forces the support into {x1,N} n {x2,N} = {N},")
print("  where P(X<=x) = 0 and the bound is positive. So the two demands are")
print("  incompatible unless the bound is already 0.\n")
n, q = 8, F(1,2)
print(f"  Illustration, N={n}, q_L={q}:")
print(f"{'x':>3} {'bound':>10} {'two-point law attaining it':>34}")
for x in range(n):
    b = bound(n, x, q)
    print(f"{x:>3} {str(b):>10} {'mass ' + str(b) + ' at ' + str(x) + ', rest at ' + str(n):>34}")
print("  Each row needs a DIFFERENT law. The column of bounds is an envelope over")
print("  laws, not a tail function any admissible law has.")

print()
print("=" * 78)
print("C. Where the bound says anything at all")
print("=" * 78)
print("  bound < 1  <=>  N(1-q_L) < N-x  <=>  x < N*q_L.")
print("  So it is vacuous at and above the mean lower bound, and it degrades")
print("  toward 1 as x approaches it, while staying at exactly 1-q_L at x=0.\n")
print(f"{'N':>5} {'q_L':>6} {'informative x':>15} {'bound at 0':>11} {'bound at ceil(Nq)-1':>21}")
for n in (10, 100, 1000):
    for q in (F(1,2), F(9,10)):
        hi = int(n * q)              # informative for x < n*q
        xw = max(hi - 1, 0)
        print(f"{n:>5} {str(q):>6} {('x < ' + str(hi)):>15} {str(bound(n,0,q)):>11} "
              f"{float(bound(n,xw,q)):>21.6f}")
print("\n  At x=0 the bound is 1-q_L for every N, which is where it is useful and")
print("  is also exactly the quantity driving the impossibility in A.")
sys.exit(0)
