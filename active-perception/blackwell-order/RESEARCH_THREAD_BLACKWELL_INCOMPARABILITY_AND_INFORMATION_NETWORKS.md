# THOTH OPEN RESEARCH — BLACKWELL INCOMPARABILITY AND INFORMATION NETWORKS

Date: 2026-10-03
Status: NON-CANONICAL / PURE MATHEMATICAL-SYSTEMS RESEARCH

## Focused question

Does information admit one global ranking,
or are there genuinely incomparable experiments?

We test this with the smallest clean deterministic example.

---

## Three hidden states

Let:

theta in {1,2,3}.

Define experiment E1:

theta=1 -> A
theta=2 -> B
theta=3 -> B

So E1 answers:

"Is theta equal to 1?"

It perfectly distinguishes:
1
from
{2,3}

but merges 2 and 3.

Channel matrix, rows (A,B), columns (1,2,3):

E1 =
[1 0 0
 0 1 1].

Now define experiment E2:

theta=1 -> D
theta=2 -> C
theta=3 -> D

So E2 answers:

"Is theta equal to 2?"

It perfectly distinguishes:
2
from
{1,3}

but merges 1 and 3.

Rows (C,D), columns (1,2,3):

E2 =
[0 1 0
 1 0 1].

---

## Proof of incomparability

### E1 cannot Blackwell-dominate E2

Any garbling of E1 can only depend on whether the observed symbol was A or B.

But under E1:
theta=2 and theta=3 both always produce B.

Therefore every garbling of E1 must give identical output distributions for theta=2 and theta=3.

E2 does not:
theta=2 -> C
theta=3 -> D.

So no stochastic garbling K can satisfy:

E2 = K E1.

Hence:

E1 does not dominate E2.

### E2 cannot Blackwell-dominate E1

Under E2:
theta=1 and theta=3 both always produce D.

Therefore every garbling of E2 must treat theta=1 and theta=3 identically.

But E1 distinguishes them:
theta=1 -> A
theta=3 -> B.

So:

E2 does not dominate E1.

Therefore:

E1 and E2 are Blackwell-incomparable.

---

## H148 — INFORMATION IS NOT A SINGLE LADDER

There is no scalar "amount of information" that can rank all experiments consistently.

E1 knows one distinction.
E2 knows a different distinction.

Neither contains the other.

Thus information structure is at least partially ordered,
not totally ordered.

---

## Combine the experiments

Observe both outputs:

E12 = (E1,E2).

Then:

theta=1 -> (A,D)
theta=2 -> (B,C)
theta=3 -> (B,D).

All three hidden states are now uniquely identified.

So the combination strictly dominates each component.

This creates:

E1   E2
 \   /
  \ /
  E12

where E1 and E2 are incomparable,
but their combination is more informative than both.

---

## Deterministic partition interpretation

E1 induces partition:

{{1},{2,3}}.

E2 induces partition:

{{2},{1,3}}.

Their common refinement is:

{{1},{2},{3}}.

For deterministic experiments,
combining observations corresponds to intersecting partition cells.

Thus the joint experiment realizes a natural least common refinement in this simple case.

---

## Important caution — this does NOT generalize automatically

The full Blackwell order over stochastic experiments is richer than deterministic partition refinement.

For three or more states,
the Blackwell order is not generally a lattice:
two experiments need not possess a unique least upper bound or greatest lower bound.

So:

"just combine them and get THE join"

is safe in this deterministic partition example,
but not a universal rule for arbitrary noisy experiments.

This is precisely why the information structure is better thought of as a network / preorder / category-like system than a single chain.

---

## Garblings as arrows

Write:

E1 -> E2

when there exists a stochastic channel K such that:

E2 = K o E1.

Interpretation:

E2 can be simulated from E1 by discarding/garbling information.

These arrows compose:

if
E1 -> E2
and
E2 -> E3,

then
E1 -> E3.

There is also an identity garbling:

E -> E.

Therefore experiments with garbling maps naturally support a compositional arrow structure.

After quotienting experiments that mutually simulate each other,
the preorder becomes a partial order of Blackwell-equivalence classes.

---

## H149 — THE DEEPER OBJECT IS COMPOSITIONAL, NOT NUMERICAL

A metric gives:

distance(E1,E2).

A partial order gives:

who can simulate whom.

A compositional network additionally gives:

HOW information can be transformed,
lost,
combined,
or routed.

This preserves more structure than a single number.

---

## Reappearance of the session-wide pattern

Earlier:
N, N^2, N^3 individually were insufficient;
their composition and relative alignment mattered.

Now:
individual experiment "scores" are insufficient;
their composability and relative informativeness matter.

The same abstract lesson appears again:

ELEMENT VALUES
<
RELATIONS
<
COMPOSITION OF RELATIONS.

This is structurally analogous,
not evidence of a universal law.

---

## H150 — COMBINATION CAN CREATE DISTINCTIONS ABSENT FROM EACH COMPONENT

E1 alone cannot distinguish 2 vs 3.

E2 alone cannot distinguish 1 vs 3.

Together they distinguish all three states.

So information can be complementary.

This is not simple redundancy.

It is relational complementarity:
different experiments resolve different equivalence classes.

---

## Quotient/refinement interpretation

Start with model set:

{1,2,3}.

E1 partitions it into:

{1} | {2,3}.

E2 partitions it into:

{2} | {1,3}.

Combined:

{1} | {2} | {3}.

Thus experiment combination performs refinement by intersecting partitions.

This provides a finite exact realization of the session's:

QUOTIENT <-> REFINE

cycle.

---

## H151 — A GOOD EXPERIMENT NEED NOT BE GLOBALLY "BETTER"

An experiment can be valuable because it resolves a distinction orthogonal to what existing experiments already resolve.

Therefore experiment selection should consider:

MARGINAL REFINEMENT GIVEN CURRENT INFORMATION,

not only standalone informativeness.

This reconnects to:
- active perception;
- expected information gain;
- complementarity;
- non-greedy experiment design.

---

## Next question

The deterministic example has a clean common refinement.

Now test a harder case:

NOISY / STOCHASTIC EXPERIMENTS.

Question:

Can two noisy Blackwell-incomparable experiments fail to have a unique least common refinement?

If yes,
then the information world is not merely a partition lattice.

It is a more general directed network of stochastic transformations.

Secondary question:

What does "combining" experiments mean when they are conditionally dependent rather than independent given theta?

This may force us to include joint-coupling structure,
not only marginal experiment channels.

## Current mother-spool candidate

INFORMATION RELATIONS
+
COMPOSITION
+
COMPLEMENTARITY
+
GARBLING / REFINEMENT MAPS.

More compactly:

COMPOSITIONAL STRUCTURE OF DISTINCTIONS.

No universal theory claim.

## Stop condition

One exact incomparability example established.
No domain expansion.
Next move: noisy experiments only.
