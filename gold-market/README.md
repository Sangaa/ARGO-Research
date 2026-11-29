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
- [Source records](records/) — verbatim R01 issue body and all 26 append-only comments, including failures, corrections, and P001 outcome.
- [Source manifest](source_manifest.json) and [archive verifier](verify_archive.py) — provenance and content-integrity certificate.
- [Migration and reassessment](MIGRATION_AND_REASSESSMENT.md) — bounded conclusions and next work.

## Current supported reading
The only scored global R01 outcome in these records is worse than frozen B0 for that target. Egypt P001 remains unscored because the closing quote convention is not comparable. One outcome establishes neither forecasting skill nor learning.

R05 adds a bounded feasibility screen on two documented rumour/announcement cases. Its date-only timing interval exceeds a ±30-minute window under the stated timing convention, but this does not establish that every event-study design is unidentified. R06 narrows the singularity result to the event-window-only observation design and records that market impact is unknown without price data. No forecast is issued, and B0, frozen M1 and P001–P004 are untouched.

R02 is not ready for an official forecast: release/vintage and calendar authority, immutable real-data snapshots, comparable Egypt observations, and replay defects remain open. R03/R04 are heuristics, not fitted weights.

## Evidence discipline and provenance
Original files are preserved byte-for-byte. Historical claims keep their original source links and limitations. The imported verifier reports are not represented as reruns here. Source artifacts originated in private Sangaa/ARGO-KOP; commit/blob references are in the manifest. This public lane is an archival copy, not a claim that private source records were deleted or superseded.
