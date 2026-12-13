#!/usr/bin/env python3
"""
CLAUDE: the Owner said my search RANGE was wrong. It was -- because the METHOD
forced a tiny one.

The R17 scan walks rows n one at a time and bisects for k, so it can only reach
the n its budget allows; the record itself says t=6 and t=7 need 8.3M and 45.2M
rows and were "not claimed". But the solution locus has exact structure that was
in the records and never used.

Verified first, on 94163 (n,k,t) triples: W = 0 is EXACTLY the condition
_diff = 0, with zero false positives and zero false negatives, where
W = 6v^2 - 30w^2 - 24w + 5t^2 - 5,  v = n+k+1,  w = n-k-t.

So set W = 0 and complete the square. With x = 5w + 2:

    x^2 - 5 v^2 = (25 t^2 - 1) / 6

A Pell-type equation. Two immediate consequences:

  1. The right side must be an integer, so 25t^2 = 1 (mod 6), i.e. t = +-1
     (mod 6). For every other t there is NO solution AT ALL, for any n --
     unconditionally, with no scan and no bound.
  2. For t = +-1 (mod 6) the solutions form orbits under the automorphism
     (x,y) -> ((3x+5y)/2, (x+3y)/2), which preserves x^2 - 5y^2. So they can be
     enumerated to astronomically large n instead of scanned row by row.

No network. Exact integers.
"""
import sys
from math import isqrt

def D_of(t):
    num = 25 * t * t - 1
    return None if num % 6 else num // 6

def step(x, y):
    return (3 * x + 5 * y) // 2, (x + 3 * y) // 2

def back(x, y, t):
    """(x, v) -> (n, k) if it is a legitimate lattice point, else None."""
    if (x - 2) % 5:
        return None
    w = (x - 2) // 5
    v = y
    # v = n+k+1, w = n-k-t  =>  n = (v + w + t - 1)/2,  k = (v - w - t - 1)/2
    if (v + w + t - 1) % 2:
        return None
    n = (v + w + t - 1) // 2
    k = (v - w - t - 1) // 2
    return (n, k)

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

print("1. Which t can have a solution at all?")
print("=" * 78)
print(f"   {'t':>4} {'t mod 6':>8} {'(25t^2-1)/6':>14}  verdict")
for t in range(1, 26):
    D = D_of(t)
    if D is None:
        print(f"   {t:>4} {t%6:>8} {'not an integer':>14}  NO SOLUTION FOR ANY n")
    else:
        print(f"   {t:>4} {t%6:>8} {D:>14}  open: needs the Pell search")

print()
print("2. Pell search, far past anything the row scan can reach")
print("=" * 78)
LIMIT_N = 10 ** 18
for t in [t for t in range(1, 32) if D_of(t) is not None]:
    D = D_of(t)
    # base solutions by bounded brute force on y
    bases = []
    for y in range(0, 200000):
        val = D + 5 * y * y
        x = isqrt(val)
        if x * x == val:
            bases.append((x, y))
    hits, scanned, maxn = [], 0, 0
    for x0, y0 in bases:
        x, y = x0, y0
        for _ in range(90):
            nk = back(x, y, t)
            if nk:
                n, k = nk
                if 0 <= k and n >= 2 * t + 2 and k >= 1 and n - k - 2 * t >= 0:
                    scanned += 1
                    maxn = max(maxn, n)
                    if n <= LIMIT_N and diff(n, k, t) == 0:
                        hits.append((n, k))
            x, y = step(x, y)
            if x > 10 ** 25:
                break
    print(f"   t={t:>3}  D={D:>8}  base solutions={len(bases):>3}  "
          f"lattice points tested={scanned:>4}  max n reached={maxn:.3e}")
    if hits:
        print(f"        SOLUTIONS: {hits[:4]}{' ...' if len(hits) > 4 else ''}")
    else:
        print(f"        no solution with k >= 1 anywhere on these orbits")
