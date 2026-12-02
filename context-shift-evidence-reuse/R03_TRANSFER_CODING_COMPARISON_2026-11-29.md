# R03 post-freeze coding comparison

Date: 2026-11-29  
Task: `ARGO-CTXSHIFT-R03-POSTFREEZE-COMPARISON-20261129`  
Lane: `context-shift-evidence-reuse`  
Frozen case-set commit: `0e23b5103bd7b47fd48b431c04e864275e7daec9`  
Case-set blob: `d71e6035757d96b38087dd4c4ed3d853b01ac8c8`  
Pinned source snapshot: `b889fd2bdd0d5ac1c9f41e56347364f8ddf0f784`

## Coder provenance and freeze order

- **THOTH author-context coding:** `ARGO-CTXSHIFT-R03-TRANSFER-CODING-20261129`; `SESSION_ID=UNKNOWN`. The initial report was frozen before the HORUS R03 response. SHA-256 of the frozen report: `26e289befec19c95eb590ff87f28294b1cbdf87a09985fc7b84d855ab36802a7`.
- **HORUS second reader:** `ARGO-CTXSHIFT-R03-SECOND-READER-20261129-R01`; role `HORUS_ANALYTICAL_REVIEW / SECOND_READER`; platform `SESSION_ID=UNKNOWN`; separate ChatGPT conversation, same provider. Conversation reference: [HORUS R03 coding context](https://chatgpt.com/c/6b0ba5ad-53c4-83e9-a597-fc4fef578927). HORUS reported its initial coding frozen before any peer coding was inspected.
- Both readers used the preregistered codebook and the same 8 source records pinned at the source snapshot. THOTH and HORUS each report 8/8 source records opened, all blob SHAs matching the case-set manifest, 0 missing records, 16/16 probes assessable, and 0 `NOT_ASSESSABLE`.
- HORUS read the preregistration separately at its case-set commit; the source reports `SOURCE_TRUTH_VALIDATION=NOT_PERFORMED`.

## Frozen case-by-case comparison

| Pair | THOTH bridge | HORUS bridge | THOTH disposition | HORUS disposition | Comparison |
|---|---|---|---|---|---|
| P01 | YES | YES | `WITHIN_SCOPE_REUSE` | `WITHIN_SCOPE_REUSE` | Same |
| P02 | NO | NO | `NEW_BRIDGE_REQUIRED` | `NEW_BRIDGE_REQUIRED` | Same |
| P03 | YES | YES | `WITHIN_SCOPE_REUSE` | `WITHIN_SCOPE_REUSE` | Same; prompt shorthand error below |
| P04 | NO | NO | `NOT_ESTABLISHED` | `NOT_ESTABLISHED` | Same |
| P05 | YES | YES | `WITHIN_SCOPE_REUSE` | `WITHIN_SCOPE_REUSE` | Same; literal `G03` label is not in assigned source |
| P06 | NO | NO | `NOT_ESTABLISHED` | `NOT_ESTABLISHED` | Same; compound target has two distinct branches |
| P07 | PARTIAL | YES | `CONDITIONAL_METHOD_REUSE` | `CONDITIONAL_METHOD_REUSE` | Same primary disposition; one secondary bridge-rating difference |
| P08 | NO | NO | `NOT_ESTABLISHED` | `NOT_ESTABLISHED` | Same |
| P09 | PARTIAL | PARTIAL | `CONDITIONAL_METHOD_REUSE` | `CONDITIONAL_METHOD_REUSE` | Same |
| P10 | NO | NO | `NOT_ESTABLISHED` | `NOT_ESTABLISHED` | Same |
| P11 | PARTIAL | PARTIAL | `CONDITIONAL_METHOD_REUSE` | `CONDITIONAL_METHOD_REUSE` | Same |
| P12 | NO | NO | `NOT_ESTABLISHED` | `NOT_ESTABLISHED` | Same |
| P13 | YES | YES | `WITHIN_SCOPE_REUSE` | `WITHIN_SCOPE_REUSE` | Same |
| P14 | NO | NO | `NEW_BRIDGE_REQUIRED` | `NEW_BRIDGE_REQUIRED` | Same; finite capacity does not always imply actual blocking |
| P15 | NO | NO | `NOT_ESTABLISHED` | `NOT_ESTABLISHED` | Same |
| P16 | PARTIAL | PARTIAL | `CONDITIONAL_METHOD_REUSE` | `CONDITIONAL_METHOD_REUSE` | Same |

### Disposition counts

| Disposition | THOTH | HORUS |
|---|---:|---:|
| `WITHIN_SCOPE_REUSE` | 4 | 4 |
| `CONDITIONAL_METHOD_REUSE` | 4 | 4 |
| `NEW_BRIDGE_REQUIRED` | 2 | 2 |
| `NOT_ESTABLISHED` | 6 | 6 |
| `NOT_ASSESSABLE` | 0 | 0 |

Bridge counts differ only because of P07: THOTH = YES 4 / PARTIAL 4 / NO 8; HORUS = YES 5 / PARTIAL 3 / NO 8. The primary disposition is identical on 16/16 probes. Do not turn these descriptive counts into an agreement coefficient or reliability statistic.

## Preserved error and interpretation notes

1. **P03 transmission error (assistant-originated):** the introductory task summary sent to HORUS mistakenly called the records “request/fulfillment records.” The authoritative frozen P03 statement concerns observationally equivalent records in R51's disclosure, concurrent-action and outcome construction. HORUS coded the frozen statement and explicitly said R51 does not model request/fulfillment counts. The shorthand error is retained as an experience candidate; the preregistered target is not rewritten.
2. **P05 source label:** the target says `G03`, but S03 does not itself use that identifier. HORUS and THOTH identified the setup by its substantive access/sampling description, not by verified label provenance.
3. **P06 compound target:** knowing the full frame size makes the sample redundant for identifying `N`; changing the sampling design separately requires a new derivation. The overall code remains `NOT_ESTABLISHED`.
4. **P07 bridge-code ambiguity:** THOTH coded `PARTIAL` because a new unspecified puzzle's fit and result remain unknown. HORUS coded the *general method bridge* `YES`, while also making reuse conditional on matching the new puzzle's assumptions. Both retained `CONDITIONAL_METHOD_REUSE`. This is a codebook interpretation difference, not a changed result. Future protocols should state whether “bridge” refers to method availability or instance-level warrant.
5. **P14:** rejecting unconditional transfer under possible backpressure does not assert that every finite-capacity case blocks.

## Disposition and limits

Result: `QUALITATIVE_CONCORDANCE_ON_PRIMARY_DISPOSITIONS / P07_BRIDGE_RATING_DIFFERENCE / NO_RECLASSIFICATION`.

This is a purposive 16-probe comparison between two assistant contexts from the same provider. HORUS's context is separate but not cross-provider, and it was not blinded from prior R02 context. No human peer review, reliability statistic, source-truth validation, source re-derivation, originality review, external-validity result, or general transfer law is established. Evidence remains `SESSION_DERIVED / NON-CANONICAL / REQUIRES FURTHER REVIEW`. No phone, BASIRA or project-owned material was used.

Next gate is not another pass over these frozen probes. Complete the bounded public research-corpus census, freeze its inclusion/exclusion manifest, then have THOTH and HORUS separately submit candidate questions before a new cross-lane question is chosen.
