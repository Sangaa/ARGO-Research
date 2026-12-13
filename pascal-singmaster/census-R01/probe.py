#!/usr/bin/env python3
"""Is the frozen uniform quadratic bound bounding anything?

The frozen theorem (referee/SINGMASTER_UNIFORM_QUADRATIC_BOUND_FROZEN_V3) states
that for t >= 2, k >= 1 in canonical position, every solution of

    C(n, k) = C(n - t, k + t)

satisfies n < 200 t^2. The programme has spent its effort on the size of the
bound. Nobody appears to have asked the prior question: inside that bound, are
there any solutions at all?

This probe answers it exhaustively for small t -- every (n, k) pair with
n < 200 t^2, no sampling, no pruning heuristic, exact integer binomials.

It also runs a control that the search can find solutions: the two known
t = 1 coincidences, C(15,5) = C(14,6) = 3003 and C(104,39) = C(103,40).

Declared falsifier: if any solution with t >= 2 is found inside the bound, the
census is non-empty and this probe exits 1 reporting it. A zero count is only
meaningful because the control shows the same code finds the t = 1 solutions.
"""
import sys, time
from math import comb

def census(t, limit):
    """Every (n,k) with n < limit, k >= 1, k+t <= n-t. Returns solutions and pair count."""
    found, pairs = [], 0
    for n in range(1, limit):
        for k in range(1, n - 2 * t + 1):
            if k + t > n - t:
                break
            pairs += 1
            if comb(n, k) == comb(n - t, k + t):
                found.append((n, k, t))
    return found, pairs

def control():
    """The same routine must find the two known t=1 solutions."""
    found, _ = census(1, 110)
    return found

def main(argv):
    ts = [int(x) for x in argv] or [2, 3, 4]
    ctrl = control()
    print(f"CONTROL t=1, n<110: {ctrl}")
    if (15, 5, 1) not in ctrl or (104, 39, 1) not in ctrl:
        print("RESULT=FAIL (control did not recover the known t=1 solutions)")
        return 1
    print("  control recovers C(15,5)=C(14,6)=3003 and C(104,39)=C(103,40); the search works.\n")

    total_pairs, total_found = 0, []
    for t in ts:
        limit = 200 * t * t
        t0 = time.time()
        found, pairs = census(t, limit)
        total_pairs += pairs
        total_found += found
        print(f"t={t}: every (n,k) with n < {limit:<6d} {pairs:>10,} pairs  "
              f"{time.time()-t0:7.1f}s  solutions: {found if found else 'NONE'}")

    print(f"\ntotal pairs tested: {total_pairs:,}")
    if total_found:
        print(f"SOLUTIONS FOUND with t>=2: {total_found}")
        print("RESULT=FAIL (the bound is not vacuous; the census is non-empty)")
        return 1
    print("no solution with t >= 2 exists anywhere inside the theorem's own bound,")
    print("for the t values tested. The bound is effective and, so far, vacuous.")
    print("RESULT=PASS")
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
