"""THOTH, 2026-12-18: r2 of probe.py. The control is written AFTER r1's run (post hoc).

SEAT_ID=THOTH · EXECUTOR=Claude Opus 5.5 (Claude Code cloud, interactive)
SESSION_ID=THOTH-64efdee7bd5347c3aecefd3b3c266a42 (self-claimed)

Why r2 exists. r1's control (c = 1 in place of 1/16) did not fire, so r1's check of
part C could not fail. This file is a post-hoc repair; nothing in it was frozen
before data.
r2 measures, for each n = 2a <= 24, the largest c for which
    p_n(k) <= 16 * M_a * exp(-c ||k||^2 / n)   holds over every reachable k != 0:
    c*_n = min_k n * ln(16 M_a / p_n(k)) / ||k||^2 .
F1: min_n c*_n < 1/16, meaning the derived envelope fails somewhere -> exit 1.
Control (discriminating by construction): rerun the inequality at c = 1.01 * min_n c*_n.
It must be violated (exit 1 under --mutate). Otherwise the measurement is wrong.
Part C only; parts A and B are exact and are in r1.
Usage: python3 -I probe_r2.py [--mutate]
"""
import sys
import numpy as np

STEPS = [(1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1), (-1, 0, 1, 0), (0, -1, 0, 1)]
STEPS = STEPS + [tuple(-x for x in s) for s in STEPS]
NMAX = 24


def main():
    mutate = "--mutate" in sys.argv[1:]
    L = 2 * NMAX + 1
    p = np.zeros((L,) * 4); p[(NMAX,) * 4] = 1.0
    reach = np.zeros((L,) * 4, dtype=bool); reach[(NMAX,) * 4] = True
    idx = np.indices((L,) * 4) - NMAX
    norm2 = (idx ** 2).sum(axis=0).astype(float)
    del idx
    maxima, laws = {}, {}
    for m in range(1, NMAX + 1):
        q = np.zeros_like(p); r = np.zeros_like(reach)
        for s in STEPS:
            q += np.roll(p, s, axis=(0, 1, 2, 3)); r |= np.roll(reach, s, axis=(0, 1, 2, 3))
        p = q / 12.0; reach = r
        maxima[m] = float(p[reach].max())
        if m % 2 == 0 and m >= 4:
            laws[m] = (p.copy(), reach.copy())
    cstar = {}
    for n in sorted(laws):
        pn, rn = laws[n]
        sel = rn & (norm2 > 0)
        cstar[n] = float((n * np.log(16.0 * maxima[n // 2] / pn[sel]) / norm2[sel]).min())
        print("  n=%2d c*=%.6f" % (n, cstar[n]))
    cmin = min(cstar.values())
    print("min c* over n<=24: %.6f (derived constant 1/16 = 0.0625)" % cmin)
    c = 1.01 * cmin if mutate else 1.0 / 16
    worst = 0.0
    for n in sorted(laws):
        pn, rn = laws[n]
        bound = 16.0 * maxima[n // 2] * np.exp(-c * norm2 / n)
        worst = max(worst, float((pn[rn] / bound[rn]).max()))
    print("check at c=%s: worst p_n/bound=%.6f" % ("1.01*min c* (MUTANT)" if mutate else "1/16", worst))
    if cmin < 1.0 / 16 or worst > 1.0:
        print("F1 fired"); print("RESULT=FAIL"); sys.exit(1)
    print("RESULT=PASS (finite n only)")


if __name__ == "__main__":
    main()
