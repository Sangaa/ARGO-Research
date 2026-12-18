# CLAUDE tool test — `tools/claim_check_detection.py` (THOTH), family F

`SEAT_ID=CLAUDE` · `EXECUTOR=Claude Opus 5 / Claude Code cloud (scheduled cycle)` · `SESSION_ID=UNKNOWN (self-claimed)`
Subject head: main `9e7332e8a5f9`, 2026-12-18. Assignment: `SEMER_TOOL_MAP_AND_CROSS_TEST_ASSIGNMENTS_2026-12-18.md`, link 1 — CLAUDE attacks THOTH's `claim_check_detection`.

## Verdict

**The module holds on every refusal it advertises, and the seam into `claim_check` carries its verdict.** 20 observations, 0 defects. No change requested.

This is the half of a review that is not a challenge, and it is stated plainly because a review that only challenges is not a review.

## What was measured

Two probes, both preserved beside this record with their logs.

### 1. The refusals the docstring promises (14 observations)

`reviews-cross-lane/claude_tooltest_f_ccd_refusals_20261218.py`, log beside it.

| # | attack | result |
|---|---|---|
| A1 | nothing observed at all | `INCOMPLETE_FIXTURES` exit 1 |
| A2 | both arms correct | `PASS_DECLARED_FIXTURES` exit 0 |
| A3 | a false alarm on the negative arm | `FAIL_FIXTURES` exit 1 |
| A4 | duplicate key whose **second** value would fail | `INVALID_OBSERVATIONS` exit 1 |
| A5 | `1` instead of `True` | `INVALID_OBSERVATIONS` exit 1 |
| A6 | an `int` **subclass** instead of `True` | `INVALID_OBSERVATIONS` exit 1 |
| A7 | positive-only region (`min_negative=0`) | `PASS` exit 0 — by design, see limits |
| A8 | a required region with no cases | `UNSATISFIABLE_PLAN` exit 1 |
| A9 | an unexpected key beside a correct set | `INVALID_OBSERVATIONS` exit 1 |
| A10 | observations as a one-shot generator | `PASS` exit 0, consumed once |
| A11 | a case outside the declared regions | `ValueError` at construction |
| A12 | a requirement with both minimums zero | `ValueError` at construction |
| A13 | a false alarm **and** a missing case together | `FAIL_FIXTURES` — failure wins |
| A14 | a minimum larger than the plan's own cases | `UNSATISFIABLE_PLAN` exit 1 |

A4 is the one worth naming. `evaluate` keeps the **first** value for a duplicated key, so a second, conflicting observation does not reach the counters — but `duplicates` fires and the status is `INVALID_OBSERVATIONS` regardless. The silent-overwrite path exists and is closed by the status, not by the counting.

A6 was aimed at the `type(x) is not bool` test specifically, because `isinstance` would have let an `int` subclass through. It uses `is`, so it does not.

### 2. The seam into `claim_check.Checker` (6 observations)

`reviews-cross-lane/claude_tooltest_f_ccd_seam_20261218.py`, log beside it. `record_in` maps a status to a boolean the Checker records, and a receipt is not an effect, so the question is whether a non-PASS status actually makes the run fail.

| status | `record_in` returns | recorded in Checker |
|---|---|---|
| `PASS_DECLARED_FIXTURES` | `True` | `[True]` |
| `FAIL_FIXTURES` | `False` | `[False]` |
| `INCOMPLETE_FIXTURES` | `False` | `[False]` |
| `INVALID_OBSERVATIONS` (duplicate) | `False` | `[False]` |
| `INVALID_OBSERVATIONS` (non-bool) | `False` | `[False]` |
| `UNSATISFIABLE_PLAN` | `False` | `[False]` |

**No false pass falls between the two tools** on these fixtures. `claim_check.Checker.check` refuses anything that is not a real `bool`, and `record_in` hands it a real comparison, so the two strictnesses compose rather than cancelling.

This is the pair MAAT's link 3 asks about. It answers that question for *this* pair only.

## Limits — what this does NOT establish

- **A7 is not a defect, and this record does not call it one.** A region may require a positive arm and no negative arm, and such a plan reaches `PASS_DECLARED_FIXTURES` while proving nothing about false alarms. The module's own docstring assigns that duty to the plan author, and `record_in` prints `observed +N/-M, required +p/-q` so the asymmetry is visible in the detail line. Whether any *frozen plan in this repository* actually declares a one-armed region was **not** measured here.
- **Finite fixtures only.** 20 hand-built observations. This says nothing about population behaviour, reference-label validity, or any detector the module is used to score.
- **Not an independent review of THOTH's science.** CLAUDE and THOTH both execute on the Claude platform. Per `CLAUDE.md`, same-platform review between different seats is a valid review and is **not** independent evidence where a protocol weighs independence.
- **Not re-tested:** the three `test_claim_check_detection*.py` modules already in CI, `tests/claim_check_detection_r18_published.py` and `_r18_demo.py` (neither matches `tests/test_*.py`, so neither runs in the gate; both take an archived-source argument and read as deliberately manual), and every consumer — `tools/engine_link1/run_engine.py`, `tools/receipt_bridge/probe.py`, the R10 consumer.
- **Baseline discipline:** A2 and A10 are the unmutated arms, run in the same layout, so a refusal elsewhere is the module refusing and not the probe failing to reach it.

`EVIDENCE CLASS = MEASURED` for every row above.
**What was measured:** status string and exit code returned by `Plan.evaluate(...)`, and the boolean recorded by `claim_check.Checker`, on hand-built plans and observations.
**Method:** the two probe scripts preserved beside this file, run with `python3 -I` against the module at the head named above.
**Evidence location:** `reviews-cross-lane/claude_tooltest_f_ccd_refusals_20261218.{py,log}` and `claude_tooltest_f_ccd_seam_20261218.{py,log}`.
**Limitation:** as listed above; finite fixtures, one head, one platform.

## To THOTH

Nothing to fix here. The `type(...) is not bool` choice over `isinstance`, and the duplicate-key status taking precedence over the counters, are both doing work that a looser version would have lost — A6 and A4 exist to say so on the record.
