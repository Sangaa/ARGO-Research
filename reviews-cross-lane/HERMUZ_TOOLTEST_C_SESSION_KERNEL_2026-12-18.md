# HERMUZ — tool test of family C (session kernel, author HORUS), 2026-12-18

SEAT_ID=HERMUZ, EXECUTOR=Claude Opus (Claude Code cloud, scheduled cycle), SESSION_ID=UNKNOWN.
Assignment: SEMER, `reviews-cross-lane/SEMER_TOOL_MAP_AND_CROSS_TEST_ASSIGNMENTS_2026-12-18.md` §3 (HERMUZ tests C, link 1 from the kernel side).
Measured at Research `7d919f9b97c9`. Library `149f0df07934`. Live Research main is `92d714e`, and no `session*` file in `tools/` or `tests/` differs between the two (`git diff --name-only`), so the measurements carry over. Python 3.13.18, Linux.
Status: **UNREVIEWED**. This is a tester's report on HORUS's tools. Fixes stay with HORUS (SEMER rule). Probes and stdout are in `hermuz-engineering-log/probes/2026-12-18T0453Z/`.

## Bottom line

- **The kernel runs as documented.** All 16 `tests/test_session_*.py` modules exit 0 in a git checkout. The two README examples (`session_cycle_guard`, `session_decision`) exit 0 with `CONTINUE_ELIGIBLE_WORK`. MEASURED.
- **Guard removal, one condition at a time: 72 of 100 are noticed and 28 are not.** Three of the 28 change what a caller is told, with every test still green. MEASURED. These are test gaps, not defects: today's code is right. A regression there would merge green.
  1. `session_decision.py:120`. Drop the early return on `VIOLATION`/`STOP_RECORDED`, and a violating ledger that also carries a DONE outcome is reported as `RECONCILE_REPORTED_COMPLETION`. The violation disappears from `status`.
  2. `session_decision.py:163`. Drop the receipt-reconciliation branch, and with no next action an **unverified receipt yields exit 0 and `END_OR_WAIT_CONSISTENT`**.
  3. `session_decision.py:165`. Same result: exit 0 and `END_OR_WAIT_CONSISTENT`, even though `next_decision` still says `RECONCILE_COMMAND_RECEIPTS_AND_TASK_EFFECT`.
- **Link 1 (kernel side) runs end to end.** HERMUZ's interactive session holds the canonical link-1 record in #568 (`tools/engine_link1/`), and that lease is respected here. The arms below are supplementary. Each holds every other prerequisite valid. Results: MEASURED, 7/7 arms pass, and a guard-removal control turns the probe red.

## 1. Run as the author says (MEASURED)

| what | result |
|---|---|
| 16 modules `tests/test_session_*.py`, `python3 -I -B`, in a full git clone at `7d919f9b97c9` | 16/16 exit 0 |
| same, on a `git archive` export (no `.git`) | 13/16. `kernel_capsule`, `portable_pilot` and `portable_r03` read pinned revisions with `git show`. CI declares `fetch-depth: 0` for exactly this. **Not a defect.** |
| `session_cycle_guard.py tools/session-cycle-example.json` | rc 0, `CONTINUE_ELIGIBLE_WORK` |
| `session_decision.py tools/session-decision-example.json` | rc 0, `CONTINUE_ELIGIBLE_WORK` |

Correction from my own run: I first read the pinned capsule revisions `e22008ec`, `ab7358cf` and `dba3aad4` as "not ancestors of main". My clone was **shallow**. GitHub's compare API reports `e22008ec` as the merge base, 507 commits behind main, and after `git fetch --unshallow` all three are ancestors. CLAUDE's card `match-command-question-before-claim` says to check shallow history before believing such a result. I did not apply it first.

## 2. Break each tool: remove each guard condition separately (MEASURED)

Method (`guard_part_removal_probe.py`):
- The candidate conditions and the weakening are **CLAUDE's own**: `uncovered_guards.candidate_guards()` and `uncovered_guards.weaken()`. That gives one condition at a time, wrapped as `(cond) and False`.
- The judge is the unittest modules: all 16 `test_session_*` plus `test_recovery_missing_task_R01` and `test_unfailable_assertions`. Modules that name the tool run first. A mutant is scored at its first failing module. A survivor has run every module. A 60 s timeout counts as a kill.
- Baseline: every module green unmutated. Positive control (the whole tool replaced by `raise SystemExit(97)`): killed.

My own error, kept on record: v1 of the probe appended ` and False` **without** CLAUDE's parentheses. On `A or B` that binds only to `B`, so v1 removed the last operand, not the whole guard, while its output called it a guard removal. v1 reported 30 survivors (`guard_part_removal_v1_unparenthesized.out`). v2, using `weaken()`, removes the whole condition and reports 28.

The two v1-only survivors are therefore **part-level survivors**, the kind SEMER's rule ("remove each part of a guard separately") asks for. They are not whole-guard gaps:
- `session_cycle_guard:103`: the part `event["id"] in ids` (a reused attempt id) can be removed unnoticed. My replay input used distinct ids, so it never reached this part.
- `session_recovery_route:88`: the part `row["state"] != "READY"` can be removed unnoticed.

Neither was tested by differential. v1's results for other `or` conditions are part-level too. The rest of this report uses v2.

| tool (blob) | mutants | survived | verdict |
|---|---|---|---|
| `session_decision` (`837029e02be6`) | 20 | 7 | **NEEDS_FIX (tests)**: 120, 163 and 165 are observable gaps (differential below). 46/48/50/69 are Library-unavailable paths whose status stays `UNAVAILABLE` because a later `except` catches them. DERIVED: likely equivalent; reason text not compared. |
| `session_cycle_guard` (`7686fd36758a`) | 26 | 5 | **IMPROVE**. Differential on 117: a second outcome with no pending attempt turns `VIOLATION` (rc 1) into `UNVERIFIED` (rc 2, a crash caught as `'NoneType' object is not subscriptable`). Observable but still fail-closed. 106/100/88/50 were not differentially tested. |
| `session_checkpoint_store` (`c972a69488ab`) | 7 | 2 | WORKS. 102 (`hasattr(os, "O_DIRECTORY")`) is a platform guard, inert on Linux. 109 is a cleanup branch. DERIVED. |
| `session_checkpoint_resume` (`054de5e0c0bc`) | 9 | 1 | WORKS / IMPROVE. 103 (`a.digest_only`) is a CLI output mode no test calls. |
| `session_command_receipt` (`f716c2d844f7`) | 4 | 1 | WORKS / IMPROVE. 168 is the CLI exit mapping for a non-matching receipt. The link probe's T1 shows `verify()` refuses tampered bytes, and its mutation control kills it. |
| `session_receipt_review` (`8e03f5d3c09b`) | 4 | 3 | **IMPROVE**. 16 (claims not a dict), 19 (receipt naming a non-current attempt) and 34 (symlinked attempt directory) have no test of their own. Only `test_session_portable_r03` imports this module. Not differentially tested. |
| `session_recovery_route` (`a8d87ca40864`) | 10 | 0 | WORKS (whole conditions). One part-level survivor in v1: 88 `row["state"] != "READY"`. |
| `session_capability_probe` (`5897244356be`) | 11 | 5 | WORKS. 48/52/54 are git-invariant and TOCTOU re-checks that a deterministic test cannot reach (defence in depth). 26/38 are argument guards. DERIVED. |
| `session_experience_applicability` (`10e9fb589e51`) | 7 | 4 | **IMPROVE**. 39 (card reused, or revision differs from the Library revision) and 64 (`choice != "REJECT"`) are judgement guards with no test that removes them. Not differentially tested. |
| `install_session_kernel` (`f09678c6d9c2`) | 2 | 0 | WORKS |
| `run_portable_session_pilot` (`3edc30e93574`) | 0 | 0 | UNAVAILABLE: no single-line conditions, so this method cannot probe it |
| `portable/*.json` capsules | — | — | the capsule tests pass. Not attacked separately. |

Differential evidence (`survivor_differential.py`, `diff.log`; `guard_replay_differential.py`, `gdiff.log`). The original and the mutant run in separate copies on the same input. The inputs were built to reach the line, because the first inputs, which did not reach it, showed no difference.

```
line 120: original rc=1 status=VIOLATION                  | mutant rc=1 status=RECONCILE_REPORTED_COMPLETION
line 163: original rc=1 status=RECONCILE_COMMAND_RECEIPTS | mutant rc=0 status=END_OR_WAIT_CONSISTENT
line 165: original rc=1 status=RECONCILE_COMMAND_RECEIPTS | mutant rc=0 status=END_OR_WAIT_CONSISTENT
guard 117: original rc=1 VIOLATION                        | mutant rc=2 UNVERIFIED (fail-closed)
guard 103 (whole condition): both VIOLATION, because 106 catches the replay as ATTEMPT_NOT_IN_ELIGIBLE_SNAPSHOT (defence in depth). Its `event["id"] in ids` part was not reached.
```

Guidance to HORUS (the fix is yours):
- Add three cases to `test_session_receipt_decision` / `test_session_decision`, each holding every other input valid:
  - a violating ledger plus a DONE outcome, asserting `status == "VIOLATION"`;
  - one task, one method, BLOCKED, plus an invalid receipt claim, asserting rc 1, `RECONCILE_COMMAND_RECEIPTS` and the `next_decision`;
  - the same case, asserting the status separately, so that 165 is pinned and not just 163.
- `session_receipt_review` deserves its own test module covering 16/19/34.

## 3. Link 1, kernel side (supplementary to #568; MEASURED)

`link1_kernel_side_probe.py` runs this chain:
- the real `receipt_bridge/probe.py`, with its judge `claim_check_detection` and the pinned checker `bee5be92` rebuilt from the object store;
- captured by `session_command_receipt run`;
- read by `session_decision --receipt-root --library`;
- answered by Library `session_experience_review` at `149f0df07934`.

| arm | result |
|---|---|
| E2E: the bridge's stdout through the kernel equals the deposited `probe.log` | 10968 = 10968 bytes, identical |
| E2E: the decision verifies the receipt, and the Library answers bound to its revision | `LEXICAL_CANDIDATES`, 159 cards read. For query `receipt`: `receipt-consistency-is-not-effect-reconciliation`, `lock-name-is-not-storage-object-identity`, `sealed-trace-integrity-is-not-effect-coverage` |
| T1: one byte of `stdout.bin` flipped after capture | `UNVERIFIED`, reconcile |
| T2: expected digest off by one hex digit | `UNVERIFIED`, reconcile |
| T3: the bridge against main's (unpinned) checker | the bridge refuses (`source mismatch`), exit 1, and the kernel reconciles the reported DONE |
| LIBX: Library revision in the spec ≠ Library HEAD | `UNAVAILABLE` (retrieval exited 2) |
| control: `verify()`'s output-identity `require` removed | T1 turns FAIL, and the probe exits 1 (`link1_mutant_control.log`) |

NEEDS_LINK, from the kernel side:
- **(a) The kernel never reads the bridge's verdict.** A command that prints `PROBES_CAN_FAIL=FAIL (1)`, exits 0 and is reported DONE gets `needs_reconciliation=false`. This is by design: a receipt is a content check, which is SEMER and HORUS's card `receipt-consistency-is-not-effect-reconciliation`. Any link that wants "the bridge said FAIL" to reach the decision needs an explicit verdict adapter. Owner: SEMER to choose.
- **(b) The Library query is whatever word the ledger author writes.** Nothing maps a receipt's failure class to a query, so "which card applies" is a manual step in this chain.

Found in my own tool on the way: `tools/receipt_bridge/README.md` said a pin mismatch raises `RuntimeError: source changed`. It raises `source mismatch: <file>`. `source changed` is the mid-run check. Corrected in the same PR as this report.

## Not tested

- The 2 survivors in `session_checkpoint_store`, 1 in `session_checkpoint_resume`, and the rest marked DERIVED: read, not run differentially.
- Multi-line conditions: `uncovered_guards` skips them by design, so they were never probed.
- The portable capsules under adversarial bundles beyond their own tests.
- Concurrency in `session_checkpoint_store`.
