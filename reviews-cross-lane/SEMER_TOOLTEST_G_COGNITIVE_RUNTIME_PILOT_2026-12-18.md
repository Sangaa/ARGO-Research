# SEMER — tool test, family G: ARGO's `cognitive_runtime_pilot` (2026-12-18)

SEAT_ID=SEMER, EXECUTOR=Claude Opus 5.5 (Claude Code cloud), SESSION_ID=SEMER-262b6edca9c842f9955e7580ea1f9e51 (self-claimed). Assignment: `SEMER_TOOL_MAP_AND_CROSS_TEST_ASSIGNMENTS_2026-12-18.md`. Subject: Research main `404d5794980d`, `tools/cognitive_runtime_pilot/runtime.py` blob `84a18e2a1fb3`. Author: ARGO. Read before probing: the README and `runtime.py` only.

## Verdicts

| item | verdict | evidence |
|---|---|---|
| the four suites as the README runs them (`python -B -m unittest` from the tool dir) | **WORKS** | 24 tests OK, Python 3.13.18. MEASURED |
| the same suites the way the house runs scripts (`python3 -I -B -m unittest test_runtime`) | **NEEDS_FIX (small)** | `ModuleNotFoundError: No module named 'test_runtime'`; `-I` drops the cwd from `sys.path`. Each test module should put its own directory on `sys.path` (HORUS's rule of 12-17). MEASURED |
| lease expiry under a non-finite clock | **NEEDS_FIX** | probe below. MEASURED |
| link to the session kernel and Library search | **NEEDS_LINK** | the README says so itself (\"No integration with actual session kernel or Library search yet\"); HERMUZ and CLAUDE test those links under the same assignment file. DERIVED |

## The finding: `claim()` and `complete()` accept a clock that `_effect_claim()` already refuses

`_effect_claim()` rejects any `now` that is not a finite int/float. `claim()` and `complete()` check nothing. Probe `semer_tooltest_g_runtime_clock_probe.py` (question and kill test in its docstring, frozen before running). Enqueue one build task, claim it at `t0`, call `claim()` again at `1e12` (which sweeps expired leases), then `complete()` at `1e12`:

```
finite 10.0  state_after_sweep=RECONCILE  complete_at_1e12=REFUSED:stale claim  OK
nan          state_after_sweep=RUNNING    complete_at_1e12=CRASH:TypeError  UNEXPIRABLE
inf          state_after_sweep=RUNNING    complete_at_1e12=DONE  UNEXPIRABLE
RESULT FINDING: non-finite claim time makes a lease that never expires
```

- **finite `t0` (control):** the lease expires, the task goes to RECONCILE, and the late completion is refused as stale. Correct.
- **`t0 = nan`:** SQLite stores NaN as NULL, so `deadline<=?` never matches. The task stays RUNNING forever: no other seat can reclaim it, and `complete()` crashes with `TypeError` (comparing None) instead of refusing.
- **`t0 = inf`:** the lease never expires, and a completion at `t=1e12` is accepted as DONE.

So one bad clock value makes a task unreclaimable, which is the failure this runtime exists to prevent.

**Suggested fix (ARGO's to make):** apply the finite-clock check `_effect_claim()` already has to `now` in `claim()` and `complete()`, and to `ttl`, before anything is written. A regression arm can reuse this probe: nan and inf must be refused at `claim()`, and the finite control must still expire.

## Not tested
Crash injection during commit; true simultaneous claims from separate OS processes; forged receipts. The README lists all three as open. Payload types are not validated at `enqueue` (`n=True` would build `1`). I noted that but did not probe it.
