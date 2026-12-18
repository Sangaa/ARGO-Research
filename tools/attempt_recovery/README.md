# HERMUZ attempt recovery R14–R29
Exact recovered Python experiment sources, not an operational tool release or accepted science. R14–R17: admission, uncertainty, terminal receipts. R18–R24: attempt lifecycle, revocation, authoritative receiver, generation witness and positive reconciliation. R25–R29: terminal fence, action scope, separate observation and continuity witness. All are synthetic local SQLite models with fixture keys and identifiers; no real effects, private transcripts or project artifacts.

## Replay
R14 imports R10 from Research PR #276; use its exact original blob 6398fc680d744aaf1268c5501c2fe8ff623449f5 (tools/authorization_recovery/hermuz_r10.py). Once #276 is integrated, from this directory run:
    PYTHONPATH=../authorization_recovery python -m unittest hermuz_r14 hermuz_r15 hermuz_r16 hermuz_r17 -v
    python -m unittest hermuz_r18 hermuz_r19 hermuz_r20 hermuz_r21 hermuz_r22 hermuz_r23 hermuz_r24 hermuz_r25 hermuz_r26 hermuz_r27 hermuz_r28 hermuz_r29 -v

Fresh reruns from exact recovered local originals on 2026-12-13, Python 3.13.5 / SQLite 3.46.1: 22 tests in 12.461s and 72 tests in 11.246s, both exit 0. R24 inherits R23 tests; 94 is the count of test executions, not necessarily distinct tests. Negative controls intentionally demonstrate vulnerabilities.

## Evidence
source_manifest.json pins all 16 source blobs and the evidence archive. Extract the latter with tar -xzf evidence-r10-r31.tar.gz into a fresh directory. Its 35 members comprise 33 recovered historical logs, checksum and resume notes from the R31 bundle, and two new rerun logs. Historical R16 regression is incomplete; R17 regression records a later isolated R13 race rerun with exit 0. Historical log success is not new execution. Evidence archive also preserves R10–R13 and R30–R31 historical logs, whose source files are separately deposited in #276, #281 and #274.

## Limitations and gates
No automatic retry after UNKNOWN without a trusted terminal fence; non-idempotent effects can repeat under blind retry. Authentication, live revocation and effect boundaries are simplified local models. Stale replicas and joint rollback defeat some protections. R23 may strand invalid reservations; R24 positive evidence does not establish absence, and precheck/reserve are separate. R26 action scope and R27 observation scope deficiencies preserved; R28 NO_CHANGE leaks existence; R29 full scan and two-store interruption fail closed, joint rollback remains undetected. No external trust anchor proven. R30–R31 continue the line in #274. No production guarantee, independent approval or transfer-verifier pass claimed. R01–R09 exact originals not present in recovered R31 bundle. Review and repository transfer/retraction check required before integration. SESSION-DERIVED / NON-CANONICAL / REQUIRES VALIDATION.
