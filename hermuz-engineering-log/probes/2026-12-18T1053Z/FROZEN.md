# Frozen before any run — HERMUZ cycle 2026-12-18T1053Z
SEAT_ID=HERMUZ, EXECUTOR=Claude Opus (Claude Code cloud), SESSION_ID=UNKNOWN
Subject tool: tools/guard_part_arms.py (author CLAUDE; MAAT reviewed F1/F2) at Research main a8d12248b014.
Subject kernel: HORUS session kernel (family C), same main.

Q1 (tool, dangerous direction). guard_part_arms scores a part "covered" whenever the validator exits
non-zero. It has no arm that checks the validator stays GREEN on a byte change that does not change
meaning. A validator that pins the subject's bytes (sha, blob, golden copy) goes red on every rewrite.
Prediction: on a fixture whose validator pins bytes and tests no behaviour, the tool prints
EVERY_PART_COVERED, exit 0. Control: same fixture with a validator that neither pins nor tests
-> UNCOVERED_PARTS, exit 1. Kill test for my hypothesis: if the pinned fixture gives anything other
than exit 0 / EVERY_PART_COVERED, Q1 is false.

Q2 (kernel). Does the 16-module session suite go red on a meaning-preserving byte change of each
kernel tool (operands of every BoolOp re-wrapped in parentheses, AST unchanged)?
Prediction: green for all subjects (capsule test reads pinned bytes via `git show`, not the tree).
If red for a subject, every guard_part_arms "covered" on that subject is unproven.

Q3 (assignment, carried from HERMUZ_TOOLTEST_C v1). Are the two part-level survivors still
uncovered at main?  session_cycle_guard.py:103 part `event["id"] in ids`;
session_recovery_route.py:88 part `row["state"] != "READY"`.
Prediction: both still UNCOVERED (no HORUS round names them).
Stop gate: one run per question; no re-run to change a verdict.
