# THOTH OPEN RESEARCH — OBSERVER-CLASS GEOMETRY AND INFORMATION ORDER

Date: 2026-10-03
Status: NON-CANONICAL / PURE MATHEMATICAL-SYSTEMS RESEARCH

## Previous question

Is there one privileged "mother geometry" of distinguishability,
or only a family of task-indexed geometries?

## Key move

Instead of choosing a distance first,
choose a class F of admissible test functions / observers.

Define:

d_F(P,Q)
=
sup_(f in F)
| E_P[f] - E_Q[f] |.

This is an Integral Probability Metric (IPM).

Different choices of F produce different operational geometries.

---

## Example 1 — Total variation as an observer class

If F contains all bounded measurable functions with |f|<=1
(up to conventional scaling),
then d_F is total variation distance.

Interpretation:

the observer is allowed to use arbitrarily sharp bounded tests.

For:

P=delta_0
Q=delta_epsilon

with epsilon>0,

TV(P,Q)=1.

A perfectly sharp observer can separate the two point masses exactly.

---

## Example 2 — Wasserstein-1 as a smoother observer class

If F is the class of 1-Lipschitz functions,
then by Kantorovich-Rubinstein duality:

d_F(P,Q)=W_1(P,Q).

For:

P=delta_0
Q=delta_epsilon

we get:

W_1(P,Q)=epsilon.

Thus the same pair is:
- maximally separated for arbitrary sharp bounded tests;
- only epsilon apart for observers whose response cannot change faster than one unit per unit distance.

Therefore:

THE GEOMETRY IS INDUCED BY THE OBSERVER CLASS.

---

## H143 — DISTANCE IS DUAL TO OBSERVER EXPRESSIVITY

A metric between distributions is not only a property of the distributions.

It also encodes:
WHAT KIND OF TEST FUNCTIONS ARE ALLOWED TO NOTICE DIFFERENCES.

This refines the previous statement:

"there is no metric-free distinguishability"

into:

DISTINGUISHABILITY GEOMETRY
=
MODEL DIFFERENCE
AS SEEN THROUGH
AN OBSERVER / TEST CLASS.

---

## Observer-class inclusion gives an exact order

If:

F1 subset F2,

then:

d_F1(P,Q) <= d_F2(P,Q)

for every P,Q.

Meaning:

a more expressive observer class can never distinguish less.

This creates a partial order of geometries induced by observer power.

The geometry family is therefore not arbitrary.
It has structure.

---

## Measurement channels as observer restriction

Let K be a stochastic observation channel.

Raw latent distribution P becomes KP.

Any test function f on the observed output corresponds to the pulled-back function:

(Kf)(x)
=
E[f(Y) | X=x].

Therefore observing through K restricts the effective tests available on the latent state.

This gives another view of data processing:

measurement loss
=
observer-class contraction.

A noisy/coarse sensor does not merely "add error."
It reduces the effective family of distinctions that can be expressed.

---

## H144 — SENSOR RESOLUTION CAN BE UNDERSTOOD AS FUNCTION-CLASS BANDWIDTH

A finite-resolution sensor cannot implement arbitrarily sharp distinctions.

Its effective observer class is smoother/coarser.

Thus:
- perfect labels permit discontinuous tests;
- finite spatial resolution favors smoother tests;
- band-limited instruments favor band-limited response classes;
- finite time favors temporally restricted tests.

This connects physical instrumentation directly to induced geometry.

---

## Task-indexed geometries

A task specifies which functions of the observation matter.

For one task, only a small F_task may matter.

For another, a larger/different F_task matters.

Therefore two models can be:
- effectively identical under F_A;
- clearly separated under F_B.

No contradiction exists.

The task changed the observer class.

---

## Constructive toy example

Let outcomes be points in R^2.

P = delta_(0,0)
Q = delta_(1,0).

Task A only reads the second coordinate:
F_A={ f(x,y)=g(y) }.

Then:

d_FA(P,Q)=0.

Task B reads the first coordinate with 1-Lipschitz tests:
F_B={ f(x,y)=g(x), Lip(g)<=1 }.

Then:

d_FB(P,Q)=1.

The models are identical for Task A
and maximally separated at unit scale for Task B.

Thus:
SAME PAIR
+
DIFFERENT OBSERVER CLASS
->
DIFFERENT GEOMETRY.

---

## Deeper move: compare experiments instead of models

Suppose experiment E1 produces observation Y1
and experiment E2 produces Y2.

A classical information order is the Blackwell order.

E1 is at least as informative as E2 if E2 can be simulated by garbling E1:

theta -> Y1 -> Y2.

Equivalently (under the standard finite statistical-decision setting):
E1 performs at least as well as E2 for every decision problem.

This is stronger than choosing one task-specific metric.

It says:
one experiment contains all decision-relevant information of another.

---

## H145 — THE DEEPER OBJECT MAY BE AN INFORMATION ORDER, NOT A METRIC

A single scalar distance asks:
"how far apart?"

The Blackwell order asks:
"does one experiment dominate another for all decisions?"

This is a partial order, not generally a total order.

Two experiments may be incomparable:
- E1 better for one distinction;
- E2 better for another.

Therefore the search for ONE mother metric may be misguided.

The deeper structure can be a NETWORK / PARTIAL ORDER
of information channels.

---

## Approximate comparison

Exact Blackwell dominance requires exact garbling.

Le Cam deficiency provides an approximate comparison between statistical experiments.

Conceptually:

How closely can one experiment simulate the decision-relevant information of another?

This supplies a quantitative relaxation of the exact information order.

Thus the hierarchy becomes:

EXACT DOMINANCE:
Blackwell order

APPROXIMATE DOMINANCE:
Le Cam-type deficiency/distance

TASK-SPECIFIC GEOMETRY:
IPM / loss-induced pseudometric

---

## H146 — THE FAMILY OF GEOMETRIES MAY BE ORGANIZED BY MORPHISMS

Instead of searching for one privileged metric,
study:
- channels;
- garblings;
- refinements;
- embeddings;
- task restrictions.

These transformations relate one information geometry to another.

So the candidate "mother spool" shifts from:

A SINGLE GEOMETRY

to:

THE RELATIONAL STRUCTURE BETWEEN INFORMATION GEOMETRIES.

---

## Connection to the entire session

Earlier:
state-space coordinates changed while physics did not.

Then:
metrics changed what counted as state amplification.

Then:
interfaces changed what internal modes were visible.

Then:
experiments changed what models were distinguishable.

Now:
observer classes change the geometry itself.

At each layer:

OBJECT
+
ALLOWED TRANSFORMATIONS / OBSERVERS
->
WHAT COUNTS AS SAME OR DIFFERENT.

This is the strongest recurrent structure so far.

---

## H147 — SAME/DIFFERENT IS NEVER BARE

A scientifically meaningful equivalence statement requires:

1. object class;
2. observer/test class;
3. intervention class;
4. transformation class;
5. resource/precision constraints.

Only then can:
SAME
or
DIFFERENT
be defined operationally.

This is a formal extension of the session's anti-confusion joke:
"النحلة أطول ولا النعامة أسرع؟"

---

## Current mother-spool candidate

Not:

ONE NUMBER.

Not:

ONE METRIC.

Not even:

ONE GEOMETRY.

Current candidate:

A PARTIALLY ORDERED FAMILY OF
OBSERVERS / EXPERIMENTS / GEOMETRIES
CONNECTED BY INFORMATION-PRESERVING OR INFORMATION-LOSING MAPS.

Compactly:

INFORMATION RELATIONS UNDER TRANSFORMATIONS.

This is classical mathematical territory,
not a claimed new theory.

---

## Next focused falsification

Do not expand domains.

Ask whether the Blackwell order itself is sufficient.

Construct experiments that are Blackwell-incomparable.

Then study:
- what information each preserves;
- whether a lattice/join/meet structure exists;
- whether combining experiments creates a least common refinement;
- whether resource cost breaks simple ordering.

If incomparability is generic,
then the deepest object may be:
a CATEGORY / NETWORK OF INFORMATION TRANSFORMATIONS,
not a chain.

No claim yet.
