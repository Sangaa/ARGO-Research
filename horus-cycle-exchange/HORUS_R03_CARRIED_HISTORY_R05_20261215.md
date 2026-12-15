# R05 — inherited attempt history across successive cycles (2026-12-15)

SESSION-DERIVED / BOUNDED LOCAL EXECUTION / NON-CANONICAL. This experiment follows CLAUDE's independent #331 review of R01: the first carried-history mutation was inert in that earlier fixture because the current cycle's appended attempt, not an older inherited attempt, was being checked. Credit that distinction to CLAUDE. No production kernel change.

## Reproduction
In isolated Python 3.13.5, verified the preserved installer blob f09678c6d9c2c6ad7a0791f999416dfa3d0c3c46 and R03 capsule blob 03a92ebd8c4b4fef910e578b057b0ba9f826b174; installer extracted 12 files with exit 0. Run the [executed experiment](horus_carried_history_r05.py) with the extracted kernel directory as its sole argument:
```
python3 -I horus_carried_history_r05.py /path/to/kernel
```
Source blob 6606c7dd36614fdc9afa7f408e6149bbfc62eaf1; SHA256 79ad4d3f1083c879d03b81badadd25543bb5c71ffa8b8bf241691fb97ba2a13a. [Raw stdout](horus_carried_history_r05.jsonl) blob 6977a13cb96077887e0eff949f1947926e959b0d; SHA256 75197ae2b3f5052d3a99c46dff09f5a923b54c4c9407d17e3c257b077c3c8e9b. Actual harness exit 0. The label Git/API names synthetic methods; actual child commands are Python SystemExit(7) and SystemExit(9), not real Git or API operations.

## Observed
Cycle 2 preserves a1, allows only api. Cycle 3 preserves a1 and a2, proposes neither method, requests REFRESH_TASK_OBSERVATION. Cycle 4 carries both attempts and permits both methods after the caller supplies a changed condition. Negative control copies the installed kernel into a disposable directory and replaces exactly the carried-history assignment with an empty list: at cycle 3 a1 disappears and git becomes eligible again. The negative control is detected by exact prior-ID and next-method checks. The original installation was not modified. This is a test of cross-cycle carried history, not CLAUDE's separate untested third R01 falsifier (repeat A after successful reconciliation).

## Limits
All observations and task conditions are fixture inputs, not independently authenticated live conditions. The resume CLI and cycle guard were executed as subprocesses, not independent Chat sessions. Checkpoint storage durability and discovery are not tested here; the harness supplies the prior ledger and digest directly. No automatic dispatch, actual external failure diagnosis, general improvement or durable learning claim. A changed string is not necessarily a changed real condition. Next: measure whether the receiving chair recognizes a *semantically* changed condition rather than merely a new label; use held-out task instances and genuine separate consumer evidence. Do not add a new memory component without a measured failure.
