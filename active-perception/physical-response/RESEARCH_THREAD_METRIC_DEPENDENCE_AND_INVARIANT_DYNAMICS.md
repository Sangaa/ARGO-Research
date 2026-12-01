# THOTH OPEN RESEARCH — WHAT IS IN THE SYSTEM VS WHAT IS IN THE MEASUREMENT?

Date: 2026-10-03
Owner: THOTH
Status: SESSION-DERIVED / NON-CANONICAL / PURE MATHEMATICAL RESEARCH

## Central question

What is "real" in a dynamical system, and what only appears because of how we measure or represent it?

The answer requires separating:

1. coordinate-dependent description;
2. metric-dependent magnitude;
3. input/output behavior tied to a physical interface;
4. invariant dynamical structure.

---

## 1. Coordinate changes do not necessarily change the system

Start with:

xdot = A x + B u
y    = C x + D u.

Choose a new state coordinate:

x = S z,

with invertible S.

Then:

zdot = S^-1 A S z + S^-1 B u

and:

y = C S z + D u.

So:

A' = S^-1 A S
B' = S^-1 B
C' = C S.

The raw entries of A change.

But the input-output transfer function remains:

G(s)=C(sI-A)^-1 B + D

and:

G'(s)=C'(sI-A')^-1 B' + D = G(s).

Thus two very different-looking state matrices can represent the SAME physical input-output system.

This immediately tells us:

MATRIX ENTRIES ARE NOT INTRINSIC OBSERVABLES.

---

## 2. Similarity invariants

Under a similarity transformation A' = S^-1 A S, several features remain invariant:

- eigenvalues / characteristic polynomial;
- determinant and trace;
- algebraic and geometric multiplicities;
- Jordan structure in exact mathematics;
- Hurwitz stability;
- minimal-polynomial structure.

These are properties of the linear operator up to choice of coordinates.

But even these are not automatically the whole physically relevant story:
input/output access also depends on B and C.

---

## 3. Euclidean transient amplification is NOT similarity invariant

We previously studied:

G_2(t)=||exp(At)||_2.

Under a general non-orthogonal state transform:

A' = S^-1 A S,

we get:

exp(A't)=S^-1 exp(At) S.

In general:

||S^-1 exp(At) S||_2
!=
||exp(At)||_2.

Therefore Euclidean transient amplification can change just by changing state coordinates.

It is invariant only under orthogonal/unitary coordinate changes in the same Euclidean metric.

This means:

EUCLIDEAN TRANSIENT GROWTH
is not an intrinsic property of A viewed without a metric.

---

## 4. A metric is part of the meaning of "large"

Let P>0 define a quadratic metric:

||x||_P^2 = x^T P x.

Under x=S z, preserving the same physical geometry requires:

P' = S^T P S.

Then:

||x||_P = ||z||_(P').

The induced transient gain:

G_P(t)
=
sup_(x!=0)
||exp(At)x||_P / ||x||_P

is invariant when A and P are transformed together:

A' = S^-1AS,
P' = S^T P S.

Thus the coordinate-free object is not:

A alone,

but rather:

(A, P)

up to simultaneous transformation.

---

## 5. Explicit proof using the running toy family

Take:

A_K =
[ -1  K
   0 -2 ].

For K>2sqrt(2),
the Euclidean norm can grow transiently.

Now solve the Lyapunov equation:

A_K^T P + P A_K = -I.

Let:

P =
[ p q
  q r ].

The exact solution is:

p = 1/2
q = K/6
r = 1/4 + K^2/12.

So:

P_K =
[ 1/2,              K/6
  K/6, 1/4 + K^2/12 ].

Its determinant is:

det(P_K)
=
1/8 + K^2/72
>0.

Therefore P_K is positive definite for every K.

Define:

V(x)=x^T P_K x.

Then:

dV/dt
=
x^T(A^T P + P A)x
=
- x^T x
<0

for every nonzero state.

So the EXACT SAME dynamical system can have:

EUCLIDEAN NORM:
temporary growth,

but

P_K-NORM:
strict monotonic decay.

No contradiction exists.

The two norms ask different magnitude questions.

---

## 6. This does NOT make transient growth "fake"

If Euclidean norm corresponds to the actual physically meaningful quantity,
then Euclidean transient growth is physically meaningful.

Examples of a privileged metric may include:

- actual energy;
- probability mass geometry;
- kinetic energy;
- voltage/current weighted energy;
- measured displacement;
- experimentally calibrated loss.

Changing to an arbitrary convenient metric does not make the physical excursion disappear.

Therefore:

METRIC-DEPENDENT
does NOT mean
UNREAL.

It means:

RELATIONAL TO A SPECIFIED NOTION OF MAGNITUDE.

---

## 7. Three buckets

### A — Representation artifacts

Properties that can change solely because coordinates were renamed/rescaled,
with no corresponding change in the physical experiment.

Examples:
- individual entries of A;
- angle between raw coordinate axes;
- Euclidean non-normality after arbitrary non-orthogonal rescaling;
- component magnitudes without unit normalization.

These should not be treated as intrinsic.

### B — Relational / measurement-defined properties

These depend on a specified geometry, sensor, actuator, norm, or timescale.

Examples:
- transient gain in a chosen energy norm;
- output amplitude y=Cx;
- forced-response gain under specified input norm;
- pseudospectrum in a specified norm;
- recovery measured through one sensor.

These are real for the defined experiment,
but not intrinsic to A alone.

### C — Coordinate-invariant structural properties

Examples:
- spectrum;
- asymptotic stability;
- transfer function when B,C transform consistently;
- controllability / observability as yes-no state-space properties;
- response of the same physical input-output experiment.

These survive mere change of state coordinates.

---

## 8. Measurement map creates another layer

Suppose:

y=Cx.

Two internal states can be very different while producing the same y.

Conversely, a mode can be large internally but almost invisible to C.

Therefore:

INTERNAL STATE DYNAMICS
and
OBSERVED OUTPUT DYNAMICS

are different objects.

This creates:

STATE REALITY
vs
SENSOR-ACCESSIBLE REALITY.

A sensor does not necessarily lie.

It only sees a projection.

---

## 9. Input access matters too

With:

xdot=Ax+Bu,

B determines which directions the environment can excite.

C determines which directions the observer can see.

So the physically relevant system is closer to:

(A,B,C,D)

than A alone.

Under similarity:

(A,B,C,D)
->
(S^-1AS, S^-1B, CS, D)

and the physical transfer function remains invariant.

Thus:

INPUT/OUTPUT RELATION
is often more physically objective
than a chosen internal realization.

---

## 10. Pseudospectrum needs the same caution

The standard 2-norm pseudospectrum depends on the norm.

Under unitary similarity it is unchanged.

Under arbitrary similarity, it can change.

Therefore an unqualified statement:

"the pseudospectrum is large"

is incomplete.

Need specify:

- which state norm;
- which perturbation norm;
- which physical coordinates / metric.

If the norm represents physical energy, then the result can be physically meaningful.

If the norm is only a coordinate convenience, interpretation must be cautious.

---

## 11. The deeper object is an equivalence class

A single matrix A is one representation.

The underlying linear dynamical operator is represented by the entire similarity class:

[A] =
{S^-1 A S : S invertible}.

If input/output structure matters, the physical realization class is:

[(A,B,C,D)]

under consistent state-coordinate transformations.

If magnitude/energy matters, include the metric:

[(A,B,C,D,P)].

This is a cleaner candidate for "the real system" than any one matrix representation.

---

## 12. A transformation test for objectivity

For any claimed property X:

### Step 1
Specify the transformations that are supposed to be "mere changes of description."

### Step 2
Transform the whole model consistently.

### Step 3
Ask whether X changes.

If X changes:
it is representation- or metric-dependent.

If X remains:
it is invariant under that transformation class.

This is the rigorous version of:

"What belongs to the system,
and what belongs to how we look at it?"

---

## 13. Important subtlety: invariance is always relative to a transformation class

There is no useful statement:

"X is invariant"

without saying:

"under which transformations?"

Examples:

Eigenvalues:
invariant under similarity.

Euclidean singular values:
invariant under orthogonal/unitary changes,
not arbitrary similarity.

Physical energy:
invariant only if its metric is transformed with coordinates.

Transfer function:
invariant under internal state-coordinate similarity.

Therefore:

INVARIANCE IS A RELATION BETWEEN
A PROPERTY
AND
A CLASS OF ALLOWED TRANSFORMATIONS.

---

## 14. Current mother-spool update

Previous candidate:

RELATIONAL COMPOSITION + COHERENCE.

Now a deeper qualifier appears:

RELATIONS ARE NOT ENOUGH WITHOUT A GEOMETRY OF MEASUREMENT.

The current candidate becomes:

DYNAMICS
+
GEOMETRY / METRIC
+
INTERFACE
+
TRANSFORMATION RULES.

Or more compactly:

STRUCTURE + RELATION + MEASUREMENT GEOMETRY.

This is not a new physical theory.
It is a classical systems/geometric principle emerging from the thread.

---

## 15. Strongest concrete result

For A_K:

same physical differential equation,
same eigenvalues,
same asymptotic stability,

yet:

Euclidean norm can grow,
while an exact Lyapunov P-norm decreases monotonically.

Therefore:

"THE STATE GREW"

is incomplete unless we say:

"Grew according to WHICH metric?"

But:

"THE SYSTEM IS HURWITZ STABLE"

does not depend on that choice.

This cleanly separates:

MEASUREMENT-RELATIVE MAGNITUDE

from

COORDINATE-INVARIANT ASYMPTOTIC STRUCTURE.

---

## Next focused question

Do not expand domains yet.

Ask:

What is the smallest set of quantities that survives a broad class of coordinate/metric changes AND still predicts physically measurable behavior?

Candidate direction:

INPUT-OUTPUT INVARIANTS.

That means studying:

G(s)=C(sI-A)^-1B+D

as the next object,
because it survives internal state reparameterization.

## Stop condition

Metric-dependence layer complete.

No relativity claim.
No new-theory claim.
No domain expansion.
