#!/usr/bin/env python3
"""Direct test of the two analytic lemmas R16 delegates to R12.

R16 establishes its algebraic inputs itself (covariance I/2, covolume 3, a
single modulus-one characteristic point, A >= ||k||^2/2) and those inputs are
separately certified in reviews/CLAUDE_REV_R16_LLT_INPUTS_2026-12-02.md.  What
R16 does NOT redo is the analysis: it says the local limit theorem and the
Gaussian envelope "follow as in R12".  R12's proof was written for the
nearest-neighbour Z^4 walk -- a different step law, a different characteristic
function, and a parity structure this walk does not have.

This probe tests the two delegated lemmas on R16's OWN walk:

  L1  p(return after 2n steps) ~ 3/(4 pi^2 n^2)
  L2  p_m(k)/p_m(0) <= K exp(-c ||k||^2 / m), uniformly in k

Return probabilities are computed EXACTLY, not sampled: the grid average of
phi^m over (2 pi Z / N)^4 equals sum over k = 0 mod N of p_m(k), and a step
moves each coordinate by at most 1, so p_m(k) = 0 unless max|k_i| <= m.  For
m < N there is no aliasing and the grid average is exactly p_m(0).  The same
argument makes the inverse transform of phi^m exactly the law of the walk.

Falsifiers, declared before running:
  F1  the Richardson extrapolant 2r(2n) - r(n) of the ratio to 3/(4 pi^2 n^2)
      does not approach 1 (tested: within 0.01 at n = 10)
  F2  the envelope sup over reachable k exceeds K = 2 at c = 1/8 for any m
  F3  any grid point other than the origin has |phi| > 0.999

--mutate-covolume multiplies the predicted constant by the covolume of the
octagon lineage instead of this lattice's 3, and must trip F1.
"""
import sys, math
import numpy as np

N = 64                      # exact for every m < 64
MS_ENVELOPE = (12, 20, 28, 36)
C_ENV, K_ENV = 1.0/8.0, 2.0

STEPS = [(1,0,0,0),(0,1,0,0),(0,0,1,0),(0,0,0,1),(-1,0,1,0),(0,-1,0,1),
         (-1,0,0,0),(0,-1,0,0),(0,0,-1,0),(0,0,0,-1),(1,0,-1,0),(0,1,0,-1)]
# zeta^j in the basis 1, zeta, zeta^2, zeta^3 with zeta^4 = zeta^2 - 1.

def main(argv):
    mutate = "--mutate-covolume" in argv
    covolume = 2.0 if mutate else 3.0      # this lattice's covolume is 3
    fired = []

    ax = 2*np.pi*np.arange(N)/N
    T = np.meshgrid(*[ax]*4, indexing="ij")
    phi = sum(np.cos(sum(si*Ti for si, Ti in zip(s, T))) for s in STEPS)/12.0
    del T

    # ---- the step law really is the one R16 describes -------------------
    for p in (1, 5):
        v = np.array([sum(ci*np.exp(1j*math.pi*p*j/6) for j, ci in enumerate(c))
                      for c in STEPS])
        cov = np.array([[np.mean(v.real**2), np.mean(v.real*v.imag)],
                        [np.mean(v.imag*v.real), np.mean(v.imag**2)]])
        print(f"cov of embedding zeta^{p}: diag={cov[0,0]:.6f},{cov[1,1]:.6f} "
              f"offdiag={cov[0,1]:.2e}")
        if abs(cov[0,0]-0.5) > 1e-12 or abs(cov[1,1]-0.5) > 1e-12 or abs(cov[0,1]) > 1e-12:
            fired.append("embedded covariance is not I/2")
    v1 = np.array([sum(ci*np.exp(1j*math.pi*1*j/6) for j, ci in enumerate(c)) for c in STEPS])
    v5 = np.array([sum(ci*np.exp(1j*math.pi*5*j/6) for j, ci in enumerate(c)) for c in STEPS])
    cross = max(abs(np.mean(v1.real*v5.real)), abs(np.mean(v1.real*v5.imag)))
    print(f"cross-covariance between the two places: {cross:.2e}")
    if cross > 1e-12:
        fired.append("the two places are not uncorrelated")

    # ---- F3: a single modulus-one point ---------------------------------
    off = np.abs(phi).copy(); off[0,0,0,0] = 0.0
    big = int((np.abs(phi) > 0.999).sum())
    print(f"\nphi(0)={phi[0,0,0,0]:.12f}  max|phi| off origin={off.max():.12f}  "
          f"points with |phi|>0.999: {big}")
    if big != 1:
        fired.append("F3: more than one near-modulus-one point")
    del off

    # ---- F1: the asserted constant --------------------------------------
    print("\n  2n    exact p_2n(0)     predicted         ratio")
    ratio, P = {}, np.ones((N,)*4)
    for m in range(1, 41):
        P *= phi
        if m % 2 == 0 and m >= 10:
            exact = float(P.mean())
            n = m//2
            pred = covolume/(4*math.pi**2*n**2)
            ratio[n] = exact/pred
            print(f"  {m:3d}   {exact:.6e}     {pred:.6e}     {ratio[n]:.4f}")
    print("\n  Richardson 2r(2n)-r(n) (-> 1 iff the constant is right)")
    extrap = {}
    for n in (6, 8, 10):
        extrap[n] = 2*ratio[2*n] - ratio[n]
        print(f"    n={n:3d}:  {extrap[n]:.5f}")
    if abs(extrap[10] - 1.0) > 0.01:
        fired.append(f"F1: extrapolant {extrap[10]:.5f} is not within 0.01 of 1")
    del P

    # ---- F2: the uniform Gaussian envelope ------------------------------
    f = np.fft.fftfreq(N, d=1.0/N); g = f**2
    K2 = (g[:,None,None,None]+g[None,:,None,None]
          +g[None,None,:,None]+g[None,None,None,:])
    a = np.abs(f)
    Kinf = np.maximum.reduce([
        np.broadcast_to(a[:,None,None,None], (N,)*4),
        np.broadcast_to(a[None,:,None,None], (N,)*4),
        np.broadcast_to(a[None,None,:,None], (N,)*4),
        np.broadcast_to(a[None,None,None,:], (N,)*4)])
    print(f"\n  sup over reachable k of p_m(k)/p_m(0)*exp(+{C_ENV}||k||^2/m)")
    for m in MS_ENVELOPE:
        law = np.fft.ifftn(phi**m).real
        p0 = law[0,0,0,0]
        val = np.where(Kinf <= m, (np.maximum(law, 0)/p0)*np.exp(C_ENV*K2/m), 0.0)
        k_emp = float(val.max())
        print(f"    m={m:3d}  K_emp={k_emp:.4f}")
        if k_emp > K_ENV:
            fired.append(f"F2: envelope constant {k_emp:.3f} exceeds {K_ENV} at m={m}")
        del law, val

    print()
    if fired:
        for x in fired:
            print("FALSIFIER_FIRED:", x)
        print("RESULT=FAIL")
        return 1
    print("RESULT=PASS  (both delegated lemmas hold for this walk as stated)")
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
