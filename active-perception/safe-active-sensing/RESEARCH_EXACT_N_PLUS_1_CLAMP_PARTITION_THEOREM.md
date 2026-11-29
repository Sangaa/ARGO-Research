# THOTH — EXACT N+1 PARTITION THEOREM FOR PURE SCALAR CLAMP DIAGNOSTICS

Date: 2026-10-06
Status: PROVED IN DECLARED TOY CLASS
Originality: NONE CLAIMED
Parent: RESEARCH_AUDIT_CLAMPING_BRIDGE_AND_THREE_HYPOTHESES.md

## 1. Declared model class

Initial hidden state:

p0 in an interval I subset R.

Allowed probes are deterministic one-sided clamps:

L_a(p)=max(p,a)

or

U_b(p)=min(p,b).

At each probe, the observation is only the binary event:

C=1 if the clamp changed the current state;
C=0 otherwise.

The next probe threshold and orientation may be chosen adaptively from the previous binary event history.

No additional latent state.
No analog trajectory readout.
No noise.
No partial collapse.

Question:

After N probes, into how many distinguishable subsets of p0 can the complete event history partition I?

---

## 2. Key lemma — a clamped branch is informationally dead

Suppose two initial states p0 and p0' reach the same branch and a clamp maps both to the same constant c.

From that point onward their physical states are identical.

Because all later controls are functions only of the shared event history, both receive the same future probes.

Deterministic dynamics then produce identical future states and identical future event observations.

Therefore no later probe can re-split that collapsed branch.

---

## 3. Key lemma — only the no-clamp child remains live

On a branch where the current state still equals p0 over an interval J:

For L_a=max(p,a):

- clamp child J ∩ (-infinity,a] maps to constant a and becomes dead;
- no-clamp child J ∩ (a,infinity) retains p=p0 and remains live.

For U_b=min(p,b):

- clamp child J ∩ [b,infinity) maps to constant b and becomes dead;
- no-clamp child J ∩ (-infinity,b) retains p=p0 and remains live.

Thus a live interval can produce:
- at most one newly dead distinguishable interval;
- at most one surviving live interval.

There can never be two live descendants from one pure clamp.

---

## 4. Theorem

After N adaptive pure-clamp probes, the complete binary event record partitions the initial interval into at most:

N+1

distinguishable intervals.

### Proof by induction

N=0:
one live interval, so 1=0+1 cell.

Inductive hypothesis:
after n probes there are at most n dead distinguishable intervals plus one live interval.

At probe n+1:
- every dead branch remains unsplittable by Lemma 1;
- the unique live interval is either not split, or is split into one new dead interval plus one live interval by Lemma 2.

Therefore the number of cells increases by at most one.

Hence after N probes:

#cells <= N+1.

QED.

---

## 5. Tightness

The bound is achievable.

Take I=[-1,1] and choose N increasing lower clamps:

a1<a2<...<aN

strictly inside I.

Apply:

L_a1, L_a2, ..., L_aN.

The event history distinguishes:

[-1,a1],
(a1,a2],
...
(a_{N-1},aN],
(aN,1].

Exactly N+1 intervals.

Therefore:

MAXIMAL PARTITION COUNT = N+1

in the declared model class.

---

## 6. Why adaptation does not beat the bound

Adaptive binary decision trees usually suggest up to 2^N leaves.

But here the physics destroys one child at every informative split.

The clamped child loses its dependence on p0 and becomes unsplittable.

Only the no-clamp child carries unresolved analog identity forward.

So the decision tree is not a full binary tree.

It is a comb:

one continuing spine
+
at most one dead leaf per probe.

This is the physical reason for linear rather than exponential partition growth.

---

## 7. Information corollary for a discrete equal-cell prior

If a policy achieves N+1 equiprobable terminal cells and the observation is the complete event history, then the event record can carry at most:

log2(N+1)

bits about the cell identity.

This is a combinatorial bound, not a general differential-mutual-information bound for continuous p0.

---

## 8. Ways to break the theorem

The theorem no longer applies if a probe can create two descendants that both retain distinct p0-dependence.

Examples:
- nondestructive threshold comparisons;
- analog sub-yield measurements;
- partial contractions rather than point clamps;
- multiple latent variables;
- noisy/stochastic state transitions;
- observations of continuous trajectory features.

Thus the theorem is a property of PURE IRREVERSIBLE ONE-SIDED CLAMP DIAGNOSTICS, not of scalar experimental design in general.

---

## H290 — PURE CLAMP DIAGNOSTIC TREES ARE COMBS, NOT FULL BINARY TREES

Irreversible point collapse kills one branch at each informative split.

## H291 — EXACT PARTITION CAPACITY

For N adaptive deterministic pure-clamp/event-only probes on one scalar hidden interval:

MAX CELLS = N+1.

## H292 — PHYSICAL ERASURE CAN REDUCE ADAPTIVE QUERY COMPLEXITY FROM EXPONENTIAL TO LINEAR

A generic adaptive binary query tree can have 2^N leaves.
The pure clamp class has only N+1 distinguishishable cells because informative branching destroys one child's latent-state resolution.

No claim of general novelty.

Human Action Required: NONE.
