# THOTH OPEN RESEARCH — RELATIVE GEOMETRY ACROSS PATH ORDERS

Date: 2026-10-03
Owner: THOTH
Status: SESSION-DERIVED / NON-CANONICAL / PURE MATHEMATICAL RESEARCH

## Human instruction

Proceed slowly. Follow each spool only after trying to break the current one.

## Current candidate under test

Previous candidate:

WEIGHTED PATH COMPOSITION

because:

exp(Nt)=I+tN+t^2N^2/2!+...

Question:

Are the magnitudes / singular spectra of each path-order layer N^m enough to determine transient amplification?

Answer:

NO.

---

## Matched 4x4 counterexample

Define:

N_plus =
[ 0  1  1  1
  0  0  1  1
  0  0  0  1
  0  0  0  0 ]

and:

N_minus =
[ 0  1  1  1
  0  0 -1 -1
  0  0  0 -1
  0  0  0  0 ].

Let:

A_plus  = -I + N_plus
A_minus = -I + N_minus.

Both matrices have:

- identical spectrum: {-1,-1,-1,-1};
- identical graph topology;
- identical absolute edge weights;
- identical Frobenius norm of N;
- identical singular values of N;
- identical singular values of N^2;
- identical singular values of N^3.

Since both are 4x4 strictly upper triangular:

N^4=0.

Therefore all nonzero path-order layers have already been included.

---

## Exact singular-spectrum matching

For BOTH N_plus and N_minus:

Characteristic polynomial of N^T N:

lambda (lambda^3 - 6 lambda^2 + 5 lambda - 1).

For BOTH squared operators:

charpoly[(N^2)^T N^2]
=
lambda^2 (lambda^2 - 6 lambda + 1).

For BOTH cubed operators:

charpoly[(N^3)^T N^3]
=
lambda^3 (lambda - 1).

Thus every individual nonzero layer:

N,
N^2,
N^3

has the same singular-value multiset in the two systems.

So any summary that looks at each path length separately by singular magnitude cannot distinguish them.

---

## Yet the dynamics differ immediately

The symmetric part of A_plus is:

H_plus=(A_plus+A_plus^T)/2.

Its eigenvalues are exactly:

{1/2, -3/2, -3/2, -3/2}.

Therefore:

omega(A_plus)=1/2 > 0.

There exists an initial state whose Euclidean norm grows immediately.

Numerical maximization gives approximately:

Gmax(A_plus) ~= 1.455912
at
t ~= 1.343.

Now A_minus:

H_minus=(A_minus+A_minus^T)/2

has eigenvalues exactly:

{-1/2,-1/2,-1/2,-5/2}.

Therefore:

omega(A_minus)=-1/2 < 0.

For every nonzero state:

d/dt ||x||_2^2
=
2 x^T H_minus x
< 0.

So the Euclidean norm decreases monotonically.

Hence:

Gmax(A_minus)=1.

---

## Main result

We now have two systems with:

SAME spectrum,
SAME graph,
SAME absolute weights,
SAME singular spectrum of N,
SAME singular spectrum of N^2,
SAME singular spectrum of N^3,

but:

ONE AMPLIFIES,
ONE CONTRACTS MONOTONICALLY.

Therefore:

THE MAGNITUDE OF EVERY PATH-ORDER LAYER,
TAKEN SEPARATELY,
IS STILL NOT ENOUGH.

---

## What differs?

The terms in:

exp(Nt)
=
I
+
tN
+
t^2 N^2/2
+
t^3 N^3/6

are not observed separately.

They are ADDED before the norm is measured.

So what matters includes the relative orientation/sign/phase relationships between:

I,
N,
N^2,
N^3.

Each layer can have the same singular strengths,
yet their vector actions can align differently when superposed.

This is a cross-order coherence effect.

---

## Candidate spool update

Previous candidate:

WEIGHTED PATH MAGNITUDES.

Rejected as insufficient.

Stronger candidate:

RELATIVE GEOMETRY OF COMPOSED RELATIONS ACROSS ORDERS.

Operationally:

not only
HOW STRONG IS EACH PATH LENGTH?

but:

HOW DO THE ACTIONS OF DIFFERENT PATH LENGTHS ALIGN WHEN SUMMED IN TIME?

---

## A precise distinction

Layerwise information:

{ singular values of N^m } for each m.

Joint information:

the relative singular-vector / subspace geometry among
I, N, N^2, ...

The first is insufficient.

The second affects:

|| I+tN+t^2N^2/2+... ||.

Therefore the missing information lives in JOINT GEOMETRY,
not merely layer magnitudes.

---

## Why the earlier diamond example was only part of the story

The diamond example showed interference among paths of the SAME length.

This new pair goes deeper:

even after matching the singular magnitudes of EVERY path length,
the full time evolution differs.

So there are at least two coherence levels:

1. INTRA-ORDER COHERENCE:
   alternative paths inside one N^m add/cancel.

2. INTER-ORDER COHERENCE:
   N, N^2, N^3... align/cancel differently when the exponential combines them.

The second survives even after the first has been summarized by singular values.

---

## Current hierarchy

Transient response

<- time-weighted superposition of operator powers

<- relative geometry among operator powers

<- ordered composition of couplings

<- directional relational structure.

This suggests the "mother spool" candidate has moved from:

PATHS

to:

RELATIONAL COMPOSITION + COHERENCE.

But this remains only a candidate inside linear dynamics.

---

## Important next challenge

Before promoting this further, ask:

Is transient amplification a property of the generator A alone?

Not completely.

"Amplification" requires a norm / metric that defines what magnitude means.

For every Hurwitz-stable A, Lyapunov theory allows a positive-definite quadratic metric in which the same dynamics can be strictly contractive.

Therefore the next spool test is:

GENERATOR
vs
GENERATOR + METRIC.

Question:

Is the deeper object not A alone, but the relation between:

DYNAMICS
and
THE GEOMETRY USED TO MEASURE STATE?

Do not answer this yet without deriving it carefully.

## Stop condition

One falsification completed.

No domain expansion.
No universality claim.
Next step is metric dependence only.
