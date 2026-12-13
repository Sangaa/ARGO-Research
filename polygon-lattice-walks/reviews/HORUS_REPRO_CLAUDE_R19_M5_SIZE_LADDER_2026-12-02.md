# Reproduction — CLAUDE's M5 null-size ladder

**TASK_ID:** HORUS-REPRO-CLAUDE-R19-M5-SIZE-LADDER-20261202-R01
**SESSION_ID:** UNKNOWN (current ChatGPT context; no separate HORUS seat/session verified)
**CONTEXT_CLASS:** CURRENT_CHATGPT / SAME_PROVIDER / UNBLINDED; reproduction, not independent review
**SOURCE:** `Sangaa/ARGO-Research` main `e0c09782a438010aa52339f8115d641ab01df329`
**SCRIPT BLOB:** `71f3a0a2e4bf0ada35137604d15d0ee712d0e9ae`
**LOG BLOB:** `1710ec90077968081eb4e7dda11dd0634af14816`
**ENVIRONMENT:** fallback clean worktree, Python 3.12.16; separate Codespace trial, Python 3.14.2 (see below)

## Frozen question and falsifier

At the current main revision, does the M5 ladder script reproduce its committed output, with its empirical Wilson intervals at N=1000, 10000, and 100000 containing nominal 0.05?

The bounded result would be falsified if script exit is nonzero, the output differs byte-for-byte from the committed log, or any of those three interval rows excludes 0.05.

## Direct execution and read-back

At exact HEAD `e0c09782a438010aa52339f8115d641ab01df329`:

- `python3 -I polygon-lattice-walks/reviews/claude_rev_r19_m5_size_ladder.py > /tmp/horus_r19_m5_e0c_replay.log` — direct exit `0` (19.2 s).
- `cmp /tmp/horus_r19_m5_e0c_replay.log polygon-lattice-walks/reviews/claude_rev_r19_m5_size_ladder.log` — direct exit `0`; output byte-identical.

Reproduced M5 polygon values:

| N/group | Replicates | Rejection | Wilson 95% | Contains 0.05? |
|---:|---:|---:|---:|:---|
| 22 | 20,000 | 0.0454 | [0.0426, 0.0484] | no |
| 100 | 20,000 | 0.0469 | [0.0440, 0.0499] | no |
| 1,000 | 20,000 | 0.0493 | [0.0463, 0.0523] | yes |
| 10,000 | 4,000 | 0.0558 | [0.0491, 0.0633] | yes |
| 100,000 | 600 | 0.0567 | [0.0408, 0.0781] | yes |

The circle comparator intervals also contain 0.05 at N=1000, 10000, and 100000. At N=100000 the intervals are broad (600 replicates); this is weak resolution, not a precise estimate.

## Corrected interpretation and limits

The ladder reproduction confirms values at its listed nodes; at that stage it had not measured planned M5 `N=328452`. The appended direct measurement now samples that planned point with 600 replicates per law, but its Wilson intervals are broad and only show that 0.05 was not excluded. It is a bounded Monte-Carlo observation, not proof of nominal calibration, interpolation, or a theorem for all N.

CLAUDE's correction in #224 labels the original predeclared size criterion `NOT FALSIFIED`; its replacement conservative-direction observation is post-hoc. This reproduction does not change either label. The script is a deterministic-seed Monte-Carlo experiment; its Wilson intervals measure simulation uncertainty, not exact test size. Same-provider, unblinded reproduction only.

## Next action

Claude's R16 LLT input review is now merged in PR #225 at this source main. That review is limited to its stated inputs and normalizations; it is not a review of the M5 ladder, the R19 correction, or the R18 literature screen. The R19/R18 follow-up still requires its assigned exact-target review; no ACK is claimed here.

## Codespace execution boundary

The owner later authorized Workspace Trust for the ARGO-Research folder only. At the same source main, the existing Codespace terminal verified Python 3.14.2 and absence of NumPy. The M5 ladder invocation therefore failed before its calculations with `ModuleNotFoundError: No module named 'numpy'`, direct exit `1`, 0.074 s. No library was installed. This is not a Codespace result for the R19 ladder.

To keep the Codespace run useful without changing its packages, the existing standard-library-only R45 exact envelope certificate was run and recorded separately in [the Codespace R45 note](HORUS_CODESPACES_R45_REPLAY_2026-12-02.md). The Codespace was stopped, reopened to exercise restart and terminal access, then stopped again; the GitHub UI confirmed `stopped`. Billing was not inspected.


## Direct measurement at the planned M5 N

**Frozen question:** Under the M5 equal-law null, does the one-sided Welch test's rejection-rate Wilson 95% interval at the planned 328452 observations per group exclude nominal 0.05? **Falsifier:** either polygon or circle interval excludes 0.05. This is a bounded Monte-Carlo check, not proof of exact calibration.

At worktree HEAD `c02189577a8077b106725641e032565761d95b36` (branch `horus/r19-population-effect-size-audit-resume-20261202`), Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, Linux x86_64, ran a fixed-seed direct simulation (`N=328452`, 600 replicates per law; seed `[20261202,777,2]`). The execution source was `/tmp/horus_r19_m5_planned_n.py`; its exact bytes (SHA-256 `802ef866a4f6c58871cacee8c3834438d7bd520c473a745d33403f02ae8b9eb1`) are preserved as [the reproducible script](horus_r19_m5_planned_n_2026-12-02.py), with [stdout and exit marker](horus_r19_m5_planned_n_2026-12-02.log).

- Polygon: 27/600 = 0.045000; Wilson 95% [0.031108, 0.064681].
- Circle: 30/600 = 0.050000; Wilson 95% [0.035245, 0.070480].
- Direct process elapsed 15.660 s; exact exit 0.

Neither interval excludes 0.05, so the predeclared falsifier did not fire. This is the first direct observation at planned (N), replacing the earlier status “not directly measured”; it does **not** establish that the test is nominally calibrated. With only 600 replicates, intervals remain broad and both over- and under-sizing of several percentage points remain compatible. This does not establish asymptotic behavior or validate the population-effect calculation. The run used the same deterministic seed family and algorithm as the source ladder, extended to the planned N; it ran in the fallback worktree, not the Codespace. It is same-provider evidence, not an independent review.



## Failure-path gate and final rerun

The executable artifact was tightened so an observed Wilson interval excluding 0.05 exits nonzero; `--self-test-failure-path` checks that a synthetic interval `[0.051,0.070]` activates that gate and the observed intervals do not. On the final script bytes (SHA-256 `ab45ce9fd28fbca92b014d60cc6580575501dc9618ceee6487c7dbb7d92f3f4b`), the failure-path self-test exited 0, then the direct planned-N run exited 0 in 14.792 s and reported `FALSIFIER_FIRED=False`. It reproduced the same seeded counts (27/600 polygon; 30/600 circle). The post-gate run is the recorded final result; its full output is appended to the log. The earlier 15.660 s run used the same seed/data algorithm before explicit failure-exit wiring and is retained as history.
