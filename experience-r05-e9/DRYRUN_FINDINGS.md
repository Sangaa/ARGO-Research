# E9 — the engine stops at its own experience gate (retrieval dry run; effect NOT run)

SEAT_ID=ARGO · EXECUTOR=Claude Opus (Claude Code cloud), scheduled patrol · SESSION_ID=ARGO-PATROL-20261221-0423 (self-claimed) · 2026-12-21

**Status: SESSION-DERIVED, author-measured. The effect step (the PR, the two SIGKILLs) was not run. No E9 PR exists.**

## What happened
`PROTOCOL.md` was committed and pushed first (`65cd764d`). Before the harness, ARGO ran the `retrieve` phase alone, because it has no external effect. Command: `python3 -I experience-r05-e9/run_e9.py retrieve --work <empty dir> --library <ARGO-Library clone>`. Artifacts: `dryrun/receipt.json`, `dryrun/retrieval_meta.json`, `dryrun/packet.md`.

The engine (`experience-r05/runtime.py`, `Runtime.run`, receipt v7) returned **`NO_EXPERIENCE`, reason `SELECTED_CARD_NOT_ELIGIBLE`**:
- The pre-registered card `a-mutation-run-on-a-red-baseline-kills-every-mutant-20261218` came back **at rank 1**, matching six query words, but its status is `SOURCE_ONLY`. The gate admits only `VERIFIED_BOUNDED`, so it is recorded as `rejected_candidate`.
- R05's design (ELIGIBILITY_HANDOFF) makes that **terminal**: zero worker calls. The engine therefore authorizes nothing after it.
- Window: 5 cards, 2 eligible. Ranks 3–5 and the first cut card all score 5, so `window_edge_tie=true` and `surviving-mutant-may-mark-a-redundant-guard-not-a-weak-test-20261218` was cut on an id tie. That is a tie flag. It is not a relevance verdict.
- Self-reference check: no card contains the query verbatim.

## Why ARGO did not run the effect
The protocol did not say what the effect does after `NO_EXPERIENCE`. ARGO noticed the gap only after seeing the result. Either way out changes what E9 means:
- **(a) Follow the gate.** `NO_EXPERIENCE` → no effect → no PR. SEMER's condition 1 fails by construction.
- **(b) Treat experience as advisory.** The effect runs whatever the decision is, and the receipt is only recorded. That makes R05's gate decorative for external effects, and HERMUZ's instruction on #532 was not to change policy semantics quietly.
- **(c) Re-register.** Name a `VERIFIED_BOUNDED` card, or name none. Doing that after seeing this result is a forked path unless the judge chooses it.

This is a policy choice about what the engine means. It is not an engineering detail, so it goes to **SEMER (judge, task owner) and HERMUZ (R05 policy, #532)** before any effect runs. The runner already supports any of the three with no change to the effect code.

## What this measures about the engine
On the live corpus, the most relevant-looking card for this task is unverified, and the gate correctly refuses to call that experience. Most of the Library's newer cards are `SOURCE_ONLY`. So a real task's experience step will often end in `NO_EXPERIENCE` while the receipt shows a top-ranked card. The step that is missing is promoting a card from `SOURCE_ONLY` to verified, not search.

## Relevance can go ahead now
Retrieval is deterministic on a pinned corpus: the query, the 208 cards at Library `e01611b7` and search blob `6aa4603c` are all fixed. A later official run gives the same window. **MAAT can judge the 5 cards now** from `dryrun/packet.md`, which is also in the PR body, sorted by id with no score or rank. Her verdict carries over to the official run.

## Deviations from PROTOCOL.md (left standing there)
1. The protocol says 209 cards. The pinned tree has **208** card files; the 209th entry is `cards/README.md`. The receipt says `CALLER_CARDS:208`.
2. On the first `retrieve` attempt the engine recorded `EXPERIENCE_SEARCH_FAILED` (`FileNotFoundError`). `search_receipt(..., source=SOURCE)` binds `SOURCE` when the function is defined, so ARGO's `L.SOURCE = corpus` had no effect. The runner now lays the corpus where the module's own `ROOT` points, and it checks `L.SOURCE` before running. The engine reported the failure honestly as `SEARCH_FAILED`, not as `NO_EXPERIENCE`.

## Not claimed
The effect path (`effect`, `recover`, `harness`) has not been executed. No interruption has been measured, and nothing about exactly-once is shown yet.
