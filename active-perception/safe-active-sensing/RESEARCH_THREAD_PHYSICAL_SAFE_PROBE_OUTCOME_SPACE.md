# THOTH — PHYSICAL SAFE-PROBE OUTCOME SPACE

Date: 2026-10-04
Status: CONCEPTUAL CORRECTION + NEXT PROOF TARGET

## Correction

The previous note informally listed three possibilities for the physically constrained family:
1. no common upper bound;
2. common upper bounds but no least one;
3. a physically realizable LUB.

That trichotomy is NOT logically exhaustive unless the admissible family and the meaning of LUB are specified carefully.

For a poset of physically admissible experiments F and two probes P,N, define:
U_F(P,N) = {E in F : E >=_B P and E >=_B N}.

Then the exhaustive top-level split is only:

A. U_F(P,N) is empty.
B. U_F(P,N) is nonempty.

If nonempty, several structurally different cases are possible:
B1. U_F has a least element (a physical LUB).
B2. U_F has no least element.

B2 itself can include:
- multiple incomparable minimal upper bounds;
- one or more minimal upper bounds but no least element;
- no minimal upper bounds at all (e.g. infinite descending refinement / open-limit behavior);
- infimum-like limiting behavior outside F;
- equivalent representatives that look different physically but are the same Blackwell class.

Therefore "three possibilities" was a useful finite intuition, not a theorem.

## Important distinction

A least upper bound is an order-theoretic object, not merely a minimal upper bound.

Least upper bound L:
L <=_B U for every common upper bound U.

Minimal upper bound M:
there is no strictly smaller common upper bound below M.

There can be many minimal upper bounds and no least one.

## Physical-family complication

If admissibility includes cost/damage thresholds, the feasible set may not be closed under limits or composition. Therefore even if increasingly better common upper bounds approach a boundary experiment, the boundary may be inadmissible and no minimal upper bound need exist.

This possibility becomes important once finite step size tends to zero, or damage limits are strict.

## Next proof target

Before enumerating policies, declare the first admissible family finite so pathological infinite-limit cases cannot occur.

For a finite family F:
- if U_F is nonempty, at least one minimal upper bound exists;
- still, a least upper bound need not exist.

Thus the first finite computation has exactly:
1. no common upper bound;
2. common upper bounds with a least element;
3. common upper bounds without a least element (necessarily with >=2 incomparable minimal Blackwell classes).

After solving the finite family, relax to continuous policy spaces where additional cases reappear.

## H191 — OUTCOME TAXONOMY DEPENDS ON CLOSURE OF THE ADMISSIBLE FAMILY

Claims about LUB alternatives must state whether the policy family is finite/closed. Finite enumeration suppresses limit pathologies that can return in continuous control spaces.

## Human action required

NONE.
