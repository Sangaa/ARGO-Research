"""THOTH, 2026-12-18: certificate for the explicit uniform Gaussian envelope of R16's walk.

SEAT_ID=THOTH · EXECUTOR=Claude Opus 5.5 (Claude Code cloud, interactive)
SESSION_ID=THOTH-64efdee7bd5347c3aecefd3b3c266a42 (self-claimed)

Walk (R16; coefficient coordinates on Z^4 = Z[zeta_12], as in the transfer packet):
twelve equally likely steps +/- e0, e1, e2, e3, (e2 - e0), (e3 - e1).

FROZEN BEFORE THE RUN (committed before probe.log exists)
A (exact) Strong aperiodicity: |phi(theta)| = 1 on the torus only at theta = 0.
  Argument: phi = (1/6) sum_s cos<theta,s> over the six step directions s.
  |phi| = 1 forces every cos = +1, or every cos = -1. So <theta,s> lies in pi*Z for
  all s, the e_i among them, so theta = pi*eps with eps in {0,1}^4. Each step then
  has parity <eps,s> mod 2, and these parities must all be equal. Check: over all
  16 eps, only eps = 0 gives uniform parity.
B (exact) Every step coordinate lies in {-1, 0, 1}. This is Hoeffding's range for
  each coordinate: P(|S_a^(i)| >= x) <= 2 exp(-x^2/(2a)).
C (derived, then checked on exact laws) Halving bound at n = 2a:
    p_n(k) <= 16 * M_a * exp(-||k||^2 / (16 n)),   where M_a = max_y p_a(y).
  Derivation: p_n = p_a * p_a. On {||y|| >= ||k||/2} bound p_a(k-y) by M_a; otherwise
  ||k-y|| >= ||k||/2 and bound p_a(y) by M_a. In R^4, ||y|| >= r gives some
  |y_i| >= r/2, so P(||S_a|| >= r) <= 8 exp(-r^2/(8a)). Put r = ||k||/2 and a = n/2.
  Check: for a = 2..12 (n <= 24), every reachable k satisfies the inequality.
  F1: any violation -> exit 1.
  Also printed: M_a / p_n(0). The local CLT predicts it tends to 4. This is a
  bounded proxy for the constant K, not a proof that K is bounded.
Control: --mutate replaces 1/16 by 1 (an envelope too strong to hold). F1 must then
  fire and exit 1, or the check cannot fail.
Output carries no time, path or version.
Usage: python3 -I probe.py [--mutate]
"""
import itertools, math, sys
import numpy as np

STEPS = [(1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1), (-1, 0, 1, 0), (0, -1, 0, 1)]
STEPS = STEPS + [tuple(-x for x in s) for s in STEPS]
NMAX = 24


def part_a():
    uniform = []
    for eps in itertools.product((0, 1), repeat=4):
        par = {sum(e * x for e, x in zip(eps, s)) % 2 for s in STEPS}
        if len(par) == 1:
            uniform.append(eps)
    return uniform


def main():
    mutate = "--mutate" in sys.argv[1:]
    c = 1.0 if mutate else 1.0 / 16
    ua = part_a()
    print("A uniform-parity eps:", ua)
    a_ok = ua == [(0, 0, 0, 0)]
    b_ok = all(x in (-1, 0, 1) for s in STEPS for x in s) and len(set(STEPS)) == 12
    print("A strong aperiodicity (only theta=0):", a_ok)
    print("B step coordinates in {-1,0,1}, 12 distinct steps:", b_ok)
    if not (a_ok and b_ok):
        print("RESULT=FAIL"); sys.exit(1)
    L = 2 * NMAX + 1
    p = np.zeros((L,) * 4); p[(NMAX,) * 4] = 1.0
    reach = np.zeros((L,) * 4, dtype=bool); reach[(NMAX,) * 4] = True
    idx = np.indices((L,) * 4) - NMAX
    norm2 = (idx ** 2).sum(axis=0).astype(float)
    del idx
    laws, maxima = {}, {}
    for m in range(1, NMAX + 1):
        q = np.zeros_like(p); r = np.zeros_like(reach)
        for s in STEPS:
            q += np.roll(p, s, axis=(0, 1, 2, 3)); r |= np.roll(reach, s, axis=(0, 1, 2, 3))
        p = q / 12.0; reach = r
        maxima[m] = float(p[reach].max())
        if m % 2 == 0 and m >= 4:
            laws[m] = (p.copy(), reach.copy())
    print("C halving envelope, c =", "1 (MUTANT)" if mutate else "1/16")
    worst = 0.0
    for n in sorted(laws):
        a = n // 2
        pn, rn = laws[n]
        bound = 16.0 * maxima[a] * np.exp(-c * norm2 / n)
        ratio = float((pn[rn] / bound[rn]).max())
        worst = max(worst, ratio)
        p0 = float(pn[(NMAX,) * 4])
        print("  n=%2d max p_n/bound=%.6f  M_a/p_n(0)=%.6f" % (n, ratio, maxima[a] / p0))
    print("C worst ratio over all n:", "%.6f" % worst)
    if worst > 1.0:
        print("F1 fired: the envelope is violated"); print("RESULT=FAIL"); sys.exit(1)
    print("RESULT=PASS (finite n only; the uniform-in-n statement is the derivation, not this table)")


if __name__ == "__main__":
    main()
