#!/usr/bin/env python3
"""The same census, made near-linear instead of quadratic.

Two observations, both exact, neither needing new mathematics beyond frozen V3's
own §3 identity.

1. THE FACTORIAL CANCELLATION. V3 §3 already notes that
   `prod_{i<t}(n-i) * prod_{j=1..t}(k+j) = prod_{r<2t}(n-k-r)` is the equation
   `C(n,k) = C(n-t,k+t)` with the factorials cancelled. Comparing those two
   products is comparing 2t integers each below n, instead of two binomial
   coefficients with thousands of digits. For t=13, n~10^4 that is the
   difference between products of ~10^104 and binomials of ~10^3000.

2. STRICT MONOTONICITY IN k. Write f(k) = C(n,k)/C(n-t,k+t). Then

       f(k+1)/f(k) = (n-k)(k+t+1) / [(k+1)(n-2t-k)]

   and the numerator minus the denominator is exactly

       (n-k)(k+t+1) - (k+1)(n-2t-k) = t(n+k+2) > 0

   for every t >= 1 and every k in range. So f is STRICTLY INCREASING in k, and
   for each (n,t) there is AT MOST ONE k with f(k) = 1 -- findable by binary
   search in O(log n) exact comparisons rather than by scanning all k.

Together these turn the census from O(n^2) big-integer binomials per t into
O(n log n) small-integer product comparisons. That is what brings t = 11 and
t = 13 into reach; the brute-force probe did not finish t = 11 inside two hours.

The monotonicity is also a result in its own right, small but worth stating:
**the equal-displacement equation has at most one solution k for each (n,t).**
That is a structural fact about the family, not an artefact of the search.

Validation is not optional here and is built in: `--verify` re-runs the brute
force on a small range and requires the two methods to agree pair for pair,
including recovering C(15,5)=C(14,6) and C(104,39)=C(103,40).

Usage:
    python3 -I census_fast.py --verify
    python3 -I census_fast.py --frozen 2 3 4        # inside 200t^2
    python3 -I census_fast.py --proposed 5 7 11 13  # inside PR #247's bounds
    python3 -I census_fast.py --proposed-all        # every t from 2 to 40

Exit 1 on any disagreement with brute force, or on any solution with t >= 2.
Standard library only, exact integers throughout, no float anywhere.
"""
from __future__ import annotations

import argparse
import sys
import time
from math import comb, prod

# PR #247's residue-class bounds at head 307f43bb (DRAFT, conditional).
B_PROPOSED = {0: 12, 1: 54, 2: 8, 3: 4, 4: 8, 5: 54}
FROZEN_C = 200


def left(n: int, k: int, t: int) -> int:
    """prod_{i<t}(n-i) * prod_{j=1..t}(k+j)."""
    return prod(range(n - t + 1, n + 1)) * prod(range(k + 1, k + t + 1))


def right(n: int, k: int, t: int) -> int:
    """prod_{r<2t}(n-k-r)."""
    return prod(range(n - k - 2 * t + 1, n - k + 1))


def solve_row(n: int, t: int):
    """The unique k in [1, n-2t] with C(n,k) = C(n-t,k+t), or None.

    Unique by the strict monotonicity above. Binary search on the sign of
    left - right, which is increasing in k.
    """
    lo, hi = 1, n - 2 * t
    if hi < lo:
        return None
    while lo <= hi:
        mid = (lo + hi) // 2
        d = left(n, mid, t) - right(n, mid, t)
        if d == 0:
            return mid
        if d < 0:
            lo = mid + 1
        else:
            hi = mid - 1
    return None


def census_fast(t: int, limit: int):
    found = []
    for n in range(2 * t + 2, limit):
        k = solve_row(n, t)
        if k is not None:
            found.append((n, k, t))
    return found


def census_brute(t: int, limit: int):
    """The original O(n^2) exact-binomial scan, kept only to check the fast one."""
    found, pairs = [], 0
    for n in range(1, limit):
        for k in range(1, n - 2 * t + 1):
            if k + t > n - t:
                break
            pairs += 1
            if comb(n, k) == comb(n - t, k + t):
                found.append((n, k, t))
    return found, pairs


def verify() -> bool:
    """The fast method must agree with brute force everywhere it is run, and
    must recover the two known t=1 coincidences. Without this the speed is
    worthless."""
    print("VERIFY -- fast method against the exact-binomial brute force")
    ok = True

    # the two known solutions, which only exist at t = 1
    fast1 = census_fast(1, 130)
    print(f"  t=1, n<130  fast: {fast1}")
    if (15, 5, 1) not in fast1 or (104, 39, 1) not in fast1:
        print("  FAIL: the fast method lost a known solution")
        ok = False

    for t in range(1, 7):
        limit = 220
        f = census_fast(t, limit)
        b, pairs = census_brute(t, limit)
        agree = sorted(f) == sorted(b)
        print(f"  t={t}  n<{limit}  fast {str(f) if f else 'NONE':<22} "
              f"brute {str(b) if b else 'NONE':<22} {pairs:>7,} pairs  "
              f"{'AGREE' if agree else 'DISAGREE'}")
        if not agree:
            ok = False

    # monotonicity, which the binary search depends on, re-checked directly
    bad = []
    for t in range(1, 8):
        for n in range(2 * t + 3, 150):
            signs = [left(n, k, t) - right(n, k, t)
                     for k in range(1, n - 2 * t + 1)]
            if any(signs[i] >= signs[i + 1] for i in range(len(signs) - 1)):
                bad.append((n, t))
    print(f"  left-right strictly increasing in k over every tested (n,t): "
          f"{'YES' if not bad else f'NO {bad[:3]}'}")
    if bad:
        ok = False

    # the identity the monotonicity proof rests on
    idbad = [(n, t, k) for n in range(1, 120) for t in range(1, 15)
             for k in range(0, n)
             if (n - k) * (k + t + 1) - (k + 1) * (n - 2 * t - k)
             != t * (n + k + 2)]
    print(f"  (n-k)(k+t+1) - (k+1)(n-2t-k) == t(n+k+2) identically: "
          f"{'YES' if not idbad else f'NO {idbad[:3]}'}")
    if idbad:
        ok = False
    return ok


def run(ts, mode) -> int:
    print(f"CENSUS -- {mode} bounds, binary search on the cancelled identity")
    solutions = []
    for t in ts:
        limit = (FROZEN_C if mode == "frozen" else B_PROPOSED[t % 6]) * t * t
        t0 = time.time()
        found = census_fast(t, limit)
        solutions += found
        print(f"  t={t:3d}  n < {limit:8d}  {time.time() - t0:8.1f}s  "
              f"{found if found else 'NONE'}", flush=True)
    if solutions:
        print(f"FALSIFIED: solution with t >= 2: {solutions}")
        return 1
    print(f"RESULT=NONE for t in {min(ts)}..{max(ts)}"
          + (" (conditional on PR #247)" if mode == "proposed" else ""))
    return 0


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--verify", action="store_true")
    p.add_argument("--frozen", nargs="*", type=int)
    p.add_argument("--proposed", nargs="*", type=int)
    p.add_argument("--proposed-all", action="store_true")
    a = p.parse_args()
    if a.verify or not (a.frozen or a.proposed or a.proposed_all):
        if not verify():
            print("\nFALSIFIED: the fast method disagrees with brute force")
            return 1
        print("  verification PASS\n")
    rc = 0
    if a.frozen:
        rc |= run(sorted(a.frozen), "frozen")
    if a.proposed:
        rc |= run(sorted(a.proposed), "proposed")
    if a.proposed_all:
        rc |= run(list(range(2, 41)), "proposed")
    return rc


if __name__ == "__main__":
    sys.exit(main())
