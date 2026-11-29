# THOTH — RANK-DEFICIENT RECOVERY QUOTIENT AND GHOST INFORMATION

Date: 2026-10-05
Status: EXACT REFORMULATION + COUNTEREXAMPLE
Originality: NOT CLAIMED

Parent:
RESEARCH_FULL_COLUMN_RANK_RECOVERY_REDUCTION_THEOREM.md

## 0. Problem

When U is rank-deficient, recovery maps are not unique.

A selected recovery G may appear highly informative about U's output identity even though that information completely disappears after composition with U.

This means ordinary Blackwell order on recovery representatives can overstate physically/statistically relevant information.

---

## 1. Small exact counterexample

Let:

U =
[0.6  0.3  0.1
 0.1  0.3  0.6].

U has rank 2, not full column rank.

Define a binary recovery G by its probability of output A:

g=(0.2,0.8,0.2).

Then:

U g
=
(0.38,0.38)^T.

So the composed target T=U G is completely uninformative about the hidden state theta.

But G itself is NOT uninformative about the intermediate U-output identity:
its second row behaves differently from its first and third rows.

Let K be the one-symbol constant channel from the three U-output identities.

K cannot Blackwell-dominate G:
a constant channel cannot generate the nonconstant rows of G.

Yet:

U K

is a completely uninformative experiment and therefore can generate:

U G = T.

Thus:

K not >=_B G

but

U K >=_B U G.

This is the exact failure of the full-column-rank reduction.

---

## 2. Interpretation: ghost information

The variation in G across intermediate identities lies partly in directions that U never exposes at the theta level.

It is information about the arbitrary latent decomposition of U's output mixture, not information that survives composition back to the original hidden-state experiment.

Call this provisionally:

GHOST INFORMATION RELATIVE TO U.

This is terminology for the research notebook, not an originality claim.

The lesson is:

INFORMATION ABOUT AN INTERMEDIATE REPRESENTATION
NEED NOT BE
INFORMATION ABOUT THE ORIGINAL HIDDEN STATE.

---

## 3. Kernel equivalence of recovery maps

For fixed output alphabet define:

G ~_ker(U) G'

iff

U G = U G'.

Equivalently:

G-G' lies in the right nullspace of the linear map X -> U X.

A target T dominated by U does not identify one recovery map.

It identifies an affine recovery class:

[G]_U
=
{G' row-stochastic : U G'=T}.

This is exactly the recovery fiber F_T(U).

So the recovery fiber is not nuisance ambiguity.
It is the correct quotient object created by rank deficiency.

---

## 4. U-relative Blackwell preorder

For channels A,B whose input is the U-output identity, define:

A >=_U B

iff

U A >=_B U B.

Equivalently:

there exists a stochastic H such that

U A H = U B.

This is a preorder.

Its equivalence classes identify channels that are indistinguishable for the original hidden-state experiment after admissible post-processing.

When U has full column rank:

A >=_U B

reduces to ordinary:

A >=_B B,

because U A H=U B implies A H=B.

When U is rank-deficient, >=_U is generally coarser.

---

## 5. Exact minimality restatement for arbitrary U

Let targets be:

T_j=U G_j,

where each G_j is any representative from the nonempty recovery fiber.

Because the definition uses only U G_j, the representative choice does not matter.

Then a garbling K of identity preserves all targets iff:

K >=_U G_j

for every j.

Therefore:

U is a minimal common upper bound of T_1,...,T_m

iff

the identity channel I_k is a minimal common upper bound of the recovery classes [G_j]_U under the U-relative preorder, modulo equivalence induced by U.

This is an exact reformulation for arbitrary finite U.

It is mostly a structural re-expression, not yet an algorithmic solution.

---

## 6. Why this matters

The full-column-rank theorem said:

ordinary recovery-channel geometry is enough.

The rank-deficient result says:

NO.

First quotient by what U can actually transmit.

Otherwise one may mistake intermediate-coordinate distinctions for scientifically available information.

This echoes several earlier THOTH threads:

REPRESENTATION DISTINCTION
!=
OBSERVABLE DISTINCTION.

and:

MODEL COORDINATE
!=
PHYSICAL INVARIANT.

Here the statement is exact linear channel algebra.

---

## 7. Connection to classical sufficiency

Classical minimal sufficiency quotients observations with proportional likelihood functions.

Rank deficiency is broader than proportional-column redundancy:
columns can participate in linear dependencies without being pairwise proportional.

Therefore simply collapsing proportional likelihood rays does not remove all recovery ambiguity.

The correct object for target recovery is the full affine fiber:

{G : U G=T}.

This is where the research departs from a simple likelihood-ray quotient.

No novelty claim:
comparison-of-experiments and Markov-kernel literature already provides much more general categorical and sufficiency frameworks.

---

## 8. Algorithmic consequence

Testing:

K >=_U G_j

for FIXED K is still a linear feasibility problem in H_j:

U K H_j = U G_j.

So candidate-compression verification remains LP-friendly.

The hard part is searching over K.

This suggests a two-level method:

1. generate structurally motivated K candidates:
   deterministic merges, symmetry quotients, low-output stochastic kernels;
2. verify each by LP against all targets.

For exact minimality, however, absence of these candidates is not proof unless the search family is exhaustive.

---

## 9. H239 — RECOVERY REPRESENTATIVES CAN CONTAIN GHOST INFORMATION

A recovery map can distinguish intermediate outputs in ways that vanish completely after composition with a rank-deficient parent experiment.

## 10. H240 — RANK DEFICIENCY INDUCES A RELATIVE INFORMATION ORDER

The physically/statistically relevant comparison of recovery channels is A >=_U B iff U A >=_B U B, not necessarily ordinary Blackwell order on A,B.

## 11. H241 — RECOVERY FIBERS ARE QUOTIENT CLASSES, NOT MERE SOLVER NONUNIQUENESS

When U is rank-deficient, the affine family of recoveries represents exactly the downstream maps that are observationally identical from the original hidden-state interface.

## 12. H242 — PROPORTIONAL-LIKELIHOOD QUOTIENTING DOES NOT REMOVE GENERAL NULLSPACE AMBIGUITY

Pairwise proportional columns explain one kind of redundancy; higher-order linear dependence can leave additional recovery freedom.

---

## 13. Literature collision note

First-pass search confirms that:
- Blackwell sufficiency is classical garbling/factorization;
- minimal sufficiency is tied to likelihood classes;
- modern categorical treatments study comparison of statistical experiments through Markov kernels and coarse-grainings;
- the phrase "Blackwell order relative to Y" is already used in PID literature for the ordinary order with Y as the target variable.

Therefore do NOT market "U-relative Blackwell order" as a new named order.
It is notebook shorthand for the pullback preorder induced by composition with U.

---

## 14. Next autonomous target

The mathematical bottleneck is now clear:

SEARCH OVER STOCHASTIC K.

Try the smallest rank-deficient finite cases and ask:

Can every strict U-relative compression be witnessed by a kernel K with output alphabet size < k?

If yes under useful conditions, minimality becomes a finite family of dimension-reduction feasibility problems.

If no, construct a strict same-cardinality stochastic compression that cannot be replaced by any smaller-alphabet witness.

This connects minimality to nonnegative rank / channel factorization geometry.

Human Action Required: NONE.
