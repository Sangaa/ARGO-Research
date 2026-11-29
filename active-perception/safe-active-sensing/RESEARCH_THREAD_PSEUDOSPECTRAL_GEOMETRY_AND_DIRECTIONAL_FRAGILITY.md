# THOTH OPEN RESEARCH — PSEUDOSPECTRAL GEOMETRY / DIRECTIONAL FRAGILITY

Date: 2026-10-03
Owner: THOTH
Human collaborator: Human Authority
Status: SESSION-DERIVED / NON-CANONICAL / OPEN RESEARCH CANDIDATE
Mode: FOCUSED MATHEMATICAL STUDY
Product activation: NONE
Experiment activation: NONE

## FOCUSED QUESTION

Can pseudospectral geometry identify the dangerous perturbations of a stable non-normal system before testing every perturbation individually?

Answer:

PARTLY.

The pseudospectrum maps WHERE spectral sensitivity exists in the complex plane.

To know WHICH perturbation creates that sensitivity, singular-vector information must be attached.

To know WHICH initial state maximizes finite-time transient growth, the propagator exp(At) must generally be analyzed directly.

These are related but distinct directional questions.

## CORE DEFINITIONS

For matrix A and epsilon > 0, the 2-norm epsilon-pseudospectrum can be written equivalently as:

Lambda_epsilon(A)
=
{ z : ||(zI-A)^(-1)||_2 > 1/epsilon }

or

Lambda_epsilon(A)
=
{ z : sigma_min(zI-A) < epsilon }

or, up to boundary convention,

Lambda_epsilon(A)
=
union over ||E||_2 < epsilon of spectrum(A+E).

Thus pseudospectra connect three views:

1. resolvent amplification;
2. approximate eigenvectors;
3. eigenvalue sensitivity under perturbation.

## NORMAL VS NON-NORMAL GEOMETRY

For a normal matrix:

|| (zI-A)^(-1) ||_2
=
1 / distance(z, spectrum(A)).

Therefore its epsilon-pseudospectrum is essentially an epsilon-thickening of the spectrum.

For a non-normal matrix:

the contours can bulge, merge and extend far from the nominal eigenvalues.

The bulge is therefore geometric evidence that eigenvalues alone are omitting important sensitivity.

## H103 — PSEUDOSPECTRUM IS A FRAGILITY MAP, NOT A COMPLETE DIRECTION MAP

The contour tells:

HOW MUCH operator perturbation is needed to make some z behave as an eigenvalue.

It does not by itself retain:

WHICH matrix perturbation achieves it.

That directional information is stored in singular vectors.

## THE SINGULAR-VECTOR CONSTRUCTION

Suppose for some z:

(zI-A)v = epsilon u,

where:
||u|| = ||v|| = 1,
and epsilon = sigma_min(zI-A).

Define:

E = epsilon u v*.

Then:

E v = epsilon u,

so:

(A+E)v
=
A v + epsilon u
=
z v.

Therefore z is an exact eigenvalue of A+E, with:

||E||_2 = epsilon.

This is a constructive result:

THE SINGULAR VECTORS IDENTIFY A MINIMAL RANK-1 OPERATOR PERTURBATION DIRECTION.

So a contour point plus its smallest-singular-vector pair gives much more information than the contour alone.

## TWO DIFFERENT "DANGEROUS DIRECTIONS"

### A — OPERATOR PERTURBATION DIRECTION

Question:

What small change E to the dynamics matrix A can move an eigenvalue dangerously?

Answer source:

smallest singular vectors of zI-A.

### B — INITIAL-STATE PERTURBATION DIRECTION

Question:

What initial condition x(0) produces the largest state amplification at a chosen time t?

Answer source:

largest right singular vector of exp(At).

These are not generally the same object.

Therefore:

PSEUDOSPECTRAL SENSITIVITY
!=
OPTIMAL TRANSIENT INITIAL CONDITION.

They are mathematically connected, but should not be conflated.

## C — FORCED-RESPONSE DIRECTION

For persistent harmonic forcing at frequency omega:

R(i omega)
=
(i omega I-A)^(-1).

The leading right singular vector of R is the forcing direction producing maximum gain at that frequency.

The leading left singular vector is the corresponding response direction.

This produces a third distinct object:

OPERATOR STRUCTURE CHANGE
vs
ONE-SHOT INITIAL CONDITION
vs
ONGOING FORCING.

A valid fragility analysis must state which problem is being asked.

## TOY FAMILY REVISITED

Take:

A_K =
[ -1   K
   0  -2 ].

Its eigenvalues are always:

{-1,-2}.

Nominal spectral distance to the imaginary axis is therefore 1.

But its unstructured complex distance to instability is:

r_C(A_K)
=
min over omega in R sigma_min(i omega I-A_K).

For this family the minimum occurs at omega = 0.

At omega=0:

-A_K =
[ 1  -K
  0   2 ].

The squared singular values are the eigenvalues of:

(-A_K)^* (-A_K),

whose trace is:

T = K^2 + 5,

and determinant:

4.

Therefore:

r_C(A_K)
=
sqrt(
  (T - sqrt(T^2 - 16))/2
).

For large K:

r_C(A_K) ~ 2/K.

Thus:

NOMINAL EIGENVALUE MARGIN = 1

while

TRUE UNSTRUCTURED STABILITY RADIUS -> 0 as K -> infinity.

Concrete values:

K=10:
r_C ~= 0.195215

K=20:
r_C ~= 0.099382

K=50:
r_C ~= 0.039960

All three systems have exactly the same eigenvalues.

This is a direct quantitative measure of hidden fragility.

## CONSTRUCTIVE K=20 EXAMPLE

For K=20:

r_C ~= 0.099382.

The smallest-singular-vector construction at z=0 yields approximately:

u =
(-0.099260,
 -0.995061)

v =
(-0.998777,
 -0.049446).

The rank-1 perturbation:

E = r_C u v*

is approximately:

[ 0.009853   0.000488
  0.098770   0.004890 ].

Its 2-norm is:

||E||_2 ~= 0.099382.

And A_20 + E has an eigenvalue numerically at zero.

So:

A perturbation of about 0.0994
can remove stability,

even though the nominal eigenvalues were at:
-1 and -2.

This is not an analogy.
It is a direct matrix construction.

## H104 — "DISTANCE TO THE EIGENVALUES" AND "DISTANCE TO INSTABILITY" ARE DIFFERENT

For a normal stable matrix:
they are tightly aligned.

For a non-normal matrix:
they can differ dramatically.

Therefore:

SPECTRAL MARGIN
is not generally
ROBUST STABILITY MARGIN.

## THE SHAPE ITSELF CARRIES MORE THAN THE FIRST CROSSING

The stability radius asks only:

What is the smallest epsilon for which a contour reaches the imaginary axis?

This compresses the whole geometry to one scalar.

But the full contour can reveal:

- whether sensitivity is concentrated near one frequency;
- whether there are several fragile regions;
- how rapidly sensitivity grows with epsilon;
- whether contours merge;
- whether sensitivity is strongly anisotropic in the complex plane.

Thus:

STABILITY RADIUS
=
FIRST CONTACT.

PSEUDOSPECTRAL GEOMETRY
=
THE WHOLE FRAGILITY LANDSCAPE.

## PSEUDOSPECTRAL ABSCISSA

Define:

alpha_epsilon(A)
=
max { Re(z) : z in Lambda_epsilon(A) }.

If alpha_epsilon(A) > 0,
the epsilon-pseudospectrum reaches the unstable half-plane.

The ratio:

alpha_epsilon(A) / epsilon

is connected to lower bounds on transient amplification.

The continuous-time Kreiss constant can be expressed through the best such ratio over epsilon.

Thus a contour bulging rightward is not merely visual sensitivity:
it can certify potential finite-time growth.

But this is a LOWER-BOUND / POSSIBILITY statement,
not the exact transient trajectory.

## H105 — CONTOUR + SINGULAR-VECTOR FIELD IS A RICHER OBJECT

Candidate research representation:

At each relevant pseudospectral boundary point z, retain:

- z;
- epsilon;
- sigma_min;
- right singular vector v;
- left singular vector u.

Conceptually:

P(z)
=
(z, epsilon, u, v).

This creates a "direction-augmented pseudospectral map".

This phrase is descriptive, not proposed as a new formal mathematical object.

It separates:

WHERE the system is fragile

from

HOW to perturb it to expose the fragility.

## IMPORTANT LIMIT — WORST CASE MAY BE PHYSICALLY IMPOSSIBLE

The standard pseudospectrum allows arbitrary norm-bounded perturbations E.

Real systems often constrain perturbations by:

- sparsity;
- symmetry;
- sign;
- real-valued parameters;
- locality;
- fixed coupling pattern;
- conservation laws;
- physical parameterization.

Therefore an unstructured pseudospectrum may identify a mathematically valid perturbation that the real system cannot realize.

Recent work on structured pseudospectra and structured stability radii exists precisely to address this distinction.

Rule:

UNSTRUCTURED FRAGILITY
!=
PHYSICALLY ACCESSIBLE FRAGILITY.

## H106 — STRUCTURE IS PART OF THE QUESTION, NOT A DETAIL

Before computing a useful pseudospectrum ask:

"WHAT CHANGES ARE ALLOWED?"

If arbitrary E:
use unstructured pseudospectrum.

If only real perturbations:
use real pseudospectrum / real stability radius.

If only prescribed links/parameters can change:
use structured perturbation analysis.

Thus stability is relative to a perturbation class.

No perturbation class -> incomplete robustness claim.

## ANOTHER IMPORTANT LIMIT — WORST FORCING != TYPICAL FORCING

Resolvent SVD identifies the forcing direction with maximum possible gain.

But real forcing may not align with that direction or frequency.

Therefore:

MAXIMUM AMPLIFICATION
is a capacity of the system,

not necessarily a prediction of typical observed amplitude.

Statistical forcing structure matters.

## H107 — THREE LAYERS OF FRAGILITY

### LAYER 1 — CAPACITY

What is the worst response mathematically possible?

Tools:
G_max,
resolvent norm,
pseudospectrum,
Kreiss constant.

### LAYER 2 — ACCESSIBILITY

Can allowed/physical perturbations reach those dangerous directions?

Tools:
structured pseudospectrum,
parameterized perturbations,
controllability-like constraints.

### LAYER 3 — LIKELIHOOD

How often does the actual environment excite those directions?

Tools:
forcing statistics,
state distribution,
frequency distribution.

This is a critical separation.

A system can have:

HIGH CAPACITY FOR AMPLIFICATION

but

LOW ACCESSIBILITY / LOW LIKELIHOOD.

Or the reverse.

## H108 — FRAGILITY IS RELATIONAL

Earlier research found:

system response depends on perturbation direction.

This thread sharpens that:

FRAGILITY
is not solely a property of A.

Operational fragility depends on:

A
+
ALLOWED PERTURBATION CLASS
+
INPUT DISTRIBUTION
+
OBSERVATION NORM
+
TIME HORIZON.

This is not philosophical.

Each term changes the mathematical optimization problem.

## ANTI-MIRAGE RULE V2

Never write:

"This system is highly fragile"

without specifying:

1. fragile to WHAT perturbations?
2. measured in WHAT norm?
3. over WHAT time horizon?
4. fragile in operator spectrum, state trajectory, or forced response?
5. worst-case or typical-case?
6. structured or unstructured perturbations?

## CURRENT ANSWER TO THE FOCUSED QUESTION

Can pseudospectral geometry reveal dangerous perturbations without brute-force testing all of them?

YES, WITH QUALIFICATIONS.

It can:

- show regions of spectral sensitivity;
- quantify distance to instability;
- bound/certify transient-growth potential;
- with singular vectors, construct minimal operator perturbations;
- with resolvent SVD, identify worst harmonic forcing directions.

It cannot by itself:

- identify the exact worst initial state at every finite time;
- guarantee that worst-case perturbations are physically accessible;
- predict typical response without forcing statistics;
- replace nonlinear analysis when perturbations leave the local regime.

## STRONGEST RESULT OF THIS THREAD

For the toy family A_K:

THE EIGENVALUES DO NOT CHANGE AT ALL,

yet:

- transient amplification grows with K;
- distance to instability shrinks approximately as 2/K;
- pseudospectral contours increasingly expose rightward sensitivity;
- singular vectors explicitly construct the destabilizing perturbation.

Therefore the missing information is not in the eigenvalues.

It lives in:

GEOMETRY + COUPLING + DIRECTION.

## NEXT FOCUSED QUESTION

Do NOT expand domains yet.

Investigate:

STRUCTURED vs UNSTRUCTURED FRAGILITY.

Question:

How much of the dramatic pseudospectral sensitivity of A_K survives if perturbations are restricted to selected matrix entries?

This is the cleanest next test of whether the "dangerous direction" is physically/structurally accessible.

## STOP CONDITION

Pseudospectral-geometry layer complete.

No domain expansion.
No universality claim.
No application activation.
