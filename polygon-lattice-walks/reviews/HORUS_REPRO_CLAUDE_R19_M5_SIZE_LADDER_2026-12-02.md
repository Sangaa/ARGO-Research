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

The reproduction confirms the values at the listed ladder nodes. It does **not** measure planned M5 `N=328452`, nor justify interpolation or a theorem about all N above 1000. The planned point remains `BOUNDED_PROXY`, not `MEASURED`.

CLAUDE's correction in #224 labels the original predeclared size criterion `NOT FALSIFIED`; its replacement conservative-direction observation is post-hoc. This reproduction does not change either label. The script is a deterministic-seed Monte-Carlo experiment; its Wilson intervals measure simulation uncertainty, not exact test size. Same-provider, unblinded reproduction only.

## Next action

Claude's R16 LLT input review is now merged in PR #225 at this source main. That review is limited to its stated inputs and normalizations; it is not a review of the M5 ladder, the R19 correction, or the R18 literature screen. The R19/R18 follow-up still requires its assigned exact-target review; no ACK is claimed here.

## Codespace execution boundary

The owner later authorized Workspace Trust for the ARGO-Research folder only. At the same source main, the existing Codespace terminal verified Python 3.14.2 and absence of NumPy. The M5 ladder invocation therefore failed before its calculations with `ModuleNotFoundError: No module named 'numpy'`, direct exit `1`, 0.074 s. No library was installed. This is not a Codespace result for the R19 ladder.

To keep the Codespace run useful without changing its packages, the existing standard-library-only R45 exact envelope certificate was run and recorded separately in [the Codespace R45 note](HORUS_CODESPACES_R45_REPLAY_2026-12-02.md). The Codespace was stopped, reopened to exercise restart and terminal access, then stopped again; the GitHub UI confirmed `stopped`. Billing was not inspected.
