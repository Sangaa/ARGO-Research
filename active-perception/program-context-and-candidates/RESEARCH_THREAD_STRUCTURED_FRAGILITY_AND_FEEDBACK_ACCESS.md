# THOTH OPEN RESEARCH — STRUCTURED FRAGILITY / FEEDBACK ACCESS

Date: 2026-10-03
Owner: THOTH
Human collaborator: Human Authority
Status: SESSION-DERIVED / NON-CANONICAL / OPEN RESEARCH CANDIDATE
Mode: FOCUSED MATHEMATICAL STUDY
Product activation: NONE
Experiment activation: NONE

## FOCUSED QUESTION

How much of the dramatic fragility of the non-normal toy family survives when perturbations are restricted to selected matrix entries?

Base family:

A_K =
[ -1   K
   0  -2 ]

with K > 0.

Nominal eigenvalues:
{-1,-2}

for every K.

The unstructured complex stability radius is approximately 2/K for large K.

Now restrict the perturbation structure.

---

## CASE S1 — ONLY A11 MAY CHANGE

Perturb:

E =
[ delta  0
  0      0 ].

Then:

A_K + E =
[ -1+delta   K
   0        -2 ].

Eigenvalues:
{-1+delta,-2}.

The first instability occurs at:

delta = 1.

Therefore:

r_(11) = 1.

This is independent of K.

Large transient non-normality does NOT reduce this structured stability radius.

---

## CASE S2 — ONLY A22 MAY CHANGE

Perturb:

E =
[ 0  0
  0  delta ].

Eigenvalues:
{-1,-2+delta}.

First instability:

delta = 2.

Therefore:

r_(22) = 2.

Again independent of K.

---

## CASE S3 — ONLY THE EXISTING FEEDFORWARD COUPLING A12 MAY CHANGE

Perturb:

E =
[ 0  delta
  0   0 ].

Then the matrix remains upper triangular:

[ -1   K+delta
   0    -2 ].

The eigenvalues remain exactly:

{-1,-2}

for every finite delta.

Therefore, for this one-entry perturbation class:

STRUCTURED SPECTRAL STABILITY RADIUS = INFINITY.

This is extremely important.

Changing the feedforward gain can make transient amplification arbitrarily large,
yet it cannot destabilize the eigenvalues at all while the triangular topology is preserved.

Thus:

TRANSIENT FRAGILITY
and
SPECTRAL FRAGILITY

can be controlled by different parameters.

---

## CASE S4 — ONLY THE MISSING REVERSE COUPLING A21 MAY APPEAR

Perturb:

E =
[ 0  0
  delta  0 ].

Then:

A_K + E =
[ -1   K
  delta -2 ].

Characteristic equation:

lambda^2 + 3 lambda + 2 - K delta = 0.

For real delta, Hurwitz stability requires:

2 - K delta > 0.

Boundary:

K delta = 2.

Therefore:

r_(21) = 2/K.

This is exact.

For complex delta, placing lambda = i omega on the stability boundary gives:

delta(omega)
=
((1+i omega)(2+i omega))/K.

Its magnitude squared is:

|delta(omega)|^2
=
(omega^4 + 5 omega^2 + 4)/K^2.

This is minimized at omega = 0.

Therefore the complex one-entry stability radius is also exactly:

r_(21) = 2/K.

---

## FIRST MAJOR RESULT

For the SAME matrix A_K:

Allowed perturbation         Stability radius
------------------------------------------------
A11 only                     1
A22 only                     2
A12 only                     infinity
A21 only                     2/K
Unstructured                 ~ 2/K for large K

So "how fragile is the system?" has no unique answer.

The answer changes by orders of magnitude depending on:

WHAT IS ALLOWED TO CHANGE.

---

## H109 — THE HIDDEN DANGER IS FEEDBACK CLOSURE

The base system is feedforward:

x2 -> x1 through gain K.

No path returns from x1 to x2.

Adding a tiny reverse link delta closes a feedback loop.

Loop product:

K delta.

Instability occurs when:

K delta = 2.

Thus a large feedforward gain K creates a vulnerability:

only a reverse coupling of size 2/K is needed to destabilize the system.

This explains why the dangerous A21 perturbation becomes tiny as K grows.

The fragility is therefore not mysterious.

It is TOPOLOGICAL + GAIN-BASED:

LARGE ONE-WAY GAIN
+
SMALL RETURN PATH
->
CLOSED LOOP
->
POTENTIAL INSTABILITY.

---

## H110 — TOPOLOGY CHANGE CAN MATTER MORE THAN PARAMETER CHANGE

Changing A12 by any amount preserves triangular topology and does not move the eigenvalues.

Changing A21 from exactly zero to a small positive value changes the graph:

FROM:
one-way coupling

TO:
two-way feedback loop.

Therefore:

A SMALL NUMERICAL CHANGE
CAN BE
A LARGE STRUCTURAL CHANGE.

This is a key refinement of perturbation analysis.

---

## H111 — ZERO ENTRIES MAY BE HIGH-LEVERAGE STRUCTURAL GATES

A zero matrix entry may look "inactive."

But if activating it closes a strong loop,
that zero can be one of the most consequential locations in the system.

Thus:

ZERO VALUE
!=
ZERO IMPORTANCE.

This suggests a general structural question:

Which absent edges would create the strongest new cycles if activated?

That is more informative than ranking only existing edge magnitudes.

---

## CONNECTION TO THE PREVIOUS UNSTRUCTURED OPTIMUM

For K=20, the prior unstructured optimal perturbation had approximately:

E =
[ 0.009853   0.000488
  0.098770   0.004890 ].

The dominant entry is E21 ~= 0.09877.

The exact A21-only destabilizing perturbation is:

2/K = 0.1.

So the unstructured optimizer was already pointing almost entirely at the reverse-coupling direction.

This is a strong consistency check:

the pseudospectral calculation discovered the same structural vulnerability
that the exact one-entry analysis now explains.

---

## H112 — PSEUDOSPECTRAL GEOMETRY CAN REVEAL A STRUCTURAL GATE

The previous unstructured pseudospectrum said:

"There exists a tiny destabilizing perturbation."

The structured analysis says:

"It is almost entirely the missing return edge."

This is a major explanatory gain.

The progression is:

SPECTRUM
-> tells long-term nominal stability.

PSEUDOSPECTRUM
-> detects hidden sensitivity.

SINGULAR VECTORS
-> indicate the dangerous perturbation direction.

STRUCTURED ANALYSIS
-> tells whether that direction is actually allowed.

GRAPH / LOOP INTERPRETATION
-> explains WHY that direction is dangerous.

This is the cleanest full chain obtained so far.

---

## H113 — ACCESSIBLE FRAGILITY CAN BE MUCH SMALLER OR MUCH LARGER THAN UNSTRUCTURED FRAGILITY

If the environment can modify A21:
accessible radius ~= 2/K,
close to the unstructured worst case.

If the environment can modify only A12:
spectral destabilization is impossible through that channel.

Thus:

UNSTRUCTURED WORST CASE

can be either:
- physically accessible;
- partially accessible;
- completely inaccessible.

There is no reason to assume which one without the perturbation structure.

---

## H114 — TRANSIENT GAIN AND INSTABILITY MAY LIVE IN DIFFERENT CHANNELS

A12 controls much of the non-normal transient amplification.

A21 controls the easiest route to spectral instability.

Therefore a system can possess separate:

AMPLIFICATION CHANNEL

and

DESTABILIZATION CHANNEL.

This is an important refinement.

It suggests a response signature should track not only "gain" but:

WHICH parameter / direction controls each type of fragility.

---

## H115 — SMALL FEEDBACK INTO A LARGE FEEDFORWARD PATH IS A GENERAL MOTIF CANDIDATE

The toy model exhibits:

large forward gain K
+
small reverse gain delta
=
loop gain K delta.

This motif appears naturally in control theory, networks, and feedback systems.

But no cross-domain universality claim is made here.

The mathematical motif is real.

Whether it is explanatory in another domain must be tested separately.

---

## STRUCTURED FRAGILITY MAP

For this toy family:

### Existing diagonal decay channels
A11, A22:
require order-1 changes to destabilize.

### Existing forward coupling
A12:
changes transients but not eigenvalues.

### Absent reverse coupling
A21:
requires only order-1/K activation to destabilize.

Therefore the MOST DANGEROUS STRUCTURAL LOCATION is not the largest entry.

It is the absent edge that closes the strongest loop.

---

## NEW RESEARCH PRINCIPLE

DO NOT ASK ONLY:

"Which parameter is largest?"

ASK:

"Which allowed change creates or strengthens a feedback cycle?"

This may be a much better structural fragility heuristic.

---

## NEXT FOCUSED QUESTION

Stay with the same 2x2 family.

Do not expand domains yet.

Investigate:

TRANSIENT FRAGILITY UNDER STRUCTURED PERTURBATIONS.

Specifically:

If only A12 can change,
spectral stability is guaranteed,
but transient gain can grow arbitrarily.

Can we derive a clean exact or asymptotic relation between:

K
and
G_max(K)

for this family?

That would separate:

"never becomes spectrally unstable"

from

"becomes practically dangerous due to transient amplification."

## STOP CONDITION

Structured spectral fragility layer complete.

No domain expansion.
No universality claim.
No application activation.
