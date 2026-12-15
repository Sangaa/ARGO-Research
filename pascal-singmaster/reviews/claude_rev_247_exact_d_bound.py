#!/usr/bin/env python3
"""CLAUDE review of ARGO-Research PR #247 (HORUS residue-class bounds).

Three arms.

ARM 1 -- reproduce HORUS's published table independently, from V3's own text
rather than from his script: the 9/4 coefficient sum, the delta=11/20
inequality, the z_i bound, the refined K, and the minimal C per residue class
under exactly his method (coarse 9/4 in three classes, refined K in the +-1
class only). Must agree with PR #247 exactly.

ARM 2 -- HORUS applies his refined-K substitution only to the t = +-1 row,
because that is where the |d_i| <= (11/20)t^2 inequality needed t >= 5. But
the substitution does not need that particular delta: any delta < 1 lowers K,
and his own |d_i| bound already gives delta < 1 in every class. Carrying the
same refinement into the other three rows lowers them too.

ARM 3 -- one correction. HORUS bounds |d_i| by (11t^2+25)/24 + t/4, which is a
rounding-up of what V3's own definition gives. V3 sec.4 defines

    d_i = (W - 5t^2 - 1)/24 - s_i/2 - s_i^2,    s_i = i - (t-1)/2, i = 0..t-1

so at a bracket endpoint (|W| <= 24, V3 sec.6) the exact triangle-inequality
bound is

    |d_i| <= (24 + 5t^2 + 1)/24 + (t-1)/4 + (t-1)^2/4
          =  (11t^2 - 12t + 31)/24 + (t-1)/4.

That is smaller than HORUS's for every t >= 2. Feeding it through the same six
remainder rows of V3 sec.5 lowers every C again. In the t = +-1 class, which
sets the uniform constant, C drops from 30 to 27: n < 54t^2, not 60t^2.

Nothing here touches frozen V3. All three arms are exact rational arithmetic.
Falsifier: if arm 1 disagrees with PR #247's published table, or if arm 3 does
not strictly improve on arm 2 in at least one class, this exits 1.
"""
import sys
from fractions import Fraction as F

U = F(1, 2)                      # the hypothesis tx <= 1/2 of V3 sec.5
PUBLISHED = {0: 8, 1: 30, 2: 5, 3: 3}          # PR #247, keyed by t%6 (1 == +-1)
BRACKET = {0: (11, 1), 1: (24, 0), 2: (3, 9), 3: (8, 16)}   # V3 sec.6, (L, R)
TMIN = {0: 6, 1: 5, 2: 2, 3: 3}                # least t >= 2 in each class
CLASSES = {0: (0,), 1: (1, 5), 2: (2, 4), 3: (3,)}


def coarse_sum():
    """V3 sec.5's displayed six row bounds."""
    return F(1, 2) + F(1, 4) + F(1, 4) + F(1, 12) + F(1, 2) + F(2, 3)


def d_horus(t):
    return F(11 * t * t + 25, 24) + F(t, 4)


def d_exact(t):
    """|d_i| at a bracket endpoint, straight from V3's definition of d_i."""
    return F(11 * t * t - 12 * t + 31, 24) + F(t - 1, 4)


def K(delta):
    """V3 sec.5's six rows re-run with |d_i| <= delta*t^2 and |s_i| <= t/2.

    row 1  d^2 x^4/2                 -> delta^2/2
    row 2  s^2 d x^4                 -> delta/4
    row 3  s d^2 x^5                 -> (delta^2/2)(tx) <= delta^2/4
    row 4  d^3 x^6/3                 -> (delta^3/3)(t^2x^2) <= delta^3/12
    row 5  sum_{m>=4} z^m/m          -> zc^4/(4(1-zc*u)) with |z| <= zc*u
    row 6  sum_{m>=2} r^m/m          -> 2/3  (depends on r only, unchanged)
    """
    zc = (U / 2 + delta * U * U) / U          # |z_i| <= s x + d x^2 <= zc*u
    row5 = zc ** 4 * F(1, 4) / (1 - zc * U)
    return (delta ** 2 / 2 + delta / 4 + delta ** 2 / 4 + delta ** 3 / 12
            + row5 + F(2, 3)), zc


def ts(cls, upto=4000):
    return [t for t in range(TMIN[cls], upto) if t % 6 in CLASSES[cls]]


def passes(cls, C, dbound, refine_all=True):
    """V3 sec.7's endpoint sign tests, normalized, with 24K in place of 72.

    refine_all=False reproduces PR #247's own choice: the refined K is used in
    the t = +-1 class only, and the other three classes keep the coarse 9/4.
    """
    L, R = BRACKET[cls]
    for t in ts(cls):
        if refine_all or cls == 1:
            k, _ = K(dbound(t) / (t * t))
        else:
            k = coarse_sum()
        if cls == 1:                                   # W = 0 endpoint exists
            if F(t * t - 1) - 24 * k * t * t / C <= 0:
                return False
        k24 = 24 * k
        if -F(L) + F(1, C) + k24 / (C * C) >= 0:       # W = -L must be negative
            return False
        if R >= 1 and F(R) - k24 / (C * C) <= 0:       # W = R must be positive
            return False
    return True


def minimal_C(cls, dbound, refine_all=True):
    return min(c for c in range(1, 400)
               if passes(cls, c, dbound, refine_all))


def main():
    bad = []
    s = coarse_sum()
    print(f"V3 sec.5 coefficient sum = {s}  (PR #247: 9/4)  "
          f"{'OK' if s == F(9, 4) else 'MISMATCH'}")
    if s != F(9, 4):
        bad.append("coefficient sum")
    print(f"24 * 9/4 = {24 * s}  (PR #247 normalized error 54)")

    print("\nARM 1 -- reproducing PR #247 from V3's text")
    q = 11 * 5 * 5 - 30 * 5 - 125
    print(f"  11t^2-30t-125 at t=5 = {q} (equality, so delta=11/20 needs t>=5): "
          f"{'OK' if q == 0 else 'MISMATCH'}")
    kh, zc = K(F(11, 20))
    print(f"  delta=11/20 -> |z|<={zc}u, K={kh} = {float(kh):.6f} < 6/5: "
          f"{kh < F(6, 5)}  (PR #247: 7477173/6272000)")
    if kh != F(7477173, 6272000):
        bad.append("K")
    got = {c: minimal_C(c, d_horus, refine_all=False) for c in (0, 1, 2, 3)}
    for c in (0, 1, 2, 3):
        mark = "OK" if got[c] == PUBLISHED[c] else "MISMATCH"
        print(f"  t%6={c if c != 1 else '+-1':>3}  C={got[c]:3d}  "
              f"published {PUBLISHED[c]:3d}  {mark}")
        if got[c] != PUBLISHED[c]:
            bad.append(f"class {c}")

    print("\nARM 2 -- the same refinement carried into the other three rows")
    mid = {c: minimal_C(c, d_horus) for c in (0, 1, 2, 3)}
    for c in (0, 1, 2, 3):
        k, _ = K(d_horus(TMIN[c]) / (TMIN[c] ** 2))
        print(f"  t%6={(c if c != 1 else '+-1'):>3}  delta at t={TMIN[c]} = "
              f"{float(d_horus(TMIN[c]) / TMIN[c] ** 2):.4f}  "
              f"K={float(k):.4f} (vs 9/4)  C {PUBLISHED[c]} -> {mid[c]}")
    print(f"  uniform consequence: n < {2 * max(PUBLISHED.values())}t^2  ->  "
          f"n < {2 * max(mid.values())}t^2")

    print("\nARM 3 -- V3's exact d_i bound in place of the rounded one")
    for t in (2, 3, 5, 6, 7, 13):
        print(f"  t={t:2d}  exact {str(d_exact(t)):>12s}   "
              f"PR #247 {str(d_horus(t)):>12s}   "
              f"exact/t^2 = {float(d_exact(t)) / t / t:.5f}")
    sup = max(d_exact(t) / (t * t) for t in range(2, 4000))
    print(f"  sup over t>=2 of |d_i|/t^2 = {float(sup):.5f} "
          f"(at t=2; -> 11/24 from below for large t)")
    new = {c: minimal_C(c, d_exact) for c in (0, 1, 2, 3)}
    print(f"\n  {'t%6':>5} {'(L,R)':>8} {'#247':>5} {'arm2':>5} {'arm3':>5}"
          f"  {'n, #247':>9} {'n, arm3':>9}")
    for c in (0, 1, 2, 3):
        L, R = BRACKET[c]
        print(f"  {(c if c != 1 else '+-1'):>5} {str((L, R)):>8} "
              f"{PUBLISHED[c]:>5d} {mid[c]:>5d} {new[c]:>5d}"
              f"  {str(2 * PUBLISHED[c]) + 't^2':>9} "
              f"{str(2 * new[c]) + 't^2':>9}")
    unow, unew = 2 * max(PUBLISHED.values()), 2 * max(new.values())
    print(f"  uniform consequence: n < {unow}t^2  ->  n < {unew}t^2")
    if not any(new[c] < mid[c] for c in (0, 1, 2, 3)):
        bad.append("arm 3 did not improve on arm 2")

    if bad:
        print("\nFALSIFIED:", ", ".join(bad))
        return 1
    print("\nRESULT=PASS (arm 1 reproduces PR #247; arms 2 and 3 tighten it)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
