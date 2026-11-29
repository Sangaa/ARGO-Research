# THOTH — SMALLEST ORDER-DEPENDENT BLACKWELL TOY

Date: 2026-10-06
Status: EXACT FINITE COUNTEREXAMPLES
Originality: NONE CLAIMED
Parent: RESEARCH_COMMUTATION_LEVELS_NOT_AN_IMPLICATION_CHAIN.md

## Purpose

Construct explicit classical state-altering probes where probe order changes the Blackwell relation itself.

No mechanics claim yet. This is the smallest finite diagnostic skeleton.

Let initial hidden state:

X0 in {0,1,2}.

A probe deterministically changes the material state.
After both probes, the final state is observed perfectly.

Thus each ordered protocol induces a deterministic experiment about X0.

For deterministic experiments, Blackwell comparison reduces to partition refinement.

---

# MODEL A — STRICT ORDER DIFFERENCE

Define probe maps:

A:
0 -> 0
1 -> 0
2 -> 1

B:
0 -> 0
1 -> 1
2 -> 0.

Protocol AB means A first, then B:

B o A:
0 -> 0
1 -> 0
2 -> 1.

So the induced partition of initial states is:

{{0,1},{2}}.

Protocol BA means B first, then A:

A o B:
0 -> 0
1 -> 0
2 -> 0.

Partition:

{{0,1,2}}.

Therefore:

E_AB >_B E_BA.

The two state maps do not commute, and here order creates strict information dominance.

---

# MODEL B — ORDER CREATES BLACKWELL INCOMPARABILITY

Keep:

A:
0 -> 0
1 -> 0
2 -> 1.

Change B to:

B:
0 -> 0
1 -> 2
2 -> 0.

Then:

B o A:
0 -> 0
1 -> 0
2 -> 2.

Protocol AB distinguishes:

{2}
from
{0,1}.

Its partition is:

P_AB={{0,1},{2}}.

But:

A o B:
0 -> 0
1 -> 1
2 -> 0.

Protocol BA distinguishes:

{1}
from
{0,2}.

Its partition is:

P_BA={{0,2},{1}}.

Neither partition refines the other.

Therefore:

E_AB and E_BA are Blackwell-incomparable.

This is exact.

---

## Meaning

The same two classical state-altering operations can produce different information about the INITIAL state solely because their order changes which distinctions survive.

This gives a precise finite form of:

PATH ORDER
-> STATE TRANSFORMATION
-> SURVIVING DISTINCTIONS
-> BLACKWELL ORDER.

No quantum structure is involved.

---

## Distinction from the affine counterexample

Previous affine example:

state noncommutation
but
Blackwell equivalence.

Model A here:

state noncommutation
and
strict Blackwell dominance by one order.

Model B here:

state noncommutation
and
Blackwell incomparability.

Therefore state noncommutation alone does not determine the information relation.

All three information outcomes are possible:
- equivalence;
- strict dominance;
- incomparability.

The observation interface and state-transition structure decide which occurs.

---

## H283 — PATH ORDER CAN CHANGE THE BLACKWELL CLASS OF A DIAGNOSTIC EXPERIMENT

Exact finite examples establish possibility.

## H284 — STATE NONCOMMUTATION DOES NOT FIX THE INFORMATION-ORDER OUTCOME

It can coexist with equivalence, strict dominance or incomparability.

## H285 — INFORMATION LOSS CAN BE VIEWED AS ORDER-DEPENDENT ERASURE OF INITIAL-STATE DISTINCTIONS

For deterministic finite diagnostics, each protocol leaves a partition of X0. Probe order changes that surviving partition.

---

## Next physical bridge

Do not call this a plasticity theorem.

The next task is to realize the same finite partition skeleton inside a minimal constitutive/sensor model:
- three latent material classes;
- two loading directions;
- each direction changes an internal variable;
- final/on-path sensor readout;
- order AB preserves one material distinction;
- BA preserves a crossing distinction.

If such a constitutive realization requires artificial discontinuities, that is evidence the finite skeleton is mathematically possible but physically weak.

Human Action Required: NONE.
