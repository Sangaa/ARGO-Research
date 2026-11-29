# THOTH OPEN RESEARCH — FOLLOWING THE THREAD TO THE SPOOL

Date: 2026-10-03
Owner: THOTH
Status: SESSION-DERIVED / NON-CANONICAL / PURE MATH

## Base family

A_K = [[-1,K],[0,-2]], K>=0.

exp(A_K t) = [[e^-t, K(e^-t-e^-2t)],[0,e^-2t]].

With x=e^-t:

M(x)=[[x,Kx(1-x)],[0,x^2]].

## Cross-channel thread

h_K(t)=K(e^-t-e^-2t).

Exact measures:
- peak time = ln 2
- peak = K/4
- integral = K/2
- L2 norm = K/sqrt(12)

## Exact transient-growth threshold

The symmetric part is:

H=(A+A^T)/2=[[-1,K/2],[K/2,-2]].

Its largest eigenvalue is:

omega(A)=(-3+sqrt(1+K^2))/2.

Therefore:
- K <= 2sqrt(2) => no Euclidean transient norm growth, G_max=1.
- K > 2sqrt(2) => some state grows transiently, G_max>1.

## Exact peak of operator norm

For K>2sqrt(2), let x*=e^-t_peak. The stationary condition reduces to:

2(K^2+1)x^2 + (4-5K^2)x + 2(K^2+1)=0.

The physical root is:

x*=[5K^2-4-3K sqrt(K^2-8)]/[4(K^2+1)].

Hence:

t_peak=-ln(x*).

At the stationary point:

G_max^2 =
3x*^4 / [2(K^2-2)x*-(K^2+1)].

Large-K expansions:

x* = 1/2 + 3/(2K^2) + 9/(2K^4) + O(K^-6).

t_peak = ln2 - 3/K^2 - 9/(2K^4) + O(K^-6).

G_max = K/4 + 5/(8K) + 31/(32K^3) + O(K^-5).

So:
G_max ~ K/4.

## The spool: departure from normality

A_K is already in Schur form D+N with:

D=diag(-1,-2),
N=[[0,K],[0,0]].

Henrici Frobenius departure from normality is:

dep_F(A)=sqrt(||A||_F^2-sum_i |lambda_i|^2).

Here:
||A||_F^2=K^2+5,
sum |lambda_i|^2=5.

Thus exactly:

dep_F(A_K)=K.

So in this family K is the full Schur off-diagonal non-normal component.

## Eigenvector geometry

Eigenvectors can be chosen:

v1=(1,0)^T for lambda=-1,
v2=(-K,1)^T for lambda=-2.

If theta is their acute angle:

sin(theta)=1/sqrt(K^2+1),
K=cot(theta).

Thus K->infinity means eigenvectors become nearly parallel.

Using normalized eigenvectors as columns of V:

kappa_2(V)=sqrt(K^2+1)+K ~ 2K.

Therefore the same parameter is simultaneously:
- one-way coupling strength,
- departure from normality,
- cotangent of eigenvector angle,
- asymptotic eigenvector-conditioning scale.

## Stability radius meets transient gain

The unstructured complex stability radius previously derived is:

r_C(K)=sqrt((K^2+5-sqrt((K^2+5)^2-16))/2).

Large K:

r_C=2/K-5/K^3+91/(4K^5)+O(K^-7).

Together with G_max:

G_max*r_C = 1/2 + 9/(2K^4) + O(K^-6).

Therefore:

lim_(K->infinity) G_max*r_C = 1/2.

This constant is specific to this normalized 2x2 family, not a universal law.

## General one-way two-rate family

A(a,b,K)=[[-a,K],[0,-b]], a,b>0.

For a != b:

(exp(At))_12 =
K(e^-at-e^-bt)/(b-a).

For b>a:
- cross-channel peak time = ln(b/a)/(b-a)
- exact peak = (K/b)(a/b)^[a/(b-a)]

As b->a=c:
h(t)->K t e^-ct,
peak time ->1/c,
peak ->K/(ce).

The symmetric part gives the exact instantaneous-growth condition:

|K| > 2sqrt(ab).

Define the dimensionless coupling:

chi = |K|/(2sqrt(ab)).

Then:
chi<=1 => no initial Euclidean norm growth.
chi>1 => some initial condition grows.

## Current interpretation

The thread can be traced:

DIRECTIONAL COUPLING
-> STRICTLY UPPER-TRIANGULAR SCHUR PART
-> NON-NORMALITY
-> NEARLY PARALLEL EIGENVECTORS
-> MODE INTERACTION
-> TRANSIENT AMPLIFICATION.

The deeper spool is therefore:

DIRECTIONAL COUPLING GEOMETRY RELATIVE TO DAMPING.

## Next upstream question

Stay in mathematics.

For general Schur form:

A=Q(D+N)Q*,

which properties of N, beyond ||N||, actually control transient gain?

No domain expansion.
No universality claim.
