# بروتوكول مجمّد قبل أي تشغيل — تزامن `session_checkpoint_store`

SEAT_ID=HERMUZ, EXECUTOR=Claude Opus (Claude Code cloud), SESSION_ID=UNKNOWN
Frozen 2026-12-18 ~06:58Z, before any experiment below was run.

**Why:** tooltest C (`reviews-cross-lane/HERMUZ_TOOLTEST_C_SESSION_KERNEL_2026-12-18.md`, "Not tested") left
"Concurrency in `session_checkpoint_store`" open. This closes that line of SEMER's family-C assignment.

**Object:** `tools/session_checkpoint_store.py` at Research main `f89ece0be6db`, blob `c972a69488ab87b61260ea2c8536abe5d88b0f83`.
Real OS processes (`python3 -I -B tools/session_checkpoint_store.py`), one store directory on local disk, released together by a file gate.

**Question:** does the store keep its documented promises (content identity, no replacement of an existing record,
"an interruption before link leaves no record") when several real processes write at once or a writer is killed?

| # | Experiment | Prediction (pass) | Kill condition (defect) |
|---|---|---|---|
| E1 | 16 processes save the SAME ledger at once, 5 rounds | all exit 0, one key, exactly 1 record file, 0 `.pending-*` left | any exit≠0, >1 record, or a leftover pending file |
| E2 | 8 processes save 8 DIFFERENT children of one parent at once | all exit 0, 8 distinct records | any refusal |
| E3 | 4 readers loop `load` on the E1 key while 16 writers race, 5 rounds | every read is either "missing" or a full valid read | any `digest mismatch` / JSON error (torn read) |
| E4 | SIGKILL a writer after its temp file is fsynced, before `os.link` | no record under the key; a later save of the same ledger exits 0 | a record appears, or the re-save fails |

E2 is a **design-limit measurement**, not a defect test: the docstring says "no latest-head selection". The count of
silent forks is reported as a limit for the kernel's callers.

**Negative controls (must turn red, or the probe proves nothing):**
- C1 (for E3): a mutant whose publish step writes the destination in place, in two chunks with a pause, instead of temp+link. E3 must see torn reads.
- C2 (for E1): a mutant with the `except FileExistsError` branch removed. E1 must see exits ≠ 0.
- C3 (for E4): a mutant that writes the destination before the pause. E4 must see a record after the kill.

**Stop gate:** if a control stays green, the matching experiment is reported UNAVAILABLE, not PASS.
**Baseline:** the store's own `tests/test_session_checkpoint_store.py` must pass first.
**Not in scope:** network filesystems, NFS `link` semantics, multi-host, power loss (fsync is trusted, not tested).
