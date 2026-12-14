#!/usr/bin/env python3
"""Bounded exact-support and numerical embedding check for R16 local-limit transfer.

This does not reproduce the entire local CLT theorem. It checks the stated
12th-root support, an aperiodicity witness, embedding covariance, and
covolume normalization used by the standard full-rank lattice LLT.
"""
import math
import sys

def zeta_step(v):
    # Multiply a+b*z+c*z^2+d*z^3 by z, using z^4=z^2-1.
    a,b,c,d=v
    return (-d, a, b+d, c)

directions=[(1,0,0,0)]
for _ in range(11):
    directions.append(zeta_step(directions[-1]))
if "--mutate-drop-one" in sys.argv:
    directions.pop(5)

assert len(set(directions)) == 12, "direction set must contain all 12 roots"
assert all(tuple(-x for x in v) in directions for v in directions), "step law is not antipodal"
basis=[]
for j in range(4):
    delta=tuple(directions[j+2][i]-directions[j+4][i] for i in range(4))
    expected=tuple(1 if i==j else 0 for i in range(4))
    assert delta==expected, f"support differences failed to generate basis e{j}: {delta}"
    basis.append(delta)

# Real embedding matrix: columns are images of 1,z,z^2,z^3 under z and z^5.
B=[
 [1.0, math.sqrt(3)/2, 0.5, 0.0],
 [0.0, 0.5, math.sqrt(3)/2, 1.0],
 [1.0,-math.sqrt(3)/2, 0.5, 0.0],
 [0.0, 0.5,-math.sqrt(3)/2, 1.0],
]
def det4(M):
    A=[row[:] for row in M]
    d=1.0
    for k in range(4):
        pivot=max(range(k,4),key=lambda i:abs(A[i][k]))
        if abs(A[pivot][k])<1e-15:return 0.0
        if pivot!=k:
            A[k],A[pivot]=A[pivot],A[k]
            d=-d
        p=A[k][k];d*=p
        for i in range(k+1,4):
            q=A[i][k]/p
            for j in range(k+1,4):A[i][j]-=q*A[k][j]
    return d
covolume=abs(det4(B))

def embed(v):
    return tuple(sum(B[row][col]*v[col] for col in range(4)) for row in range(4))
steps=[embed(v) for v in directions]
C=[[sum(x[i]*x[j] for x in steps)/12 for j in range(4)] for i in range(4)]
cov_error=max(abs(C[i][j]-(0.5 if i==j else 0.0)) for i in range(4) for j in range(4))
assert cov_error<2e-15, f"embedding covariance differs from I/2: max error {cov_error}"
assert abs(covolume-3.0)<2e-15, f"embedding lattice covolume is not 3: {covolume}"

# X-Y for two independent n-step walks has the same law as 2n iid steps:
# -U is in the same 12-root support, and the variables remain independent.
# Each step covariance is I/2, so the 2n-step covariance is n I_4.
# LLT density at the origin times lattice covolume:
# 3 / ((2*pi)^2 * sqrt(det(n I_4))) = 3/(4*pi^2*n^2).
constant=3/(4*math.pi*math.pi)
print("directions:",len(directions))
print("antipodes: PASS")
print("support-difference basis vectors:",basis)
print("max covariance error from I/2:",format(cov_error,".17g"))
print("embedding covolume:",format(covolume,".17g"))
print("LLT return prefactor:",format(constant,".17g"))
print("LLT form: P(X-Y=0) ~ 3/(4*pi^2*n^2)")
print("APERIODICITY / COVARIANCE / COVOLUME ASSERTIONS PASS")
