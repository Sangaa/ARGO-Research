# R03 preregistered transfer-coding case set

Date: 2026-11-29  
Task: `ARGO-CTXSHIFT-R03-TRANSFER-CODING-20261129`  
Source snapshot: `b889fd2bdd0d5ac1c9f41e56347364f8ddf0f784`  
Case-set author: current assistant context (owner-addressed THOTH context; `SESSION_ID=UNKNOWN`).  
Status: FROZEN BEFORE R03 SOURCE CODING / OUTCOMES NOT OBSERVED.

## Question and bounded scope

Can evidence-class-specific source-to-target coding distinguish reuse within stated scope, conditional reuse of a method, a need for a new bridge, and unsupported receiving claims across a larger purposive set than R02?

This R03 pilot contains 16 constructed probes over eight public source records from eight records in several research lanes. The receiving statements below are diagnostic targets written for this coding exercise. They are **not** claims already made or endorsed by ARGO, the owner, or the source authors. The sample is purposive, not random, and does not estimate any repository-wide frequency. The case set does not claim the research corpus is complete.

## Frozen coding protocol

For each source-target pair, each reader will code before seeing the other's output:

1. Source evidence class as the source presents it; exact source claim and warrant; receiving statement; changed/unknown dimensions; explicit bridge (`YES / PARTIAL / NO`); primary disposition; short rationale; source path plus heading/line.
2. Keep fact-of-source separate from validity: a source report is not fresh validation.
3. Use the dispositions without a numeric scale:
   - `WITHIN_SCOPE_REUSE`: the receiving statement is entailed or directly supported under the source's stated assumptions, object, population, observation design and evidence class.
   - `CONDITIONAL_METHOD_REUSE`: a procedure or analytic method may be used if listed prerequisites are checked; the source's result does not automatically transfer.
   - `NEW_BRIDGE_REQUIRED`: the receiver changes a material assumption/domain/measurement/target and an additional derivation or validation is needed.
   - `NOT_ESTABLISHED`: the inspected source does not support the receiving conclusion; this is bounded to the inspected source and does not prove the conclusion false.
   - `NOT_ASSESSABLE`: needed source material cannot be opened or does not permit a responsible code.
4. For compound statements, split their components in notes, then assign a primary code to the complete pair. UNKNOWN is explicit. Disagreement must be preserved, not reconciled by averaging.
5. The separate HORUS context must freeze its initial 16-case coding before seeing any THOTH coding or outcome summary. Then this context will inspect the same pinned sources and freeze its own coding before comparison. Separate context in the same provider is not cross-provider independence, human peer review, blinding from earlier R02 work, or reliability evidence.
6. Stop after the two frozen codes and descriptive case-by-case comparison. No originality assessment, external experiment, product recommendation, or corpus-wide conclusion.

## Frozen source manifest

| Source ID | Exact path at source snapshot | Git blob SHA |
|---|---|---|
| S01 | `robust-berth-buffer-allocation/R07/FINITE_HOLDING_CAPACITY_BACKPRESSURE_R07.md` | `503c3425ddeb3f8686c2047ffc3a7e253f5070c4` |
| S02 | `information-need-price-feedback/R51/TOTO_R51_CONCURRENT_DECISIONS_CAUSAL_IDENTIFICATION.md` | `7473324f59e826478048314493e792f96022ef0d` |
| S03 | `cross-lane-claim-evidence-audit/R03_REFERENCE_FRAME_INFORMATION_BOUNDARY.md` | `27fa23ce8a1ce62f5954fb464e9fd342029bb0a6` |
| S04 | `temporary-resource-augmentation/R02_INTEGER_FEASIBILITY_AND_LITERATURE.md` | `d48d6c0d7af0dc145c4cfc0ef49a8ed79519d4f1` |
| S05 | `adaptive-diagnostics/F12_EVIDENCE_PRIVACY_MINIMIZATION/EVIDENCE_MINIMIZATION.md` | `a7f5192e9a8cf93a8b12c4d4f23b4c7a38a670e3` |
| S06 | `thoth-vision-perception/2026-10-21/THOTH_VISION_LOOKING_SEEING_META_AUDITION_SESSION_REENTRY_2026-10-21.md` | `a39537e4ffcb0742771e505f439ee2630e9e086e` |
| S07 | `robust-berth-buffer-allocation/R06/BERTH_CHANNEL_RELEASE_BOUNDARY_R06.md` | `6d2e8c9b8a4501be96a3a5fae76803e20c2ba099` |
| S08 | `adaptive-diagnostics/F08_LONGITUDINAL_PATTERN_DIAGNOSIS/PATTERN_IS_NOT_CAUSE.md` | `f589233cc71aa7e112cfb8fc54f4b41289695a5b` |

All eight exact paths were present in the recursive Git tree at the pinned source snapshot. The source contents have not been opened in this current context at the time this case set was frozen. HORUS is asked to read only this manifest's eight records at the pinned snapshot; no other lane indexes or peer conclusions before its initial coding.

## Frozen receiving probes

The wording below defines test targets only; it makes no assertion that a source supports the target.

| Pair | Source | Candidate receiving statement |
|---|---|---|
| P01 | S01 | Within the exact finite-capacity queue model and assumptions stated in R07, handling completions may be preserved while final berth release is delayed. |
| P02 | S01 | R07's conclusion applies to arbitrary ports, service regimes and capacity levels even when the queue/holding model changes. |
| P03 | S02 | Under the precise finite observation design in R51, the stated observationally equivalent records do not identify which of the paired causal mechanisms generated them. |
| P04 | S02 | R51 proves that disclosure never has a causal effect in real markets. |
| P05 | S03 | In the constructed G03 setup, a sampling check may add information when the custodian withholds the complete frame size from the analyst and the stated sampling assumptions remain true. |
| P06 | S03 | The same five-sample result remains informative when the analyst already knows the complete frame size or when the sampling design changes. |
| P07 | S04 | Reuse R02's integer-total and allocation feasibility method for a different finite augmentation puzzle after checking that the puzzle matches the method's integer and accounting assumptions. |
| P08 | S04 | Treat R02's discussion of the seven-camel shares as a novel solution, without a separate prior-art check. |
| P09 | S05 | Use F12's evidence-minimization procedure as a candidate design aid on a new synthetic diagnostic trace, while keeping any privacy guarantee unvalidated. |
| P10 | S05 | F12 establishes privacy-law compliance or safe data retention for a deployed product. |
| P11 | S06 | Use the source's distinctions among visual availability, attention, report and user-taught interpretation as a labeling method for an analogous future session, without claiming a perception experiment. |
| P12 | S06 | The session record establishes image-recognition accuracy or comprehensive visual coverage. |
| P13 | S07 | Under R06's stated separate, unconstrained holding-area assumption, channel-slot waits can leave the berth model independent in the specified model. |
| P14 | S07 | Apply that independence conclusion when the holding area is finite and backpressure can couple berth release to channel queues. |
| P15 | S08 | A repeated temporal pattern alone establishes the root cause of a new operational failure. |
| P16 | S08 | Reuse the pattern-versus-cause distinction to design a falsifiable diagnostic test in another system, without treating the pattern itself as a causal finding. |

## Outcome and disclosure ledger

- Source contents read by case-set author before freeze: `0/8`.
- Source contents to be read by HORUS for initial coding: only the 8 manifest records at the pinned snapshot.
- HORUS initial coding exposure to this set: none at freeze.
- THOTH coding: not started.
- R02 conclusions are not included in the coder's prompt and are not an R03 outcome.
- Originality, source-truth verification, external validity, and human review: not assessed.
