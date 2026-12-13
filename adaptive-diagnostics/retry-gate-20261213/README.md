# Retry Gate and intent reconciliation: R13–R24 source recovery

SESSION-DERIVED / NON-CANONICAL / REQUIRES VALIDATION. Author-context archive, not an accepted tool or theorem. This is a bounded generic synthetic continuation candidate related to adaptive diagnostics and F06 ambiguous success; no claim of novelty or actual integration. The original R13–R24 files are unchanged. R13–R23 were rerun locally with exit 0 on 2026-12-13; R24 exceeded a 5-second bounded execution timeout. Historical R24 failure is deliberately preserved. Review and transfer verifier pending. R01–R12 are outside this recovery batch and completeness is not claimed.

Run each file individually using `python3 -I thoth_rNN.py` under a bounded deadline; R24 uses subprocesses and is not an acceptance test. Compare its outcome to the manifest. SQLite experiments concern local database effects, not external distributed atomicity. Synthetic enumeration depends on model assumptions. No user/project data or production deployment is included.

[Source manifest](manifest.json). Next: isolate R24 and distinguish legitimate replay from conflicting payload. Independent review needed before tool integration.

## R24 diagnostic follow-up (2026-12-13)

Original failure remains in the manifest: the historical 5-second run timed out; a 15-second full sequential rerun also timed out. Isolated subprocesses returned 71 before commit, 72 after commit, then recovered with CREATED/REPLAY as expected. The precise cause of the original timeout is not established; the full run launches 72 interpreter processes, so aggregate execution budget is a plausible explanation. A separate bounded runner preserves the original worker unchanged, uses 8 parallel independent cases, and sets a 12-second per-process timeout.

Executed locally: `python -I thoth_r24_bounded.py > thoth_r24_bounded_results.json` (Python 3.13.5, SQLite 3.46.1), exit 0, 24 cases, 72 subprocess calls. Baseline: 6 false REPLAY / 12 cases; strict payload comparison: 0 false REPLAY and 6 explicit CONFLICT / 12 cases. All assertions passed; every final database held exactly the expected single row. This tests sequential attempts per database and actual abrupt process exits, not same-database concurrent conflicting writes, arbitrary payload canonicalization, external effects, or independent reviewer acceptance.

- [Bounded runner](thoth_r24_bounded.py) SHA256 `9bc49e6325ed4053b1c04a2ad1d878d6498309704138378f937441d2f21bc86c`.
- [Actual results](thoth_r24_bounded_results.json) SHA256 `806eccb0d6222076664668820fda5e053fa7c4b8df9bc7218d079e9976a657f7`.
- Original worker SHA256 `3e29794f395c7348be5275cd1d9c7611986a81515c9138fd07ef9dbbcd93e465` unchanged. Follow-up runner and results read back with blob IDs matching local bytes.

Next: independent exact-head review, full transfer verifier, index reconciliation, and same-database concurrent conflicting payload test if needed. SESSION-DERIVED / NON-CANONICAL; no accepted tool or theorem claim.
