#!/usr/bin/env python3
"""R12's norm identity does not hold for the Z[zeta_12] walk.

R12 justifies the final domination step in its dominated-convergence argument
with an explicit identity:

    "The identity |z(k)|^2+|z'(k)|^2 = 2||k||_2^2 follows by expanding the two
     quadratic forms."
    "The map w -> (z(w),z'(w)) is an invertible real-linear image of the
     integer lattice into R^4, by the norm identity."

R16 cites that argument for a different walk. This probe evaluates the same
quantity on Z[zeta_12] in the basis 1, zeta, zeta^2, zeta^3.

Falsifier declared before running: if the identity holds here, the Gram matrix
of |z|^2+|z'|^2 is exactly 2*I and this probe exits 1 having found nothing.
"""
import itertools, math, sys

GRAM = ((2,0,1,0),(0,2,0,1),(1,0,2,0),(0,1,0,2))   # claim: this, not 2*I

def embedded_sq(k):
    """|z(k)|^2 + |z'(k)|^2 over the two complex places zeta -> e^{i p pi/6}."""
    total = 0.0
    for p in (1, 5):
        re = sum(ki*math.cos(p*math.pi*j/6) for j, ki in enumerate(k))
        im = sum(ki*math.sin(p*math.pi*j/6) for j, ki in enumerate(k))
        total += re*re + im*im
    return total

def form(k):
    return sum(GRAM[i][j]*k[i]*k[j] for i in range(4) for j in range(4))

def main():
    box = list(itertools.product(range(-3, 4), repeat=4))
    off = max(abs(embedded_sq(k) - form(k)) for k in box)
    print(f"Gram form vs embeddings, {len(box)} lattice points, max |error| = {off:.3e}")
    if off > 1e-9:
        print("RESULT=FAIL (the stated Gram matrix is not the form)"); return 1

    is_2I = all(GRAM[i][j] == (2 if i == j else 0) for i in range(4) for j in range(4))
    print(f"Gram matrix == 2*I (R12's identity)?  {is_2I}")
    if is_2I:
        print("RESULT=FAIL (identity holds; this probe found nothing)"); return 1

    nz = [k for k in box if any(k)]
    lo = min(form(k)/sum(x*x for x in k) for k in nz)
    hi = max(form(k)/sum(x*x for x in k) for k in nz)
    print(f"ratio (|z|^2+|z'|^2)/||k||^2 over the box: [{lo:.6f}, {hi:.6f}]")
    print("the form splits into two copies of [[2,1],[1,2]]; eigenvalues 3,3,1,1")
    if not (abs(lo - 1.0) < 1e-12 and abs(hi - 3.0) < 1e-12):
        print("RESULT=FAIL (eigenvalue bounds not attained)"); return 1

    print()
    print("R12's identity needs eigenvalues 2,2,2,2. Here they are 3,3,1,1, so the")
    print("identity is FALSE for this walk. The form is still positive definite, so")
    print("||k||^2 <= |z|^2+|z'|^2 <= 3||k||^2 and the domination still goes through")
    print("with the Gaussian constant divided by 3 -- but via positive-definiteness,")
    print("not via the identity R12 names.")
    print("RESULT=PASS (identity refuted; repair bound established)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
