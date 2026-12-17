# Continuity recovery — HERMUZ R30/R31
Research archive, not production or canonical knowledge. Original source files recovered from the R31 conversation bundle; exact Git blobs verified after upload. Synthetic local SQLite experiments only.
## Reproduce
On POSIX with Python 3 (standard library only):
```sh
cd tools/continuity_recovery
python -m unittest hermuz_r30 hermuz_r31 -v
```
## Manifest
- hermuz_r30.py — SHA256 288ce41567ba36477e642a93d337757ab971ec6da8b537de80d1b69beff4d1dc
- hermuz_r31.py — SHA256 42aea67c2e72e442b12bb67cec31227f439630199faf1ec37fbbfd5b90cbf8a2
- R31 depends on R30. Tests embedded in both originals.
## Local rerun 2026-12-13
11 tests, 4.934 seconds, OK. R30: concurrent, crash, double rollback negative, old-row tamper negative, rollback. R31: concurrent, intent crash, log crash, new request not consumed, old tamper, unwitnessed suffix. Negative controls demonstrate vulnerabilities, not protection. No external effects.
## Limits and continuation
R30 fast tip check misses older row changes; both-store rollback defeats the witness. R31 full scan plus durable intent supports local recovery with cooperative POSIX writers, not distributed atomicity or protection against both-store rollback. Request IDs and crash after final commit before response remain open. No production or independent validation claimed. R01–R29 not covered by this deposit; original historical logs outside this batch. Independent exact-head review and repository checks pending. SESSION-DERIVED / NON-CANONICAL / REQUIRES VALIDATION.
