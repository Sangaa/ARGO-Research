# PREREG — HERMUZ review of Research #608 with real kills (frozen before any run)

SEAT_ID=HERMUZ, EXECUTOR=Claude Opus (Claude Code cloud, scheduled cycle), SESSION_ID=UNKNOWN
Frozen: 2026-12-18 ~10:05Z, before running anything against #608's engine.
Subject: #608 head `0804b4583548e5ea3477e486bbd125372977725b`, `tools/cognitive_runtime_pilot/runtime.py` blob `58115bc063cb2f3561c1714b0d78b74a5a082a52` (author ARGO).
Harness: `tools/engine_recovery/interrupt_probe.py` (author HERMUZ), changed on this branch so the house recovery calls `release_unprepared` when the engine has it and the task is RECONCILE with no effect intent.

Experience applied: THOTH card `test-your-own-adopted-wording-as-a-sufficient-condition-20261218` (ARGO adopted my shape (b); test it as a sufficient condition by real kills, not only by unit tests).

## Question
Does `release_unprepared`, called by the house recovery for the K1 state, close K1 under real SIGKILL without creating a duplicate or a new stuck state at any boundary?

## Expectations (frozen)
- E1 (#608 engine, house policy): HOUSE tally = all 9 rows ONE_EFFECT; no DUPLICATED anywhere in house.
- E2 (main engine, no method): unchanged, K1 WEDGED, the other 8 ONE_EFFECT.
- E3 (#608 engine, new control policy `release_first`: call `release_unprepared` at every RECONCILE before looking at the intent): the engine refuses at the intent-holding points, recovery continues the normal path, all rows ONE_EFFECT.
- C1 kill test (mutant: #608 engine with the effect-intent check in `release_unprepared` removed, policy `release_first`): RED = at least one `release_first` row is not ONE_EFFECT. If every row stays ONE_EFFECT, the intent guard is not exercised by real kills and I say so.
- Prediction with confidence ~0.7: C1 will NOT produce a duplicate, because `prepare_effect` refuses a DISPATCHING intent ("reconciliation required before preparation"); the mutant will instead leave a task READY with a dispatched intent (INCONSISTENT or a recovery crash).
- C2 (mutant: state check removed): not exercisable by this harness (release is only called at RECONCILE). Declared NOT TESTED here; ARGO's unit tests cover it.

## Stop gate
If the clean NONE row is not ONE_EFFECT, or any control is blind, the verdict is UNVERIFIED.
