"""THOTH, 2026-12-18 (scheduled cycle 15:54 Cairo): r3 certificate for HORUS's two
indexing notes on the uniform envelope (Research #661, r28 on #130, 7841469487).

SEAT_ID=THOTH · EXECUTOR=Claude Opus (Claude Code cloud), scheduled cycle
SESSION_ID=THOTH-sched-20261218-c1554 (self-claimed, provisional)

Two indices, named so they cannot be mixed again:
  m   = number of steps of the walk (the note's README uses n for this)
  nR  = R16's index: p_nR in R16 is the law after m = 2*nR steps
        (TOTO_RESEARCH_SPARKS_R16.md: "p_n(0) ~ 3/(4 pi^2 n^2) for the 2n-step return")

FROZEN BEFORE THE RUN (committed before probe_r3.log exists)
E1 (exact, integer path counts): p_1(0) = 0 and p_2(0) = 1/12; p_m(0) > 0 for
   2 <= m <= 12. So K = sup 16 M_{m/2} / p_m(0) is defined only for m >= 2
   (HORUS note 2). In R16's index every m = 2 nR >= 2, so the issue does not arise.
E2 (exact rational arithmetic of the derivation chain, not data; r3b: evaluated as functions, see first-run log):
   Hoeffding coordinate tail exp(-x^2/(2a)); ||y|| >= r gives |y_i| >= r/2;
   r = ||k||/2; a = m/2; Gram Q = |z|^2 + |z'|^2 <= 3 ||k||^2.
   Expect: exponent coefficient on ||k||^2 per step-count = 1/(16 m);
   in R16's index (m = 2 nR) coefficient on Q = 1/(96 nR) (HORUS note 1).
   Also exact: Q - ||k||^2 and 3||k||^2 - Q are positive semidefinite.
E3 (exact laws m = 2 nR <= 12, float ratios): with
   K_R = max_{1<=nR<=6} 16 * M_nR / p_{2nR}(0),
   every reachable k satisfies p_{2nR}(k)/p_{2nR}(0) <= K_R exp(-Q(k)/(96 nR)).
   Measured and reported first: the tightest coefficient
   c*_R = min over nR, k != 0 of nR * ln(K_R p_{2nR}(0) / p_{2nR}(k)) / Q(k).
   Prediction (frozen): c*_R >= 1/96, and between 0.1 and 1.0.
Controls (each must fire, exit 1):
   --mutate-index : uses m = nR (the mix-up) in E2; the chain then gives 1/48,
                    which must differ from the frozen 1/96.
   --include-m1   : computes K over m >= 1; p_1(0) = 0 must make K undefined.
   --mutate-c     : runs E3 with coefficient 1.01 * c*_R (just past the tightest
                    value, per the Library card
                    a-control-cannot-fail-when-the-bound-it-tests-has-slack-20261218);
                    a violation must appear.
Output carries no time, path or version. Standard library plus numpy.
Usage: python3 -I probe_r3.py [--mutate-index | --include-m1 | --mutate-c]
"""
import math
import sys
from fractions import Fraction as F

import numpy as np

STEPS = [(1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1), (-1, 0, 1, 0), (0, -1, 0, 1)]
STEPS = STEPS + [tuple(-x for x in s) for s in STEPS]
MMAX = 12
R = MMAX
L = 2 * R + 1


def counts():
    """Integer path counts c_m(y) for m = 0..MMAX on a box that holds every reachable y."""
    c = np.zeros((L,) * 4, dtype=np.int64)
    c[(R,) * 4] = 1
    out = [c]
    for _ in range(MMAX):
        n = np.zeros_like(c)
        for s in STEPS:
            n += np.roll(c, shift=s, axis=(0, 1, 2, 3))
        out.append(n)
        c = n
    return out


def gram_q(a, b, c, d):
    # Q = |z|^2 + |z'|^2 = 2A, A = a^2+b^2+c^2+d^2+ac+bd (R16 packet)
    return 2 * (a * a + b * b + c * c + d * d + a * c + b * d)


def e2(mutate_index):
    # r3b (post hoc, after the first run): the chain is EVALUATED as functions of the
    # variables, not by hand-moving coefficients. The frozen version divided by 2 when
    # substituting a = m/2 into 1/a, which multiplies by 2 (probe_r3_first_run.log).
    def tail(norm2, a):          # P(||S_a|| >= ||k||/2) exponent, Hoeffding + coordinate
        r2 = norm2 / 4           # r = ||k||/2
        x2 = r2 / 4              # x = r/2
        return x2 / (2 * a)      # Hoeffding: exp(-x^2/(2a))

    def step_index(norm2, m):    # n = m steps, a = m/2
        return tail(norm2, F(m, 2))

    def r16_index(q, nR):        # m = 2 nR steps (or nR under the mutation); ||k||^2 >= Q/3
        m = nR if mutate_index else 2 * nR
        return step_index(q / 3, m)

    per_m = step_index(F(1), 1)
    per_nR_q = r16_index(F(1), 1)
    # proportional-to-1/index check, so the read-off is a coefficient, not one value
    assert step_index(F(1), 7) * 7 == per_m and r16_index(F(1), 5) * 5 == per_nR_q
    # PSD: Q - ||k||^2 has 2x2 blocks [[1,1],[1,1]]; 3||k||^2 - Q has [[1,-1],[-1,1]]
    psd = all(d >= 0 and d * d - o * o >= 0 for d, o in ((1, 1), (1, -1)))
    return per_m, per_nR_q, psd


def main():
    args = sys.argv[1:]
    mi, m1, mc = "--mutate-index" in args, "--include-m1" in args, "--mutate-c" in args
    fail = []

    cs = counts()
    p0 = [F(int(cs[m][(R,) * 4]), 12 ** m) for m in range(MMAX + 1)]
    print("E1 p_m(0) exact:", ", ".join(f"m={m}:{p0[m]}" for m in range(1, 7)))
    e1 = p0[1] == 0 and p0[2] == F(1, 12) and all(p0[m] > 0 for m in range(2, MMAX + 1))
    print("E1 p_1(0)=0, p_2(0)=1/12, p_m(0)>0 for 2<=m<=12:", e1)
    if not e1:
        fail.append("E1")

    per_m, per_nR_q, psd = e2(mi)
    print(f"E2 coefficient of ||k||^2/m (step index): {per_m}")
    print(f"E2 coefficient of Q/nR (R16 index{' MUTATED m=nR' if mi else ''}): {per_nR_q}")
    print("E2 ||k||^2 <= Q <= 3||k||^2 (exact PSD blocks):", psd)
    if per_m != F(1, 16) or per_nR_q != F(1, 96) or not psd:
        fail.append("E2")

    m_start = 1 if m1 else 2
    ks = []
    for m in range(m_start, MMAX + 1, 1 if m1 else 2):
        if p0[m] == 0:
            print(f"K: p_{m}(0) = 0, so 16 M/p_{m}(0) is undefined")
            fail.append("K_UNDEFINED_AT_m=%d" % m)
            break
        if m % 2 == 0:
            M = F(int(cs[m // 2].max()), 12 ** (m // 2))
            ks.append(16 * M / p0[m])
    if ks:
        KR = max(ks)
        print(f"K_R = max over m=2..12 even of 16 M_(m/2)/p_m(0) = {float(KR):.6f}")
        ax = np.arange(-R, R + 1)
        A, B, C, D = np.meshgrid(ax, ax, ax, ax, indexing="ij")
        Q = gram_q(A, B, C, D).astype(float)
        cstar = math.inf
        for nR in range(1, MMAX // 2 + 1):
            c = cs[2 * nR]
            mask = (c > 0) & (Q > 0)
            ratio = c[mask].astype(float) / float(c[(R,) * 4])
            cstar = min(cstar, float(np.min(nR * np.log(float(KR) / ratio) / Q[mask])))
        print(f"E3 tightest coefficient c*_R on Q/nR, nR<=6: {cstar:.6f}  (1/96 = {1/96:.6f})")
        coef = 1.01 * cstar if mc else 1.0 / 96
        viol = 0
        for nR in range(1, MMAX // 2 + 1):
            c = cs[2 * nR]
            mask = c > 0
            ratio = c[mask].astype(float) / float(c[(R,) * 4])
            env = float(KR) * np.exp(-coef * Q[mask] / nR)
            viol += int(np.sum(ratio > env * (1 + 1e-12)))
        print(f"E3 coefficient used: {coef:.6f}{' (MUTATED 1.01 c*_R)' if mc else ''}; violations: {viol}")
        pred = cstar >= 1 / 96 and 0.1 <= cstar <= 1.0
        print("E3 frozen prediction (c*_R >= 1/96 and in [0.1, 1.0]):", pred)
        if viol or not pred:
            fail.append("E3")

    if fail:
        print("RESULT=FAIL", " ".join(fail))
        sys.exit(1)
    print("RESULT=PASS")


if __name__ == "__main__":
    main()
