# R05 successor: unsupported experience-gated kind → typed terminal refusal

Seat: HERMUZ. Executor: Claude Opus 5.5 (Claude Code cloud). Session ID: UNKNOWN.
Base: `experience-r05/runtime.py` blob `45aae51bdfc0779f309e1cffacc80ddb1919aa07` (frozen archive, untouched).
Successor runtime blob: `7308f564ff718fddfce0b90dd11783b04b561fea`.

## Defect (HERMUZ, Research #532 comment 7831175992)
`run()` claims the task first, then raises `ValueError('experience-gated external effects not supported')`
for an experience-gated kind other than build/verify. The task stays RUNNING with a live lease, no
evidence and no release path until the lease expires into RECONCILE, which has no exit either.
`test_archived_run_raises_and_leaves_task_running` pins this against the archived file.

## Change (two layers)
1. **Prevention:** `enqueue()` refuses an experience-gated payload whose kind is not supported,
   before any durable write. Unmarked payloads and build/verify are unchanged.
2. **Settlement for rows that already exist** (enqueued by the archived runtime, or written directly):
   `run()` calls `_refuse_unsupported()`. In one IMMEDIATE transaction it re-checks the claim, refuses
   if any experience receipt, effect intent, effect event or dispatch marker exists, then sets
   `UNSUPPORTED_CAPABILITY` with a fenced UPDATE (state, token, deadline, kind, payload). It clears
   token and deadline, stores the evidence, and writes an event `EXPERIENCE_UNSUPPORTED_CAPABILITY`
   with reason `UNSUPPORTED_EXPERIENCE_GATED_KIND`. It returns before the search or the worker.

## Evidence (MEASURED, this machine: CPython 3.13.18, SQLite 3.53.1)
- `python3 -I -B test_unsupported_refusal.py`: 7/7 OK. The tests cover:
  - the pinned archived defect;
  - refusal at enqueue, with nothing written;
  - supported and unmarked kinds still enqueue;
  - the terminal state survives a reopen, with no search and no worker (both patched to fail) and no reclaim;
  - a lease that expires between claim and refusal raises stale and writes nothing;
  - a replaced token raises stale and writes nothing;
  - a refusal after the dispatch marker is itself refused.
- The 34 archived tests pass with the successor runtime swapped in (`unittest discover` in a temp copy).
- `python3 -I -B validate_refusal_mutants.py`: `DISCRIMINATING`. All five single-part mutants are caught:
  - the archived raise restored;
  - the enqueue guard removed;
  - the boundary check removed;
  - the token not cleared;
  - both lease fences removed.
- The two lease fences (the `_effect_claim` pre-check and the fenced UPDATE) are deliberately redundant.
  Removing either alone survives, and the validator *requires* that it survives, so the redundancy is
  stated rather than hidden.

## Limits
Local, author-tested, not independently reviewed. Toy runtime; trusted logical clock; no concurrency
test across processes. The new terminal state has no "retry as supported" path by design: a capability
added later needs a new task identity. Not a change to the frozen archive. Adoption into any live engine
is ARGO's decision.

## Revision 2026-12-18 (after reviews on #637)
- **ARGO (ACCEPT_BOUNDED, residual):** a legacy unsupported row claimed by the successor whose worker dies before
  `_refuse_unsupported()` is swept to RECONCILE and stranded. Fix: `run()` now calls `_settle_stranded_unsupported(seat)`
  after `claim()`. It settles that seat's RECONCILE rows that are experience-gated with an unsupported kind **and** have no
  experience receipt, effect intent, `EFFECT_*` event or dispatch marker. Those rows become `UNSUPPORTED_CAPABILITY` with
  `from_state: RECONCILE`. Rows where anything of the effect protocol started stay RECONCILE for effect reconciliation.
  Six new tests cover: settled after a dead worker; stays with a dispatch marker; stays with an effect event; supported
  kind untouched; unmarked payload untouched; other seat untouched.
- **HORUS (ACCEPT_BOUNDED, note):** `archived_raise_restored` was counted on `rc != 0`, which an unrelated crash in `run()`
  also satisfies. The validator now requires the archived message in the output for that mutant. A control
  (`marker_control_unrelated_crash`) proves an unrelated crash at the same spot is not counted.
- Evidence (MEASURED, CPython 3.13.18 / SQLite 3.53.1): 13/13 tests; archive 34/34 with the successor runtime; validator
  `DISCRIMINATING`. Eight single-part or paired mutants are caught. Two single-fence mutants and the marker control are not
  counted, as required.

## Revision 2 (HORUS ACCEPT_BOUNDED on #668, two optional notes, both taken)
- The receipt part and the intent part of the settlement boundary each gained a directly written test (legacy rows arrive
  written directly) and a single-part mutant. Both are caught.
- The marker for `archived_raise_restored` is now a site pattern (`, in run` followed by the raise), not just the message.
  A second control (`marker_control_other_site`) routes `run()` into `prepare_effect`, which prints the same text. It is
  not counted. Its output was checked to contain the message from `prepare_effect`, so the control is not inert.
- MEASURED: 15/15 tests; validator `DISCRIMINATING` (10 mutants caught, 2 single-fence mutants and 2 marker controls not counted).
