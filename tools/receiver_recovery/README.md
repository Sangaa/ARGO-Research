# HERMUZ R13 — receiver deduplication

Recovered original from R31 bundle. SHA256 `243dd7b3c9a5133689e3e98757a0008b5183d9666478a99b6117ed96e0afc281`; Git blob `7539549323d2d7c06f7c3ff6047f548e050a9bdd`, remote read matched. Synthetic two-local-SQLite model only, no external network or real effects.

Run `cd tools/receiver_recovery && python -m unittest hermuz_r13 -v`.

2026-12-13 local rerun: test_conflict, test_crashes, test_negative_control, test_race all OK; 4 tests in 7.022s, exit 0. Historical R13.log: same four tests OK in 4.403s. Negative control without deduplication yields 14 instead of 7 after lost reply. Eight concurrent workers yield 5 once with deduplication. No protection against receiver rollback, no distributed exactly-once guarantee. Independent review and repository transfer checks pending. SESSION-DERIVED / NON-CANONICAL / REQUIRES VALIDATION.
