#!/usr/bin/env python3
"""Exact Q(sqrt(3)) covariance and embedding determinant for R16."""
from fractions import Fraction
import sys

# Pair (p,q) represents p + q*sqrt(3), with p,q rational.
Z=(Fraction(0),Fraction(0))
ONE=(Fraction(1),Fraction(0))
def add(x,y): return (x[0]+y[0],x[1]+y[1])
def neg(x): return (-x[0],-x[1])
def sub(x,y): return add(x,neg(y))
def mul(x,y): return (x[0]*y[0]+3*x[1]*y[1],x[0]*y[1]+x[1]*y[0])
def div(x,y):
    den=y[0]*y[0]-3*y[1]*y[1]
    assert den
    return ((x[0]*y[0]-3*x[1]*y[1])/den,(x[1]*y[0]-x[0]*y[1])/den)
def scale(x,n): return (x[0]/n,x[1]/n)
def fmt(x):
    return f"({x[0]} + {x[1]}*sqrt3)"

B=[
 [(Fraction(1),Fraction(0)),(Fraction(0),Fraction(1,2)),(Fraction(1,2),Fraction(0)),Z],
 [Z,(Fraction(1,2),Fraction(0)),(Fraction(0),Fraction(1,2)),ONE],
 [ONE,(Fraction(0),Fraction(-1,2)),(Fraction(1,2),Fraction(0)),Z],
 [Z,(Fraction(1,2),Fraction(0)),(Fraction(0),Fraction(-1,2)),ONE],
]
if "--mutate-embedding" in sys.argv:
    B[0][0]=(Fraction(2),Fraction(0))

def zeta_step(v):
    a,b,c,d=v
    return (-d,a,b+d,c)
directions=[(1,0,0,0)]
for _ in range(11):
    directions.append(zeta_step(directions[-1]))
assert len(set(directions))==12
assert all(tuple(-v for v in x) in directions for x in directions)
# Exact temporal-aperiodicity witnesses: a 2-step antipodal return and
# the triangle zeta^0+zeta^4+zeta^8=0 give gcd(2,3)=1.
assert all(directions[0][i]+directions[6][i]==0 for i in range(4)), "missing 2-step return"
triangle=[directions[0],directions[4],directions[8]]
if "--mutate-break-three-step" in sys.argv:
    triangle[2]=directions[9]
three_step=tuple(sum(v[i] for v in triangle) for i in range(4))
assert three_step==(0,0,0,0), f"missing exact 3-step return: {three_step}"

steps=[]
for v in directions:
    steps.append([sum_q for sum_q in [
        __import__("functools").reduce(add,(scale_q for scale_q in [tuple(B[row][col][k]*v[col] for k in (0,1)) for col in range(4)]),Z)
        for row in range(4)]])
# Exact covariance in Q(sqrt(3)).
C=[[scale(__import__("functools").reduce(add,(mul(x[i],x[j]) for x in steps),Z),12) for j in range(4)] for i in range(4)]
half=(Fraction(1,2),Fraction(0))
for i in range(4):
    for j in range(4):
        target=half if i==j else Z
        assert C[i][j]==target, f"covariance[{i},{j}]={fmt(C[i][j])}, expected {fmt(target)}"

def det(M):
    A=[[x for x in row] for row in M]
    out=ONE
    for k in range(4):
        pivot=next((i for i in range(k,4) if A[i][k]!=Z),None)
        assert pivot is not None, "singular embedding matrix"
        if pivot!=k:
            A[k],A[pivot]=A[pivot],A[k]
            out=neg(out)
        p=A[k][k]
        out=mul(out,p)
        for i in range(k+1,4):
            q=div(A[i][k],p)
            for j in range(k+1,4):
                A[i][j]=sub(A[i][j],mul(q,A[k][j]))
            A[i][k]=Z
    return out

d=det(B)
assert d[1]==0 and abs(d[0])==3, f"determinant={fmt(d)}, expected ±3"
print("directions=12; antipodal=PASS")
print("covariance=exact diag(1/2,1/2,1/2,1/2), off-diagonal=0 in Q(sqrt(3))")
print("return_cycles=2,3; time_period_gcd=1; aperiodic=PASS")
print(f"embedding_determinant={fmt(d)}")
print("EXACT_Q_SQRT3_ASSERTIONS_PASS")
