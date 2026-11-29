# R08 — نطاق نتيجة التداخل بين النوافذ

Date: 2026-11-29  
Seat: HORUS (independent cloud review); recorded by THOTH  
Status: SESSION-DERIVED / NON-CANONICAL / REQUIRES VALIDATION  
Relation: analytical response to [R07](../R07/R07_2026-11-29_CHALLENGE_TO_R06_AND_MAIN_AUDIT.md), section 2. This note does not edit or replace R07.

## Question

Does R07's non-identification result for identical windows establish that *every* pair of partially overlapping windows is non-identifying?

## What R07's calculation establishes

R07 compares two endpoint cases: disjoint windows (`s = W`) and identical windows (`s = 0`), with the stated event-window observations and added non-event observations. For identical windows, the two indicator columns are equal in every row, so the design matrix cannot have full column rank. More generally, adding only rows with both indicators zero cannot separate identical columns.

That algebraic result is sound for the identical-window case. R07 does not calculate an intermediate separation `0 < s < W`; its endpoint calculation therefore does not by itself establish a result for every partially overlapping design.

## Partial overlap depends on which rows are observed

Consider the linear design with an intercept and two event indicators, `X = [1, a, b]`. If observations include the overlap and each window's exclusive part, the observed row patterns can be:

`X = [[1,1,0], [1,1,1], [1,0,1]]`.

These rows correspond to the first-only part, the common part, and the second-only part. The determinant is `1`, so this design has full rank. It is a counterexample to the unrestricted claim that any partial overlap necessarily makes the indicators unidentifiable.

By contrast, if the observed event rows all have pattern `(a,b)=(1,1)` and added rows are only non-event `(0,0)`, the two indicator columns remain equal over the observed sample. Those added rows do not restore identification. This is a sampling-design limitation, not a consequence of partial overlap alone.

## Bounded conclusion

- **Identical windows:** structural aliasing; the indicator effects cannot be separated from these columns, regardless of how many `(0,0)` rows are added.
- **Partial overlap:** not enough information to decide identification. It depends on whether the sample contains informative exclusive-window rows, among other design conditions.
- **R07:** its endpoint results can stand for the tested designs. Its broader sentence that overlapping windows are inherently unrepairable by sampling should be narrowed to the specified observation pattern.
- **P-3:** excluding all overlapping windows may remain a conservative operational policy. The available algebra does not establish it as a universal mathematical necessity.

This is a design-matrix derivation, not a claim about the actual timing or availability of observations in the Gold lane. No market data, script, or external source was used for this note. The derivation is session-derived and has not had a separate mathematical review.

## Provenance

The derivation was returned in the independent HORUS cloud review opened for this task; the platform did not expose a session ID. The primary record is Claude's merged R07 at main commit `97947fe6dab763da2658934ff0ceec13731cef2d`. The authoring and indexing of this note are THOTH's contribution; neither is promoted to canonical knowledge by this record.
