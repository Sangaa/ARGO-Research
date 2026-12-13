# THOTH RESEARCH AUDIT — BLACKWELL ORDER OF YIELD-ONSET ACTIVE PROBES

Date: 2026-10-04
Owner: THOTH
Status: NON-CANONICAL / PURE MATHEMATICAL RESEARCH
Source audited:
"On the Blackwell Order of Yield-Onset Active Probes in Systems with Continuous Hidden Memory"

## Overall verdict

The central bridge is VALID:

A probing policy can be treated as a statistical experiment:

E_pi : p0 -> Y^pi

and Blackwell dominance can compare probes by whether one output channel is a garbling of another.

However, several stronger claims in the draft require correction.

---

# 1. FIXED MODEL

Normalized elastic-perfectly-plastic model:

K=1
F_y=1
p0 in [-1,1]
q0=0.

Positive yield boundary:

q_+(p0)=p0+1.

Negative yield boundary:

q_-(p0)=p0-1.

Positive sweep:
q:0 -> +Q.

Negative sweep:
q:0 -> -Q.

Assume first-yield-onset-only observation,
with exact threshold for the continuous idealization,
or a finite bin under step size Delta q.

---

# 2. SIGN CORRECTION

A positive sweep reaches yield when:

0 <= p0+1 <= Q

so:

-1 <= p0 <= Q-1.

Therefore the POSITIVE probe is informative on the LEFT portion:

p0 in [-1,Q-1].

A negative sweep reaches yield when:

-Q <= p0-1 <= 0

so:

1-Q <= p0 <= 1.

Therefore the NEGATIVE probe is informative on the RIGHT portion:

p0 in [1-Q,1].

The source draft reverses these intervals.

Correct geometry:

POSITIVE SWEEP
identifies sufficiently negative p0.

NEGATIVE SWEEP
identifies sufficiently positive p0.

---

# 3. EXACT DETERMINISTIC PARTITIONS

In the noiseless exact-threshold idealization:

Positive experiment E_+^Q induces the partition:

- every p in [-1,Q-1] is individually identified by q_+=p+1;
- all p in (Q-1,1] produce the same NO-YIELD outcome.

Negative experiment E_-^Q induces:

- all p in [-1,1-Q) produce the same NO-YIELD outcome;
- every p in [1-Q,1] is individually identified by q_-=p-1.

For deterministic experiments,
Blackwell dominance is equivalent to partition refinement.

---

# 4. DIRECTIONAL INCOMPARABILITY — CORRECT PROOF

Claim:

For every:

0 < Q < 2,

E_+^Q and E_-^Q are Blackwell-incomparable.

## E_+^Q does NOT dominate E_-^Q

E_+^Q lumps all states:

p in (Q-1,1]

into one NO-YIELD cell.

But E_-^Q distinguishes at least two states inside this cell.

Because for Q<2:
the interval (Q-1,1] is nonempty.

And any states in its overlap with [1-Q,1]
have distinct negative-yield thresholds.

Therefore E_-^Q is not a garbling of E_+^Q.

## E_-^Q does NOT dominate E_+^Q

Symmetrically,
E_-^Q lumps:

[-1,1-Q)

while E_+^Q distinguishes states in that region.

Therefore E_+^Q is not a garbling of E_-^Q.

Hence:

E_+^Q || E_-^Q

for 0<Q<2.

At Q=2:
both probes identify the full state exactly
(up to orientation),
so in the ideal exact-threshold model they are Blackwell-equivalent.

Thus the open interval (0,2) is the correct incomparability range.

---

# 5. SPAN DOMINANCE — VALID UNDER PREFIX CONDITIONS

Take two positive sweeps with:

0 < Q2 < Q1 <=2.

If:
- they use the same observation interface;
- the longer policy contains the shorter trajectory as an exact prefix;
- the observation record preserves the prefix or first-yield location;

then:

E_+^{Q1} >=_B E_+^{Q2}.

Garbling:
ignore all observations after q=Q2,
and map any yield beyond Q2 to NO-YIELD.

Thus longer same-direction span is Blackwell-more-informative.

But this is a statement about information only.

It does NOT say Q1 is preferable once damage, time or effort are included.

---

# 6. RESOLUTION DOMINANCE — CONDITIONAL, NOT AUTOMATIC

Suppose:

Delta_1 < Delta_2

and the coarse grid is nested in the fine grid.

If:
- the sensor reports first-yield bin;
- fine and coarse experiments share the same physical trajectory model;
- extra fine steps do not change the state before the coarse stopping point in a way that alters the coarse observation;
- sensor noise is compatible under coarsening;

then the fine result can be binned to reproduce the coarse result.

Therefore:

E_fine >=_B E_coarse.

However:
"smaller step size" alone does not prove Blackwell dominance.

If:
- sensor noise differs;
- actuation changes state differently;
- stopping rules differ;
- delays differ;

the channels must be compared explicitly.

---

# 7. IMPORTANT: INCOMPARABILITY DOES NOT IMPLY NO LUB

The source draft moves from:

E_+ || E_-

to:

"no least upper bound exists."

That implication is invalid in general.

Two elements in a partial order can be incomparable and still have:
- a unique least upper bound;
- multiple minimal upper bounds;
- or no upper bound at all.

Therefore:

DIRECTIONAL INCOMPARABILITY
!=
NON-LATTICE PROOF.

To prove no LUB for the probe family,
we must construct at least two incomparable MINIMAL common upper bounds
or otherwise prove no least common dominator exists.

That proof is currently OPEN.

---

# 8. A NATURAL COMMON UPPER BOUND EXISTS IF TWO-SIDED PROBING IS ALLOWED

Consider a two-sided experiment that performs enough positive and negative threshold localization to reproduce both directional outputs.

Its observation record can be garbled to either E_+^Q or E_-^Q.

Therefore it is a common upper bound.

Question:

Is there a LEAST such upper bound within the physically allowed probe family?

This depends on:
- policy class;
- whether the probe may adapt;
- damage constraints;
- whether probing changes p before the second direction;
- whether output includes full history or only final summary.

Thus the LUB question becomes a genuine physical-policy-space theorem,
not an automatic transfer from the earlier finite Blackwell example.

---

# 9. PARETO FRONTIER IS NOT THE SET OF BLACKWELL-INCOMPARABLE PROBES

This is a major correction.

Blackwell order compares information channels ONLY.

Pareto order here compares at least:

information / posterior uncertainty,
damage,
possibly travel/time/energy.

They are different partial orders.

## Counterexample A

Two probes can be Blackwell-incomparable
but one can be strictly worse in BOTH:
- expected uncertainty;
- expected damage.

Then the worse probe is not Pareto optimal.

So:

Blackwell-incomparable
does NOT imply
Pareto-frontier point.

## Counterexample B

Two probes can be Blackwell-comparable:

E1 >=_B E2

but E1 may require much greater damage.

Then in the objective plane:

E1:
more information + more damage.

E2:
less information + less damage.

Neither Pareto-dominates the other.

Thus both can lie on the Pareto frontier
despite being Blackwell-comparable.

Therefore:

PARETO FRONTIER
!=
BLACKWELL ANTICHAIN

in general.

The correct relationship is:

Blackwell order constrains the information axis.
Pareto order combines information with physical cost.

---

# H188 — INFORMATION ORDER AND COST ORDER MUST REMAIN SEPARATE

Blackwell dominance says:
one experiment is at least as useful for every decision problem
when cost is ignored or held fixed externally.

A safe-probe design problem asks:
what information is worth obtaining at what physical cost?

These are different comparisons.

The combined design object is naturally:

(E_pi, C_pi)

where:
E_pi is an information channel,
C_pi is a cost/damage vector.

---

# 10. ACTIVE INFERENCE SELECTION — VALID BUT NOT "RESOLUTION OF BLACKWELL"

Active Inference can assign a scalar policy score using:
- epistemic value;
- prior preferences / pragmatic risk;
- ambiguity/model terms.

This can select one policy from a set of:
- Blackwell-incomparable channels;
- Pareto-incomparable cost-information options.

But that selection does not alter the Blackwell order.

It adds an objective.

Thus:

ACTIVE INFERENCE
DOES NOT TURN THE PARTIAL ORDER INTO A LATTICE.

It chooses according to a model-dependent criterion.

---

# 11. TOUCH-AND-STOP BOUNDARY

In an ideal exact-threshold sensor:

once the exact yield threshold is observed,
p0 is identified exactly:

positive:
p0=q_+-1.

negative:
p0=q_-+1.

Then further probing gives no information about p0.

Under that special model:
touch-and-stop is structurally optimal if all additional plastic penetration has nonnegative cost.

But with finite step Delta q:
the observation identifies only a bin/interval.

Then:
epistemic value after first onset need NOT be zero.

Further refined probing could reduce uncertainty,
but may alter p and incur damage.

Therefore touch-and-stop is exact only in the ideal continuous/noiseless limit.

---

# 12. PID BRIDGE — KEEP STRUCTURAL, NOT CAUSAL

PID can analyze how multiple probe outputs jointly contain:
- redundant;
- unique;
- synergistic

information about p0.

But:

synergy variation
is not itself the cause of Blackwell incomparability.

And PID does not generally output a minimal sufficient experiment.

The valid bridge is:

MULTIPLE OBSERVATION CHANNELS
+
DEPENDENCE / COUPLING
->
JOINT INFORMATION STRUCTURE.

Keep this separate from:
Blackwell dominance
and
cost-aware probe selection.

---

# 13. FORMAL BRIDGE THAT IS NOW ACTUALLY PROVED

We can safely state:

## Theorem A — Probe-as-experiment

Every fixed probing policy pi with observation channel:

P(Y^pi|p0)

defines a Blackwell statistical experiment.

## Theorem B — Same-direction span dominance

Under prefix-compatible sensing:

Q1>=Q2
implies:

E_+^{Q1} >=_B E_+^{Q2}

and similarly for negative probes.

## Theorem C — Directional incomparability

For exact yield-onset observation:

0<Q<2

implies:

E_+^Q || E_-^Q.

These three statements create a real formal bridge.

The following remain OPEN:

- existence/nonexistence of pairwise LUBs in the physically feasible probe family;
- lattice structure of that family;
- exact relation between Blackwell antichains and the information-damage Pareto frontier;
- whether adaptive probes generate a richer order with nontrivial minimal upper bounds.

---

# 14. NEXT EXACT KNOT

Do not jump to PID or EFE next.

Solve the actual LUB question for a bounded probe family.

Define a finite discretization:

p0 in {-1,-1+h,...,1}

allowed probe policies:
- positive sweep;
- negative sweep;
- positive-then-negative;
- negative-then-positive;
- stop-on-yield;
- finite step h.

Track state mutation exactly.

For each policy:
construct channel matrix:

E_pi = P(Y^pi|p0).

Then:

1. compute Blackwell dominance by stochastic-kernel feasibility;
2. enumerate common upper bounds of E_+ and E_-;
3. identify minimal upper bounds;
4. test whether a unique LUB exists;
5. repeat as h decreases.

This is the shortest route to a TRUE finite theorem
before returning to the continuous limit.

---

# STOP CONDITION

Corrected directional Blackwell theorem:
CLOSED.

Pareto = Blackwell-antichain claim:
REJECTED.

No-LUB-for-probe-family claim:
OPEN.

Formal bridge status:
PARTIALLY PROVED, NOT YET COMPLETE.
