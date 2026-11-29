# THOTH — FULL-COLUMN-RANK RECOVERY REDUCTION THEOREM

Date: 2026-10-05
Status: EXACT RESTRICTED THEOREM
Originality: NOT CLAIMED

Parents:
- RESEARCH_RECOVERY_FIBERS_AND_TARGET_PRESERVING_MERGE_HYPERGRAPH.md
- RESEARCH_COUPLING_CUBE_EXACT_BOUNDARY_CLASSIFICATION.md

## 0. The obstacle

The deterministic merge hypergraph is not complete for noisy targets.

Smallest counterexample:

Let U=I_k and let there be one genuinely stochastic target T with distinct recovery rows.

The recovery fiber is the singleton {T}, so no pair of U outputs need have equal target-recovery rows and no deterministic merge may preserve T.

Yet U is obviously non-minimal as an upper bound of T because:

I_k >_B T,

and T itself is a strictly less informative upper bound of itself.

Therefore:

NO STRICT DETERMINISTIC MERGE
DOES NOT IMPLY
MINIMAL CUB.

A genuinely stochastic compression can exist with no deterministic merge witness.

This kills any attempt to make the merge hypergraph a complete general criterion.

---

## 1. Setup

Let U be an n x k finite experiment with FULL COLUMN RANK k.

Let targets T_j satisfy:

U >=_B T_j.

Because U has full column rank, each recovery equation:

U G_j = T_j

has at most one solution G_j.

Since U dominates T_j, that solution exists and is row-stochastic.

Thus each recovery fiber is a singleton:

F_j(U)={G_j}.

Interpret each G_j itself as an experiment whose hidden state is the U-output identity r in {1,...,k}.

---

## 2. Theorem — common-upper-bound reduction to recovery channels

Let K be any row-stochastic garbling of U.

Then:

U K >=_B T_j for every j

IFF

K >=_B G_j for every j.

### Forward

If U K >= T_j, then for each j there exists H_j with:

U K H_j = T_j = U G_j.

Because U has full column rank:

K H_j = G_j.

Therefore K >= G_j.

### Reverse

If K >= G_j, choose H_j with:

K H_j=G_j.

Then:

U K H_j = U G_j = T_j.

Therefore U K >= T_j.

QED.

So target-preserving compressions below U are in one-to-one structural correspondence with common upper bounds of the recovery channels G_j that are themselves garblings of identity.

But every channel K on the k source identities is automatically a garbling of I_k.

---

## 3. Strictness transfer

Suppose:

U K ~_B U.

Because U K is already a garbling of U, equivalence requires:

U K L = U

for some stochastic L.

Full column rank of U implies:

K L = I_k.

Thus K Blackwell-dominates I_k.

But I_k trivially dominates every K.

Therefore:

K ~_B I_k.

Conversely, if K~I_k then UK~U.

Hence:

U K <_B U
IFF
K <_B I_k

up to Blackwell equivalence.

---

## 4. Main corollary — minimality recursion

For full-column-rank U:

U is a minimal common upper bound of targets T_1,...,T_m

IFF

I_k is a minimal common upper bound of the unique recovery experiments G_1,...,G_m.

This is exact.

The original minimality question on the hidden-state experiment U is reduced to a new Blackwell CUB question on U's output identities.

---

## 5. Why this explains the earlier examples

### A. Identity + one noisy target

U=I.

Unique recovery:

G=T.

Identity is not a minimal upper bound of T because T itself is lower.

Therefore U is non-minimal.

No deterministic merge is needed; the strict compression is stochastic.

### B. Exceptional coupling segment L1

After quotienting the proportional AC/BC split, the 3-output experiment V_a is full rank.

Its unique recoveries are:

G2:
state C* -> C,
states AD,BD -> D.

G1:
AD -> A,
BD -> B,
C* -> randomized A/B.

Any experiment K dominating both G1 and G2 must:
- distinguish C* perfectly from {AD,BD} because G2 is deterministic across that cut;
- distinguish AD perfectly from BD because G1 gives them opposite deterministic labels.

Therefore K must reveal all three source identities.

So:

K >= I_3.

Thus I_3 is the minimal CUB of {G1,G2}, and by the theorem V_a is minimal.

This converts the earlier boundary proof into a special case of the reduction theorem.

---

## 6. Geometric interpretation

For full-column-rank U, the target-recovery problem factors into two layers:

PHYSICAL / SOURCE LAYER:
U maps hidden state theta to source-output identity r.

TASK / RECOVERY LAYER:
G_j maps r to target output y_j.

Any admissible information compression below U acts entirely between these layers:

theta -> U -> r -> K -> z -> H_j -> y_j.

Because U is injective as a linear map on output-mixture coefficients, no equality can hide behind U.

Therefore the compression geometry is exactly the Blackwell geometry of the recovery channels.

This is why full column rank is the critical algebraic condition.

---

## 7. What breaks without full column rank

If U has a nontrivial right nullspace:

U X = 0

for some nonzero X.

Then different recovery maps G_j can satisfy the same:

U G_j = T_j.

Likewise:

U K H_j = U G_j

does NOT imply:

K H_j = G_j.

The physical/source layer can hide changes in recovery maps.

Therefore the reduction to unique recovery channels fails.

The full recovery fibers F_j(U), not selected representatives, become essential.

This identifies the next mathematical boundary precisely.

---

## 8. Literature collision

Classical minimal sufficiency says that proportional likelihood outcomes can be quotiented without losing full information about the parameter, and Blackwell equivalence is characterized by mutual garbling.

The present theorem is an elementary finite matrix consequence of full column rank plus Blackwell factorization.

It is NOT claimed as novel.

Its value inside this research program is organizational:
it tells us exactly when the messy target-preserving compression problem reduces to an ordinary CUB problem on recovery channels.

---

## 9. H235 — DETERMINISTIC MERGES ARE NOT COMPLETE FOR NOISY TARGETS

A strict stochastic target-preserving compression can exist even when no strict deterministic output merge is possible.

## 10. H236 — FULL COLUMN RANK SEPARATES SOURCE GEOMETRY FROM RECOVERY GEOMETRY

When U has full column rank, every target-preserving compression below U is exactly a common upper bound of the unique recovery channels.

## 11. H237 — MINIMAL-CUB TESTING CAN RECURSE TO THE OUTPUT-IDENTITY SPACE

For full-column-rank U, U is minimal over targets iff identity on U's output identities is minimal over the recovery channels.

## 12. H238 — RANK DEFICIENCY IS WHERE RECOVERY-FIBER GEOMETRY BECOMES ESSENTIAL

Without full column rank, equality after U no longer identifies the downstream factorization, so recovery representatives cannot replace recovery fibers.

---

## 13. Next autonomous target

The next genuinely hard case is now sharply isolated:

RANK-DEFICIENT CANDIDATE CUBs.

Questions:
1. Can a rank-deficient U be minimal even when every selected recovery representative appears compressible?
2. Can nullspace freedom allow target-preserving stochastic compression that no single recovery map reveals?
3. Is there a quotient of recovery fibers by ker(U) that restores a recursive reduction theorem?
4. Can the problem be expressed as geometry in the affine quotient:
   recovery maps modulo X with U X=0?

This is now the next knot.

Human Action Required: NONE.
