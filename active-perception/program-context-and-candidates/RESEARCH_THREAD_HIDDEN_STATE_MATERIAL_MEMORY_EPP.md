# THOTH OPEN RESEARCH — HIDDEN-STATE MATERIAL MEMORY IN ONE ELASTIC-PLASTIC ELEMENT

Date: 2026-10-04
Owner: THOTH
Status: NON-CANONICAL / PURE MATHEMATICAL-PHYSICAL RESEARCH

## Current knot

Previous result:

SAME RELATION
+
SAME GEOMETRY
+
DIFFERENT CONSTITUTIVE LAW
->
DIFFERENT DYNAMICS.

Now hold even more fixed.

Use ONE constitutive law only:

ELASTIC-PERFECTLY-PLASTIC.

Question:

Can two different histories lead to:
- the same currently visible geometry;
- different hidden internal state;
- different future response to the same next probe?

Answer:

YES.

---

# 1. Minimal model

Let:

q = visible displacement
p = hidden plastic offset
K = elastic stiffness
F_y = yield force.

Force law:

F = K(q-p)

with yield constraint:

|F| <= F_y.

Define yield displacement:

q_y = F_y/K.

Plastic evolution occurs only when loading would otherwise push:

|F| > F_y.

During plastic flow,
p changes so that:

|F| = F_y.

Thus:

VISIBLE STATE:
q

FULL MATERIAL STATE:
(q,p).

The hidden variable p stores loading history.

---

# 2. Choose normalized parameters

Take:

K = 1
F_y = 1

so:

q_y = 1.

We compare two histories that end at the SAME visible displacement:

q = 0.

---

# 3. HISTORY A — VIRGIN STATE

Start:

q=0
p=0
F=0.

Do nothing.

Final state:

A:
q_A = 0
p_A = 0
F_A = 0.

Visible geometry:

q_A = 0.

---

# 4. HISTORY B — LOAD, YIELD, RETURN

Start from the same virgin state.

Step 1:
load from q=0 to q=2.

For:

0 <= q <= 1,

response is elastic:

p=0
F=q.

At q=1:

F=1=F_y.

For:

1 < q <= 2,

plastic flow occurs.

Force remains:

F=1,

while:

p = q-1.

At q=2:

p=1
F=1.

Step 2:
unload elastically from q=2 back to q=0.

During unloading,
p remains fixed at:

p=1.

So:

F=q-1.

At q=0:

F=-1.

Final state:

B:
q_B = 0
p_B = 1
F_B = -1.

Visible geometry:

q_B = 0.

Therefore:

q_A = q_B

but:

p_A != p_B.

The system has the SAME visible configuration
but a DIFFERENT physical state.

---

# 5. SAME NEXT PROBE, DIFFERENT FUTURE

Apply the SAME small positive displacement probe:

q: 0 -> epsilon

with:

0 < epsilon << 1.

## From History A

p=0 remains fixed.

Thus:

F_A(epsilon)=epsilon.

## From History B

p=1 remains fixed during initial unloading/reloading.

Thus:

F_B(epsilon)=epsilon-1.

Therefore:

F_A(epsilon) != F_B(epsilon).

For example at:

epsilon=0.1:

F_A=+0.1

while:

F_B=-0.9.

Same current visible geometry.
Same next input.
Different response.

Hence:

SAME PRESENT OBSERVABLE
!=
SAME PHYSICAL STATE
!=
SAME FUTURE.

---

# 6. THREE HIDDEN STATES AT THE SAME VISIBLE q

We can also create a third history:

load to q=-2,
then return to q=0.

This gives:

p=-1

and therefore at q=0:

F=+1.

So at the same visible geometry:

q=0

we can have at least three physically distinct states:

p=-1
p=0
p=+1.

Their future force responses differ.

Thus the visible coordinate q is many-to-one with respect to full material state.

---

# H176 — HISTORY CAN BE STORED IN A HIDDEN INTERNAL VARIABLE

The present geometry does not uniquely encode the present physical state.

Material memory can live in:

p,

even when q is identical.

This is a minimal explicit example of:

MORPHOLOGICAL / MATERIAL MEMORY.

---

# 7. Observation-map interpretation

Define full state:

x=(q,p).

Suppose the observer measures only geometry:

y=O(x)=q.

Then:

O(0,0)=O(0,1)=0.

So the two physical states are observationally equivalent under the passive observation map O.

However,
apply a probe and observe force.

Then the states separate.

Thus:

PASSIVE OBSERVATION:
cannot distinguish.

ACTIVE PROBE:
can distinguish.

This reproduces the same logic found earlier in active perception and Blackwell-style distinguishability.

---

# H177 — MEMORY MAY BE INVISIBLE UNTIL PERTURBED

A hidden state need not announce itself in the current snapshot.

It may become visible only through:

RESPONSE TO A CONTROLLED PERTURBATION.

Therefore:

MEMORY
can be encoded as
A DIFFERENCE IN RESPONSE FUNCTION,
not as a visible pattern.

---

# 8. State vs appearance

This example forces a useful distinction:

APPEARANCE:
q.

PHYSICAL STATE:
(q,p).

BEHAVIORAL STATE:
whatever information is required to predict future response under the allowed probes.

For this model,
q alone is not behaviorally sufficient.

(q,p) is sufficient.

Thus a candidate definition emerges:

A STATE DESCRIPTION IS BEHAVIORALLY SUFFICIENT
IF IT MAKES FUTURE RESPONSE CONDITIONALLY INDEPENDENT OF EARLIER HISTORY.

In this model:

history -> p

and once p is known,
older loading history is no longer needed to predict the future.

So p is a compressed memory variable.

---

# H178 — INTERNAL STATE IS COMPRESSED HISTORY

The hidden variable p does not store the entire trajectory.

It stores exactly the part of the past that remains relevant to future response.

Therefore a powerful general candidate is:

INTERNAL STATE
=
MINIMAL PREDICTIVELY RELEVANT SUMMARY OF HISTORY.

This links:
- constitutive modeling;
- dynamical systems;
- memory;
- sufficient statistics;
- predictive state representations.

Do not overgeneralize yet.

---

# 9. Distinguishability depends on probe direction

At q=0, state B is already at:

F=-F_y.

If the next probe pushes further negative,
plastic flow starts immediately and:

F remains approximately -F_y.

From virgin state A,
the same small negative probe gives:

F≈-epsilon.

Thus the most discriminating probe may depend on hidden-state location.

This reintroduces active experimental design:

choose the perturbation that maximally separates candidate hidden states.

---

# H179 — MEMORY IDENTIFICATION IS AN ACTIVE INFERENCE PROBLEM

Given only present geometry,
hidden history may be non-identifiable.

But controlled probes can reveal:
- residual stress;
- plastic offset;
- hysteretic branch;
- latent damage;
- viscoelastic state.

Thus:

HIDDEN MEMORY
+
ACTIVE PROBE
->
STATE IDENTIFICATION.

---

# 10. What this does NOT prove

This one-element model does NOT establish:
- how biological morphology stores memory;
- how spider webs store history;
- how neural memory works;
- how much information arbitrary materials can store;
- that all hysteresis is useful memory.

It proves only:

A physically simple system can contain predictive memory
that is invisible in its current geometry.

---

# 11. Connection to earlier spool

Earlier:

MODEL FAMILY
+
ALLOWED PROBES
+
OBSERVABLES
->
EXPERIMENTAL EQUIVALENCE CLASSES.

Now:

HISTORY
->
HIDDEN INTERNAL STATE
->
FUTURE RESPONSE.

Passive snapshot can quotient multiple states together.

A probe refines the quotient.

So the common pattern becomes:

HISTORY SPACE
->
STATE COMPRESSION
->
OBSERVATION QUOTIENT
->
ACTIVE PROBE
->
REFINEMENT.

This is a direct bridge between:
- material memory;
- active perception;
- quotient/refinement;
- experimental distinguishability.

---

# CURRENT RESULT

The target statement is proven by explicit construction:

SAME PRESENT OBSERVABLE
!=
SAME PHYSICAL STATE
!=
SAME FUTURE.

---

# NEXT EXACT KNOT

Do NOT broaden domains.

Stay on this same model.

Question:

WHAT IS THE CHEAPEST / SMALLEST PROBE THAT DISTINGUISHES THE HIDDEN STATES?

Formally:

Given candidate hidden states:
p in {-1,0,+1}

at the same q=0,

choose a bounded displacement probe u
that maximizes separation of the resulting force observations.

This will convert material memory into an
ACTIVE EXPERIMENTAL DESIGN problem.

No spider biology.
No Rodin coil.
No Vortex numbers.
No quartz.
No Rahhal.

ONE KNOT ONLY.

---

# STOP CONDITION

Morphological/material-memory existence:
CLOSED.

Next:
MINIMAL PROBE FOR HIDDEN-STATE IDENTIFICATION.
