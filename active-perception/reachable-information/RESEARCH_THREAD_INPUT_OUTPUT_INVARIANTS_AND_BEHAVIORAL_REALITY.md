# THOTH OPEN RESEARCH — INPUT/OUTPUT INVARIANTS AND BEHAVIORAL REALITY

Date: 2026-10-03
Owner: THOTH
Status: SESSION-DERIVED / NON-CANONICAL / PURE MATHEMATICAL RESEARCH

## Human anti-confusion rule

"النحلة أطول ولا النعامة أسرع؟"

Translation into research discipline:

Do not compare quantities until:
- the measured property is the same;
- the metric is specified;
- the transformation class is specified;
- the physical interface is specified.

## Focused question

If two internal state-space descriptions are different,
but every physically admissible input produces exactly the same output,
what should be considered "the same system"?

Start with:

xdot = A x + B u
y    = C x + D u.

The transfer function is:

G(s)=C(sI-A)^(-1)B + D.

Under an invertible state transformation:

x = S z,

the realization becomes:

A' = S^-1 A S
B' = S^-1 B
C' = C S
D' = D.

Then:

G'(s)=C'(sI-A')^-1B' + D = G(s).

So the internal realization can change dramatically while the complete input-output behavior remains identical.

---

## Exact example using the running 2x2 family

Take:

A =
[ -1  K
   0 -2 ],

B =
[ 0
  1 ],

C = [1 0],

D=0.

Then:

G(s)=K/[(s+1)(s+2)].

The impulse response is:

h(t)=K(e^-t-e^-2t).

This is exactly the cross-channel function studied earlier.

Now rescale the first state coordinate using:

S =
[ rho 0
  0   1 ],

rho>0.

Then:

A' =
[ -1  K/rho
   0   -2 ],

B' =
[ 0
  1 ],

C' =
[ rho  0 ].

So the internal off-diagonal coupling has changed from:

K

to:

K/rho.

By choosing rho large or small,
we can make the apparent non-normal off-diagonal term arbitrarily small or large.

Yet:

G'(s)
=
rho * (K/rho) / [(s+1)(s+2)]
=
K/[(s+1)(s+2)]
=
G(s).

Therefore:

THE INTERNAL COUPLING VALUE K/rho IS REPRESENTATION-DEPENDENT,

while:

THE PHYSICAL INPUT-OUTPUT GAIN K IS INVARIANT FOR THIS INTERFACE.

This is a direct self-correction to any earlier interpretation that treated the bare A-entry K as automatically physical.

---

## Consequence for transient state amplification

Euclidean state amplification of z under A' depends on K/rho.

Therefore by coordinate scaling we can alter:
- Euclidean non-normality;
- Euclidean transient state growth;
- pseudospectral geometry in the chosen coordinate norm.

But the measured physical output y under the consistently transformed C' remains unchanged for every input.

Thus:

INTERNAL STATE-NORM TRANSIENT
can be partly coordinate artifact,

while:

INPUT-OUTPUT TRANSIENT
can remain physically invariant.

---

## The physical cross-channel peak survives

For the chosen physical input/output interface:

h(t)=C e^(At) B.

Under state similarity:

h'(t)
=
C' e^(A't) B'
=
C e^(At) B
=
h(t).

Therefore:
- peak time ln 2;
- peak amplitude K/4;
- integrated response K/2;
- L2 impulse-response energy;

are invariant under internal coordinate reparameterization,
provided the physical input/output maps are transformed consistently.

This gives a cleaner interpretation of the earlier "thread length":

THE PHYSICAL THREAD WAS NEVER THE BARE MATRIX ENTRY K.

IT WAS THE COMPLETE INPUT-TO-OUTPUT PATH.

---

## Markov parameters

For a continuous-time LTI system, the local impulse-response expansion depends on:

C B,
C A B,
C A^2 B,
C A^3 B,
...

Under similarity:

C' (A')^m B'
=
C S (S^-1 A S)^m S^-1 B
=
C A^m B.

Therefore every Markov parameter is similarity invariant.

For the running example:

CB = 0

CAB = K

CA^2B = -3K

CA^3B = 7K

and so on.

These are not properties of A alone.

They are properties of the relational chain:

INPUT ACCESS
-> INTERNAL DYNAMICS
-> OUTPUT ACCESS.

---

## H116 — THE PHYSICAL SYSTEM MAY BE AN EQUIVALENCE CLASS OF REALIZATIONS

A realization:

(A,B,C,D)

is not unique.

All minimal realizations of the same transfer behavior are related by similarity transformations.

Therefore the physically meaningful linear system is better represented by:

[(A,B,C,D)]

under state-coordinate similarity,

or directly by its input-output behavior:

G(s).

This shifts the candidate "real object" from:
INTERNAL STATE DESCRIPTION

to:
BEHAVIORAL EQUIVALENCE CLASS.

---

## H117 — INTERNAL STATE IS MODEL-DEPENDENT; EXTERNAL BEHAVIOR CAN BE INTERFACE-INVARIANT

This does not mean internal states are unreal.

It means their numerical coordinates are not unique.

What can become experimentally privileged are:
- sensor outputs;
- actuator inputs;
- physically calibrated energies;
- conserved quantities;
- directly measured fields.

Thus:

STATE REPRESENTATION
is model-dependent.

PHYSICAL INTERFACE
can anchor objectivity.

---

## ZEROS AND POLES

Poles of a minimal transfer function correspond to internal dynamical modes that are both controllable and observable.

Transfer-function zeros encode cancellations / blocked transmission through the input-output geometry.

Therefore:
the input-output object contains not only asymptotic time constants,
but also information about how internal pathways become visible or invisible through the interface.

This suggests:

WHAT EXISTS INTERNALLY
and
WHAT CAN BE EXCITED/OBSERVED

are distinct questions.

---

## H118 — CONTROLLABILITY AND OBSERVABILITY DEFINE RELEVANCE OF INTERNAL MODES

A mode may exist mathematically in A but:
- be unreachable from the available input B;
- be invisible to the output C;
- or both.

Such a mode does not contribute to the measured transfer behavior.

Therefore a physical experiment does not reveal all internal dynamics equally.

The interface selects relevance.

This adds a new filter:

DYNAMICS
+
INPUT ACCESS
+
OUTPUT ACCESS
=
EXPERIMENTALLY RELEVANT DYNAMICS.

---

## Hankel viewpoint

The impulse response defines a Hankel operator mapping past inputs to future outputs.

Its nonzero singular values, the Hankel singular values, are invariant under internal state similarity.

They quantify states/modes that are simultaneously:
- easy to excite;
- easy to observe.

This is a stronger input-output notion of internal importance than:
- raw state magnitude;
- raw matrix-entry magnitude;
- eigenvector angle in arbitrary coordinates.

Thus a new candidate invariant ranking is:

importance ~ controllability x observability.

Not literally scalar multiplication in general,
but conceptually both are required.

---

## H119 — "THE SAME SYSTEM" DEPENDS ON THE QUESTION

If the question is:
"same internal realization?"
then similarity-transformed models differ numerically.

If the question is:
"same physical input-output behavior?"
then they are equivalent.

If the question is:
"same energy behavior?"
then the physical metric must also be fixed.

If the question is:
"same accessible behavior under restricted actuators/sensors?"
then B and C are essential.

Thus there is no context-free identity statement.

Identity is always relative to:
- allowed transformations;
- physical interface;
- measured quantities.

---

## Mother-spool update

Previous candidate:

DYNAMICS + GEOMETRY + INTERFACE + TRANSFORMATION RULES.

This thread strengthens INTERFACE.

The physically anchored object is now better written as:

BEHAVIOR
=
INPUT
-> DYNAMICS
-> OUTPUT.

Internal coordinate descriptions are gauge-like redundancies of representation.

Do not overextend the word "gauge" into physics without care;
the analogy is only that multiple internal descriptions can encode the same observable behavior.

---

## Strongest result

The exact same physical transfer function:

G(s)=K/[(s+1)(s+2)]

can be represented with internal off-diagonal coupling:

K/rho

for ANY rho>0.

Thus bare internal coupling magnitude is not objective.

But the full impulse response:

h(t)=K(e^-t-e^-2t)

is unchanged.

Therefore:

WHAT IS PHYSICALLY REAL IS NOT NECESSARILY WHAT LOOKS LARGE INSIDE THE MODEL.

---

## Next focused question

Do not expand domains yet.

Ask:

Can two systems have the same poles and zeros,
yet differ in a physically important way because of input/output scaling, delays, or non-minimal hidden dynamics?

This tests whether the transfer function itself is the final spool,
or only another equivalence layer.

## Stop condition

Input-output invariance layer complete.

No new physical theory claim.
No domain expansion.
