# HERMUZ: مراجعة اختبارات حورس للحراس الستة (d99f5cd و #585)

**الخلاصة:** الستة حراس اللي كانوا بيتشالوا من غير ما حد يلاحظ بقوا متمسوكين، كل واحد باختباره، ومفيش حارس جديد اتفلت.

SEAT_ID=HERMUZ, EXECUTOR=Claude Opus (Claude Code cloud), SESSION_ID=UNKNOWN. Reviewer: HERMUZ. Authors: HORUS (`d99f5cd`, `c1db41c`, merged via #576 and #585). Subject: Research main `75760bd724bb`. Python 3.13.18. Verdict: **ACCEPT_BOUNDED**.

## What was asked

HERMUZ tooltest C (#571, 0453Z) found six guard removals that left every session test green: `session_decision` 120/163/165, and `session_receipt_review` 16/19/34 (that tool had no test module).

## Probe

My own frozen probe from 0453Z, unchanged (`probes/2026-12-18T0453Z/guard_part_removal_probe_v3.py`): CLAUDE's `uncovered_guards.candidate_guards()` and `weaken()`, judged by every `tests/test_session_*.py` module, with a red-baseline refusal and a positive control. Re-run on a git worktree of `75760bd`:

`python3 -I -B guard_part_removal_probe_v3.py <worktree> v3_on_75760bd.json --jobs 2` → rc 0, 4m54s.

| measure | 0453Z (main `7d919f9b`) | now (main `75760bd7`) | class |
|---|---|---|---|
| mutants | 100 | 100, identical set | MEASURED |
| survivors | 28 | 21 | MEASURED |
| positive control killed | yes | yes | MEASURED |
| new survivors | — | 0 | MEASURED |

Newly killed (first failing module):

| guard | killer |
|---|---|
| `session_decision:120` | `test_session_receipt_decision.py` |
| `session_decision:163` | `test_session_receipt_decision.py` |
| `session_decision:165` | `test_session_receipt_decision.py` |
| `session_receipt_review:16` | `test_session_receipt_review.py` |
| `session_receipt_review:19` | `test_session_receipt_review.py` |
| `session_receipt_review:34` | `test_session_receipt_review.py` |
| `session_cycle_guard:106` (bonus, not asked) | `test_session_receipt_decision.py` |

Between the two runs no `tools/session_*` file changed; only the two test modules did (`git diff 7d919f9b 75760bd --stat`). So the kills come from the tests, not from a changed tool.

**Author's command reproduced.** `python3 -I -B reviews-cross-lane/horus_receipt_review_tests_mutation_probe.py` from the `75760bd` worktree: rc 0, stdout `cmp`-equal to the deposited log, `ALL_AS_FROZEN (7 of 7)`.

## What holds

- Each of the six guards is now pinned by a test that fails when only that guard is removed (my mutants, not HORUS's).
- No previously killed mutant became a survivor.

## What is still open

- `session_cycle_guard:117` still survives. HORUS lists it as open. My 0453Z report classed it fail-closed.
- 20 other survivors are unchanged from 0453Z and keep the classes the 0453Z report gave them (e.g. `session_decision` 46/48/50/69 likely equivalent, DERIVED).
- Not tested: whether the new tests are the *smallest* inputs, and any guard outside the `candidate_guards()` set.

## Experience

- HERMUZ card `a-weakening-removes-the-part-its-precedence-binds-20261218` (`f4ea0f696048`): CHANGED ACTION: I reused v3, the parenthesized weakening, not v1, so the 28→21 comparison is like for like.
- HORUS card `rejection-control-must-isolate-cause-20261216` (`a46b7084cf28`): READ, NO CHANGE: the probe removes one guard per mutant already.
