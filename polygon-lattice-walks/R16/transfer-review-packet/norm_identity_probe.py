#!/usr/bin/env python3
"""R12's norm identity does not hold for the Z[zeta_12] walk.

R12 justifies the final step of its dominated-convergence argument with a named
identity, cited twice:

    "The identity |z(k)|^2+|z'(k)|^2 = 2||k||_2^2 follows by expanding the two
     quadratic forms."
    "The map w -> (z(w),z'(w)) is an invertible real-linear image of the
     integer lattice into R^4, by the norm identity."

R16 inherits that argument by reference for a different walk. This probe settles
whether the identity holds on Z[zeta_12].

ARM 1 (EXACT, integer arithmetic only, no floating point anywhere) is the proof.
Complex conjugation is an automorphism of K = Q(zeta_12), so for x in K

    Tr_{K/Q}(x * conj(x)) = 2 (|z|^2 + |z'|^2),

whence Q(k) = |z|^2+|z'|^2 = (1/2) sum_{i,j} k_i k_j Tr(zeta^{i-j}). Each trace
is computed by reducing zeta^m in the basis 1,z,z^2,z^3 modulo z^4 = z^2 - 1 and
summing over the Galois group {1,5,7,11}, entirely in integers.

ARM 2 is a bounded floating-point cross-check against the embeddings. It is a
numerical agreement test, not evidence of the identity's failure; arm 1 is.
Reported separately so the two are not confused.

Falsifier, declared before running: if arm 1 returns 2*I the identity holds here
and this probe exits 1 having found nothing.
"""
import itertools, math, sys
from fractions import Fraction

GALOIS = (1, 5, 7, 11)

def zeta_pow(m):
    """zeta^m in the basis 1,z,z^2,z^3, reduced by z^4 = z^2 - 1. Integers only."""
    v = [1, 0, 0, 0]
    for _ in range(m % 12):
        a, b, c, d = v
        v = [-d, a, b + d, c]
    return v

def trace(m):
    """Tr_{K/Q}(zeta^m), exactly. Rational, so only the constant coordinate survives."""
    tot = [0, 0, 0, 0]
    for t in GALOIS:
        v = zeta_pow(m * t)
        tot = [tot[i] + v[i] for i in range(4)]
    assert tot[1] == tot[2] == tot[3] == 0, f"Tr(zeta^{m}) is not rational: {tot}"
    return tot[0]

def exact_gram():
    return [[Fraction(trace(i - j), 2) for j in range(4)] for i in range(4)]

def embedded_sq(k):
    """|z(k)|^2 + |z'(k)|^2 by floating-point embedding. Cross-check only."""
    total = 0.0
    for p in (1, 5):
        re = sum(ki * math.cos(p * math.pi * j / 6) for j, ki in enumerate(k))
        im = sum(ki * math.sin(p * math.pi * j / 6) for j, ki in enumerate(k))
        total += re * re + im * im
    return total

def main():
    G = exact_gram()
    print("ARM 1 -- EXACT, integer arithmetic, no floating point")
    print("  traces: " + ", ".join(f"Tr(z^{m})={trace(m)}" for m in range(4)))
    for row in G:
        print("   ", [str(x) for x in row])

    if all(G[i][j] == (2 if i == j else 0) for i in range(4) for j in range(4)):
        print("RESULT=FAIL (Gram matrix is 2*I; the identity holds and this probe found nothing)")
        return 1
    expected = all(G[i][j] == (2 if i == j else (1 if abs(i - j) == 2 else 0))
                   for i in range(4) for j in range(4))
    print(f"  == 2*I, which R12's identity requires?  False")
    print(f"  == 2I + 2P, P pairing i with i+2?        {expected}")
    if not expected:
        print("RESULT=FAIL (unexpected exact form)")
        return 1
    print("  the form splits into two copies of [[2,1],[1,2]]; exact eigenvalues 3 and 1,")
    print("  so the spectrum is {3,3,1,1}, not the {2,2,2,2} the identity requires.")
    print("  positive definite, so exactly:  ||k||^2 <= |z|^2+|z'|^2 <= 3||k||^2")

    print("\nARM 2 -- bounded floating-point cross-check against the embeddings")
    box = list(itertools.product(range(-3, 4), repeat=4))
    form = lambda k: sum(G[i][j] * k[i] * k[j] for i in range(4) for j in range(4))
    off = max(abs(embedded_sq(k) - float(form(k))) for k in box)
    print(f"  {len(box)} lattice points, max |error| = {off:.3e}")
    print("  (agreement only; the exact claim is arm 1)")
    if off > 1e-9:
        print("RESULT=FAIL (cross-check disagrees with the exact form)")
        return 1

    nz = [k for k in box if any(k)]
    lo = min(Fraction(form(k), sum(x * x for x in nz[0]) if False else sum(x * x for x in k)) for k in nz)
    hi = max(Fraction(form(k), sum(x * x for x in k)) for k in nz)
    print(f"  ratio (|z|^2+|z'|^2)/||k||^2 over the box: [{lo}, {hi}]  (exact rationals)")
    if not (lo == 1 and hi == 3):
        print("RESULT=FAIL (eigenvalue bounds not attained)")
        return 1

    print("\nR12's identity is FALSE for this walk, exactly. The form is still positive")
    print("definite, so the domination survives with the Gaussian constant divided by 3 --")
    print("but via positive-definiteness, not via the identity R12 names.")
    print("RESULT=PASS (identity refuted exactly; repair bound established)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
