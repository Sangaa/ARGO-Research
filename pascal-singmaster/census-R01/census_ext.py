#!/usr/bin/env python3
"""Census R01 extension -- t = 5..16 under the PROPOSED residue-class bounds.

CONDITIONAL PROBE. The bounds used here are NOT the frozen theorem's 200 t^2.
They are the residue-class bounds proposed in ARGO-Research PR #247 (HORUS,
DRAFT, under independent review at the time of writing):

    t % 6 == 0        n < 16 t^2
    t % 6 in (1, 5)   n < 60 t^2
    t % 6 in (2, 4)   n < 10 t^2
    t % 6 == 3        n <  6 t^2

Any absence result produced here is therefore conditional on that bound being
correct. Under the frozen 200 t^2 bound these t are NOT covered: 200*16^2 is
51200, which is roughly 1.3e9 pairs for t=16 alone.

Falsifier, same direction as probe.py: any solution with t >= 2 inside the
region makes this exit 1 and print it. Exact integer binomials, no sampling,
no pruning heuristic.

Usage:  python3 -I census_ext.py 5 6 7 8 9 10 12 14 15 16
        python3 -I census_ext.py            # the affordable set, as published
"""
import sys
import time
from math import comb

# PR #247 DRAFT, keyed by t % 6. NOT the frozen bound.
B_PROPOSED = {0: 16, 1: 60, 2: 10, 3: 6, 4: 10, 5: 60}

# t values whose proposed bound is still out of reach for an exhaustive sweep
# in this runtime: 60*11^2 = 7260 and 60*13^2 = 10140.
AFFORDABLE = (5, 6, 7, 8, 9, 10, 12, 14, 15, 16)
OUT_OF_REACH = (11, 13)


def bound(t):
    return B_PROPOSED[t % 6] * t * t


def census(t, limit):
    """Every (n, k) with n < limit, k >= 1, k + t <= n - t. Exact, exhaustive."""
    found = []
    pairs = 0
    for n in range(1, limit):
        for k in range(1, n - 2 * t + 1):
            if k + t > n - t:
                break
            pairs += 1
            if comb(n, k) == comb(n - t, k + t):
                found.append((n, k, t))
    return found, pairs


def control():
    """The same routine must find the known t = 1 coincidences, or the count
    of zero means nothing."""
    found, _ = census(1, 110)
    assert (15, 5, 1) in found, found
    assert (104, 39, 1) in found, found
    return found


def main(argv):
    ts = [int(a) for a in argv[1:]] or list(AFFORDABLE)
    print("control (t=1, n<110):", control(), flush=True)
    print("census under the PROPOSED residue-class bounds of PR #247 (DRAFT)",
          flush=True)
    total = 0
    solutions = []
    for t in ts:
        lim = bound(t)
        t0 = time.time()
        found, pairs = census(t, lim)
        total += pairs
        solutions += found
        print(f"  t={t:2d}  t%6={t % 6}  n < {lim:6d}  {pairs:>11,} pairs"
              f"  {time.time() - t0:7.1f}s  {found if found else 'NONE'}",
              flush=True)
    print(f"  total {total:,} pairs")
    if solutions:
        print("FALSIFIED: solution with t >= 2 inside the proposed bound:",
              solutions)
        return 1
    print(f"  out of reach in this runtime: t={OUT_OF_REACH} "
          f"(60t^2 = {[60 * t * t for t in OUT_OF_REACH]})")
    print("RESULT=NONE (conditional on PR #247)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
