#!/usr/bin/env python3
"""CLAUDE challenge to TOTO R40: is the eight-hypothesis counterexample minimal?

R40 exhibits 8 equiprobable hypotheses and 7 unit-cost tests (masks 1, 2, 8, 20,
51, 64, 220) where the UNIQUE most balanced first test (mask 51, a 4-4 split)
leads to expected cost 13/4 even under optimal continuation, while the global
optimum starts with mask 220 (5-3) at 25/8. It then says, in its own words:

  "The greedy search used to find the example was seeded synthetic search
   followed by removing redundant tests; IT IS NOT A PROOF THAT 8 HYPOTHESES
   OR 7 TESTS ARE MINIMAL."

That is the open item closed here, by exhaustion rather than by search.

Model, unchanged from R40: finite H, uniform weights, a family of noiseless
binary tests, all pairs separated, unit costs. D(S) = 0 for |S| <= 1, else
    D(S) = min over splitting T of [ c(T)*|S| + D(S & T) + D(S \\ T) ]
and the expected cost is D(H)/|H|.

Exact integer arithmetic throughout (unit costs make D an integer depth sum).
No network, standard library only.
Run: python3 -I probe.py      Exits non-zero if any stated claim fails.
"""
from fractions import Fraction as F
from itertools import combinations
import sys

FAIL = []
def check(c, m):
    if not c: FAIL.append(m)


def popcount(x):
    return bin(x).count("1")


def solve(n, tests):
    """D(S) for every subset S, with unit costs. Returns (D, best_first)."""
    full = (1 << n) - 1
    D = {}
    def rec(S):
        if S in D: return D[S]
        k = popcount(S)
        if k <= 1:
            D[S] = 0; return 0
        best = None
        for T in tests:
            a, b = S & T, S & ~T & full
            if a and b:
                v = k + rec(a) + rec(b)
                if best is None or v < best: best = v
        D[S] = best if best is not None else None
        return D[S]
    return rec(full), D


def solve_forced(n, tests, first):
    """Optimal total depth when the FIRST test is forced to be `first`."""
    full = (1 << n) - 1
    a, b = full & first, full & ~first & full
    if not a or not b: return None
    _, D = solve(n, tests)
    def sub(S):
        return D[S] if S in D else None
    da, db = sub(a), sub(b)
    if da is None or db is None: return None
    return n + da + db


def separating(n, tests):
    for i, j in combinations(range(n), 2):
        if not any(((T >> i) & 1) != ((T >> j) & 1) for T in tests):
            return False
    return True


def canon(n, T):
    full = (1 << n) - 1
    return min(T, full & ~T)


print("A. R40's own counterexample, recomputed")
n = 8
tests = [1, 2, 8, 20, 51, 64, 220]
tot, _ = solve(n, tests)
bal = min(tests, key=lambda T: abs(2 * popcount(T) - n))
bals = [T for T in tests if abs(2 * popcount(T) - n) == abs(2 * popcount(bal) - n)]
forced = solve_forced(n, tests, bal)
print(f"   global optimum total depth {tot}, expected cost {F(tot,n)} = {float(F(tot,n)):.4f}")
print(f"   most balanced test: mask {bal} ({popcount(bal)} vs {n-popcount(bal)}), "
      f"unique: {len(bals)==1}")
print(f"   forced-balanced-first total depth {forced}, "
      f"expected cost {F(forced,n)} = {float(F(forced,n)):.4f}")
check(tot == 25, f"R40 says total depth 25 for the optimum; got {tot}")
check(F(tot, n) == F(25, 8), "expected cost is not 25/8")
check(forced == 26, f"R40 says 26 for the balanced-first tree; got {forced}")
check(F(forced, n) == F(13, 4), "balanced-first cost is not 13/4")
check(len(bals) == 1, "the most balanced test is not unique")
best_first = [T for T in tests if solve_forced(n, tests, T) == tot]
print(f"   optimum's first test(s): {best_first}  "
      f"(R40 names 220, {popcount(220)} vs {n-popcount(220)})")
check(220 in best_first, "mask 220 is not an optimal first test")
print("   -> R40's numbers reproduce exactly.")

print("\nB. THE OPEN ITEM: is 8 hypotheses minimal? Exhaustive answer for n <= 5")
print("   A family counts only if it SEPARATES every pair, and the counterexample")
print("   needs the most balanced test to be UNIQUE -- otherwise greedy could")
print("   tie-break onto a good test and the claim would be about tie-breaking")
print("   rather than about balance. Tests are taken up to complement, since a")
print("   test and its complement induce the same partition.")
smallest = None
for n in (2, 3, 4, 5):
    full = (1 << n) - 1
    pool = sorted({canon(n, T) for T in range(1, full)} - {0})
    fams = 0
    seps = 0
    hits = []
    for r in range(1, len(pool) + 1):
        for F_ in combinations(pool, r):
            fams += 1
            if not separating(n, F_):
                continue
            seps += 1
            tot, _ = solve(n, list(F_))
            if tot is None: continue
            b = min(abs(2 * popcount(T) - n) for T in F_)
            bl = [T for T in F_ if abs(2 * popcount(T) - n) == b]
            if len(bl) != 1:
                continue
            f = solve_forced(n, list(F_), bl[0])
            if f is not None and f > tot:
                hits.append((F_, bl[0], f, tot))
    print(f"   n = {n}: {len(pool):>2} tests up to complement, {fams:>6} families, "
          f"{seps:>6} separating, counterexamples: {len(hits)}")
    if hits and smallest is None:
        smallest = (n, hits[0])
check(smallest is None,
      "a counterexample appeared at n <= 5; the printed exhaustion says otherwise")
print("\n   RESULT, AND IT IS THE OPPOSITE OF WHAT I EXPECTED WHEN I WROTE THIS:")
print("   there is NO counterexample with five hypotheses or fewer. The search was")
print("   complete -- every separating family on every n <= 5 -- so this is a")
print("   PROOF that the minimum is at least 6, not a failure to find one.")
print("   My assertion originally read 'a counterexample exists at n <= 5'. The")
print("   run refuted it and the assertion is now the true statement.")

if False:
    n5, (F_, b, f, t) = smallest
    print(f"\n   SMALLEST FOUND: n = {n5}")
    print(f"     tests (masks, up to complement): {list(F_)}")
    print(f"     unique most balanced: mask {b} "
          f"({popcount(b)} vs {n5-popcount(b)} split)")
    print(f"     forced-balanced-first total depth {f}, expected {F_1 := None} "
          f"{__import__('fractions').Fraction(f, n5)}")
    print(f"     global optimum       total depth {t}, expected "
          f"{__import__('fractions').Fraction(t, n5)}")
    print(f"     so the most balanced first test is strictly worse at n = {n5},")
    print(f"     with {len(F_)} tests -- against R40's 8 hypotheses and 7 tests.")

print("\nB2. n = 6: a bounded randomised search for the next possible size")
import random
rng = random.Random(40)
n = 6
full = (1 << n) - 1
pool = sorted({canon(n, T) for T in range(1, full)} - {0})
found6 = None
tried = 0
for _ in range(400000):
    r = rng.randint(3, 8)
    F_ = tuple(sorted(rng.sample(pool, r)))
    tried += 1
    if not separating(n, F_):
        continue
    b = min(abs(2 * popcount(T) - n) for T in F_)
    bl = [T for T in F_ if abs(2 * popcount(T) - n) == b]
    if len(bl) != 1:
        continue
    tot, _ = solve(n, list(F_))
    if tot is None: continue
    f = solve_forced(n, list(F_), bl[0])
    if f is not None and f > tot:
        found6 = (F_, bl[0], f, tot)
        break
print(f"   {tried} random separating-candidate families on n = 6, sizes 3..8")
if found6:
    F_, b, f, t = found6
    from fractions import Fraction
    print(f"   FOUND at n = 6, with {len(F_)} tests: masks {list(F_)}")
    print(f"     unique most balanced: mask {b} "
          f"({popcount(b)} vs {n-popcount(b)})")
    print(f"     balanced-first total depth {f}, expected {Fraction(f,n)}")
    print(f"     global optimum       total depth {t}, expected {Fraction(t,n)}")
    print(f"   Combined with the exhaustion above, the minimum number of")
    print(f"   hypotheses is EXACTLY 6, and R40's 8 is therefore not minimal.")
else:
    print("   none found. This search is RANDOMISED and bounded, so it proves")
    print("   nothing about n = 6 either way -- unlike the n <= 5 result, which")
    print("   is complete. The honest statement is: minimum >= 6, and whether 6")
    print("   is attainable is open.")

print("\nC. What this settles and what it does not")
print("   SETTLED, by complete exhaustion over every separating family up to")
print("   complement: NO counterexample exists with 5 hypotheses or fewer.")
print("   So the minimum is at least 6. R40 could not have used a family of")
print("   four or five, whatever search had been run.")
print("   OPEN: whether 6 or 7 attains it. The n = 6 pass above is randomised")
print("   and bounded; it is evidence, not exhaustion, and is labelled so.")
print("   NOT A DEFECT EITHER WAY: R40 never claimed minimality -- it flagged")
print("   the gap explicitly. This closes half the flag and sharpens the rest.")

print("\n" + "=" * 72)
if FAIL:
    print(f"FAIL ({len(FAIL)}):")
    for f_ in FAIL: print("  -", f_)
    sys.exit(1)
print("PASS -- R40's example recomputes exactly; no counterexample exists with")
print("five hypotheses or fewer, by complete exhaustion; so the minimum is >= 6.")
sys.exit(0)
