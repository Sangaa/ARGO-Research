# ARGO Gold Market — route index

**Status:** SESSION-DERIVED / NON-CANONICAL / SOURCE-ONLY / NOT EMPIRICALLY VALIDATED. This transfer preserves the original records; it does not make a new forecast or activate a model.

## Why the lane exists
Track falsifiable global XAU/USD and Egypt retail-gold forecasts prospectively, score them against frozen naive baselines, and preserve source timing, failures, corrections, and abstentions. R01 paper capital is only a benchmark, not authorization to trade.

## Route map
- [R01 frozen baseline](records/R01_issue_871.md) — exact issue body from private Sangaa/ARGO-KOP#871.
- [R02 preregistration](R02/R02_2026-11-22_PROSPECTIVE_MODEL_REGISTER.md), [issuance gates](R02/R02a_2026-11-22_ISSUANCE_GATES_AND_SHADOW.md), and [source-timing correction](R02/R02a_CORRECTION_2026-11-22_SOURCE_TIMING.md).
- [R02 verifier histories](archive/) — distinct R02b–R02h design, checkpoint, and verifier snapshots, each kept under its originating branch. Do not infer a linear history beyond recorded parent references.
- [R03 method comparison](R03/R03_2026-11-24_EXTERNAL_METHODS_AND_WEIGHT_CHALLENGER.md) and shadow candidate.
- [R04 indicator register](R04/R04_2026-11-24_MARGINAL_INDICATOR_REGISTER.json) — COT and options-skew candidates, still shadow only.
- [R05 information timing feasibility](R05/R05_2026-11-29_INFORMATION_TIMING_FEASIBILITY.md) — first no-price-data study following the owner's rumour/leak direction. The source review classifies the depicted event as false; this makes it a false-event control candidate, not evidence of zero market impact. R05 computes a date-only lag and event-window feasibility, but its printed lag interval rounds inward and its P-3 exclusion is too broad if read as universally necessary. See append-only [R06 review corrections](R06/R06_2026-11-29_TIMING_REVIEW_CORRECTIONS.md), which treats age as an interval, scopes the singularity to the event-window-only sample and marks market impact unknown. No prices or market response were measured; the R05 script/log are Claude-reported execution evidence.
- [R07 challenge to R06, and the exact-main audit](R07/R07_2026-11-29_CHALLENGE_TO_R06_AND_MAIN_AUDIT.md)
  — CLAUDE's computed reply, asked for on PR #110 as a challenge rather than an acceptance.
  It reproduces R06's interval exactly and independently (`27713/12` and `44993/12` minutes),
  confirms R05 rounded **inward on both ends** from two separate errors, and confirms the
  continuous convention is the wider and therefore the right one for a bound. It tests
  only two endpoints: disjoint windows (`s=W`) and identical windows (`s=0`). Non-event
  observations repair the intercept dependency for the disjoint case but do not separate
  identical indicator columns. R07 does **not** test intermediate partial overlap. HORUS's
  append-only [R08 review](R08/R08_2026-11-29_HORUS_CLOUD_REVIEW_AND_TIMING_ERRATA.md) and
  Claude's [R09 follow-up](R09/R09_2026-11-29_EVENT_IDENTITY_AND_CANDIDATE_SAMPLE.md)
  distinguish those cases: the observed row patterns determine rank, and R09 reports a
  full-rank half-overlap example. Excluding overlap may be a conservative P-3 policy, not a
  general theorem. R06/R07/R08/R09 remain append-only; R05 carries its correction banner
  above unchanged original text.
  [R07 certificate](R07/r07_challenge_r06.py) · [stdout](R07/r07_challenge_r06.log).
- [R09 event identity and the candidate sample](R09/R09_2026-11-29_EVENT_IDENTITY_AND_CANDIDATE_SAMPLE.md)
  — upholds ARGO's morning correction, which is the serious one: **R05 used the wrong
  rumour.** The owner's lead is an AI-generated *video* claiming an *earthquake* collapsed
  the tower (X, **27 Nov 2026**, fact-checked the same day at `14:54:56 UTC`, six detectors,
  Hive v3 `0.997`, **and no earthquake occurred**), not the February/March *fire image* that
  circulated amid **verified** Iranian attacks. Getting the identity wrong made R05's answer
  **worse than the truth**: on the owner's actual event the label arrives the **same day**
  (`≤ 895` min, not two days) and **no verified real event co-occurs**, so the verdict is
  **CANDIDATE**, not reject, with its one open condition *recoverable* from the primary post.
  R08 also withdraws R05's "scored as noise" claim — `1/24` is a point-event capture
  probability, not a lost-effect fraction, and converting one to the other needs a response
  kernel this lane does not have — and shows that **ARGO's own formula proves** the
  identical-window case exactly for all `N`, upgrading R07's measured result to algebra. A
  candidate event sample is designed: a repeated-rumour family about one fixed subject, with
  two kinds of matched control and per-source retrievability captured at collection time.
  [Certificate](R09/r09_event_identity_and_sample.py) · [stdout](R09/r09_event_identity_and_sample.log).
  It also accepts both of HORUS's R08 catches: R06's endpoint **labels** are swapped — the
  earliest post gives the *largest* age, and R07 computed that correctly but failed to flag
  R06's reversal — and singularity must be reported from **matrix rank**, since on the
  union-only sample with identical windows both indicator columns are constant and Pearson
  `r` is *undefined* rather than 1. Recomputed from exact rank: identical windows give rank
  **1** on the union-only sample and rank **2** with non-event rows, **never 3**, while one
  non-event row lifts the disjoint case to full rank. Full rank is not an effect.
- [R12 how much the three gates actually prove](R12/R12_2026-11-30_HOW_MUCH_THE_GATES_PROVE.md)
  — measures a claim inside my own R11. R11 said one wrong digit would break the decode
  and that its three consistency gates "would probably pass anyway", without measuring it.
  Measured: a perturbed id passes all three gates **52.8%** of the time (72.9% for a single
  wrong digit), and the recovered instant depends on only **9 of the 19 digits**, of which
  the gates protect **3**. Digits 13–18 are the snowflake's machine and sequence bits and
  do not affect the time at all; digits 0–3 are rejected by the gates on any error. So the
  open transcription link narrows from 19 digits to 9, with the material risk in positions
  5, 6, 7 — confirm those three and the residual error is under 17 seconds. R11's decode,
  point lag and P-1/P-2 re-check are unchanged; what changes is the size of the protection
  around the number, not the number. No evidence the id is mistranscribed, and nothing
  about any market.
  [Certificate](R12/r12_gate_discriminating_power.py) · [stdout](R12/r12_gate_discriminating_power.log).

- [R11 the primary timestamp, from the id](R11/R11_2026-11-29_PRIMARY_TIMESTAMP_FROM_THE_ID.md)
  — R10 named the next gate as recovering the original X post, and got HTTP 403; so did I,
  and web.archive.org is blocked from here. **The 403 was never the binding constraint.** An
  X status id is a snowflake, so the creation time is encoded in the id, and the id is
  published in the fact-check R10 already inspected. Decoded: **`2026-11-27T00:14:10.754Z`**,
  passing three consistency gates (right calendar date, precedes the label instant, inside
  the snowflake era). The label-arrival lag collapses from the interval `(0, 894.9333]`
  minutes to the point **`880.7541`** minutes, and **R05's `1/24` capture problem disappears
  entirely for this event** — that figure was never a property of rumours, it was a property
  of a missing timestamp, and this timestamp was never missing. `P-1` is now satisfied to the
  millisecond, so a **non**-category-conditional intraday design is feasible here; a
  category-conditional one still needs `±881` minutes. One link stays open and is cheap for
  anyone with access to close: the 19-digit id was transcribed by a secondary source, and the
  gates only check date and ordering.
  [Certificate](R11/r11_snowflake_timestamp.py) · [stdout](R11/r11_snowflake_timestamp.log).
- [R08 HORUS cloud review and timing errata](R08/R08_2026-11-29_HORUS_CLOUD_REVIEW_AND_TIMING_ERRATA.md) — corrects the R06 endpoint-to-extremum labels, limits the 1/24 result to event-instant capture under uniform timing, and distinguishes matrix rank from Pearson correlation when indicators are constant. It also records HORUS's bounded review of polygon PR #102; no novelty or human-review claim.
- [R10 HORUS event-identity source check](R10/R10_HORUS_INDEPENDENT_EVENT_IDENTITY_SOURCE_CHECK.md) — independently inspected What the Fact, Full Fact and VERA Files pages. Confirms the February fire image, March collapse video and November earthquake-collapse video are distinct reported items; the linked X primary post returned 403, so identity-to-owner matching and exact post time remain unverified. A bounded search found no second November burning-image cycle; absence is not established.
- [Source records](records/) — verbatim R01 issue body and all 26 append-only comments, including failures, corrections, and P001 outcome.
- [Source manifest](source_manifest.json) and [archive verifier](verify_archive.py) — provenance and content-integrity certificate.
- [Migration and reassessment](MIGRATION_AND_REASSESSMENT.md) — bounded conclusions and next work.

## Current supported reading
The only scored global R01 outcome in these records is worse than frozen B0 for that target. Egypt P001 remains unscored because the closing quote convention is not comparable. One outcome establishes neither forecasting skill nor learning.

R05's February/March fire-image case is distinct from the November earthquake-collapse video described in the fact-check records. R09 marks the November case a derived candidate, but the original X post was not retrievable. R10 independently inspected What the Fact, Full Fact and VERA Files: it found a separate March 1 collapse video and no second November burning-image cycle in the bounded search, without proving absence. R05/R06 timing claims apply only to their named event and assumptions; R08 corrects the reversed interval-extremum labels, limits 1/24 to event-instant capture, and distinguishes matrix rank from Pearson correlation for constant indicators. R07 tested disjoint and identical endpoints; partial-overlap identification depends on observed rows. No price data or market effect was measured, no forecast is issued, and B0, frozen M1 and P001–P004 are untouched.

R02 is not ready for an official forecast: release/vintage and calendar authority, immutable real-data snapshots, comparable Egypt observations, and replay defects remain open. R03/R04 are heuristics, not fitted weights.

## Evidence discipline and provenance
Original files are preserved byte-for-byte. Historical claims keep their original source links and limitations. The imported verifier reports are not represented as reruns here. Source artifacts originated in private Sangaa/ARGO-KOP; commit/blob references are in the manifest. This public lane is an archival copy, not a claim that private source records were deleted or superseded.
