#!/usr/bin/env python3
"""The dps=40 / dps=80 discriminating arm for the R18 c1 enclosure (ARGO-Research #215).

Why this exists
    #215 carried two disjoint enclosures of the same quantity: HORUS's mpmath.iv
    interval and a later `decimal` backend, apart by 5.689e-28.  The decimal
    certificate named, in advance, the one experiment that would decide which was
    wrong:  re-run the same grid sum under mpmath.iv at two working precisions.
        disjoint  -> the dps=40 endpoints are the defect
        agreeing  -> the decimal backend is
    Neither the ChatGPT runtime nor the cloud container had mpmath, so neither
    could run it.  This is that run.

Result (see the .log beside this file)
    dps=40 and dps=80 agree, dps=80 lies inside HORUS's published interval, and
    both are disjoint from the decimal backend.  The decimal backend was the
    outlier; its cause was found by HORUS at #130/7334497441 -- a Decimal unary
    minus rounding to the ambient 28-digit context -- and fixed in #220, after
    which all three backends agree.

Environment, and why this file is NOT in the test gate
    mpmath is not installed in this repository's CI or in the cloud container,
    and the package index is unreachable from the container.  This ran on the
    Owner's connected Windows machine with mpmath installed into a temporary
    directory.  A gate step that cannot run is a step that cannot fail, so this
    stays out of tests.yml and is reproduced by hand with the command below.

Usage
    python3 claude_rev_r18_iv_precision_arm.py <dps>
"""
import sys, time
from collections import Counter

try:
    from mpmath import iv
    import mpmath
except ModuleNotFoundError:
    sys.exit("UNAVAILABLE: mpmath is not installed here. This arm is "
             "environment-bound by design; see the module docstring.")

DPS = int(sys.argv[1]) if len(sys.argv) > 1 else 40
iv.dps = DPS
L, N = 14, 16

t0 = time.time()
counts = Counter()
for a in range(-L, L + 1):
    for b in range(-L, L + 1):
        for c in range(-L, L + 1):
            for d in range(-L, L + 1):
                counts[(a*a + b*b + c*c + d*d + a*c + b*d, a*b + b*c + c*d)] += 1
vectors = (2*L + 1) ** 4
print(f"mpmath {mpmath.__version__}  iv.dps={DPS}  vectors={vectors}  groups={len(counts)}")

# census asserted, not assumed: both earlier reports state these two figures
assert vectors == 707281, vectors
assert len(counts) == 49509, len(counts)

R3 = iv.sqrt(3)
T = iv.log(2 + R3) / 2

zer = [(A, m) for (A, B), m in counts.items() if B == 0]
pos = [(A, B, m) for (A, B), m in counts.items() if B > 0]
neg = [(A, B, m) for (A, B), m in counts.items() if B < 0]
assert sorted((A, -B, m) for A, B, m in neg) == sorted(pos), "B symmetry broken"

Q = iv.mpf(0)
for j in range(N):
    x = T * j / N
    e, ei = iv.exp(2 * x), iv.exp(-2 * x)
    h, k = (e + ei) / 2, (e - ei) / 2
    cj = iv.cos(2 * iv.pi * j / N)
    F = iv.mpf(0)
    for A, m in zer:
        F += m * iv.exp(-(A * h))
    for A, B, m in pos:
        base, sk = -(A * h), B * R3 * k
        F += m * (iv.exp(base - sk) + iv.exp(base + sk))
    Q += F * cj / N
    print(f"  node {j+1}/{N} done  t={time.time()-t0:.0f}s", flush=True)

print(f"Q_real_lo = {mpmath.nstr(Q.a, 60)}")
print(f"Q_real_hi = {mpmath.nstr(Q.b, 60)}")
print(f"width     = {mpmath.nstr(Q.b - Q.a, 6)}")
print(f"elapsed   = {time.time()-t0:.0f}s")
