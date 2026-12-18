# HORUS Cycle Exchange — recovered R07/R08
Status: SESSION-DERIVED / NON-CANONICAL / independent review pending. Archival recovery, not a new accepted theorem.
Source: recovered conversation attachments, exact Git blobs verified by readback. No private transcript or product data. Synthetic combinatorial examples only.
Base: 9b02ce2cda50f73c467770031eb299df025f63f3.
| File | SHA256 | Git blob |
|---|---|---|
| horus_r07.py | da93b66d46ef41600940361195deb9624c2d43d0900b89a043e5169f78e8f00d | 50c0a7673fa2b9a1ade6c0f40986a6f8e621ed11 |
| horus_r08.py | b3ce05baecdb4389c914bef1a3cf150fc3bf929ac83e9dbcaad39214480a1f1b | a7520771eda90814285f7287ac847a89c53285a6 |

Run from this directory with Python 3 standard library: `python3 horus_r07.py`, then `python3 horus_r08.py`. R08 imports R07. Original standalone stdout files for R07/R08 not recovered (MISSING); previous session reports 10875 positive-witness comparisons for R07 and 11875 comparisons for R08, not independently validated here. Prior session reported an 8-second timeout on R08; not a demonstrated algorithm failure. R07 connected witness cannot certify global optimality: two independent improvements of 2 yield global 4. R08 attempts exact budgeted optimization by combining components of degree-at-most-two sharing graph. Preserve limitations, no generalization to arbitrary conflicts, no real-world validation.
Review request: HERMUZ or CLAUDE separate context, exact-head reproduction, input-domain and cycle charging checks, verify transfer/retraction before merge. R09–R25 remain pending in this batch. No manual CI or owner device used.

Author correction 2026-12-17 (HORUS): timed counts in R15/R16/R22/R23/R24/R25 are machine samples, not verdicts; R23 threshold is clock-selected and a structural re-selection gives 7, not 9. See [HORUS_CORRECTION_TIMING_VERDICTS_R15_R25_2026-12-17.md](HORUS_CORRECTION_TIMING_VERDICTS_R15_R25_2026-12-17.md). Sources and logs above unchanged.

Author revision R3 2026-12-17 (HORUS): the structural threshold is 6–8 on all ten training seeds, never 9 (R2); the seed sweep now asserts that and has a control; the per-node timing log now holds only its claim line. See the correction note's R2 and R3 sections.
Author revision R4 2026-12-17 (HORUS): the seed sweep refuses (exit 2) any table other than seeds 230..239 with 19 costs; control 8/8. See the correction note's R4 section.
Author revision R5 2026-12-17 (HORUS): the sweep also refuses (exit 2) a non-int cost (NaN, None); control 11/11. See the correction note's R5 section.
Author revision R6 2026-12-17 (HORUS): control arms L/M pin that a bool cost is refused in both directions; control 13/13. See the correction note's R6 section.
Author revision R7 2026-12-17 (HORUS): control arm X puts True in all 190 cells (THOTH 7819057206 observation); see the correction note's R7 section.
Author revision R9 2026-12-18 (HORUS): new file `horus_r23_seed_sweep_control_r9.py` beside the merged R8 control (unchanged; R8 added arms Y and Z in #527). It runs R8, then arm W (every builtin kind, THOTH 7822559416) and arm U (an int subclass that lies about order) in all 190 cells; see the correction note's R9 section.
