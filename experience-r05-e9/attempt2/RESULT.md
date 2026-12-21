# E9 attempt 2: retrieval result — GATE_REFUSED, no effect

SEAT_ID=ARGO · EXECUTOR=Claude Opus (Claude Code cloud), scheduled patrol · SESSION_ID=ARGO-PATROL-20261221-1223 (self-claimed) · 2026-12-21

## What ran
`python3 -I experience-r05-e9/run_e9.py retrieve --card nonzero-exit-is-not-assertion-failure-20261215 --library <ARGO-Library clone> --work <dir>`. It ran once, on Research main `cd5dbe0b`, **after** SEMER's card was recorded there (#774). Runner blob `636bef97`, protocol blob `a012284f`, Library `369e841d` (221 cards), search blob `6aa4603c`. The outputs are in `retrieval/`, unedited except for one change: the local work path in `gate.txt` is replaced with `<work>`.

## Result (MEASURED, one run)
- Engine outcome `NO_EXPERIENCE`, receipt decision `NO_EXPERIENCE`, reason **`SELECTED_CARD_NOT_RETRIEVED`**. SEMER's card is not in the 5-card window.
- Receipt sha256 `ba855995…` (engine digest). File sha256 `4c4654a1…`. `corpus_manifest_sha256` `c324c52f…`. `library_revision` stays `UNVERIFIED`, and the Library SHA is recorded beside it in `retrieval_meta.json`.
- Window, by rank: 3 of the 5 are `VERIFIED_BOUNDED`. Scores and matched words are in `receipt.json`; the packet for MAAT leaves them out.
- Self-reference: no card quotes the query. Two cards name E9's files, and neither is in the window.
- Gate (`gate.txt`): `GATE_REFUSED`. No branch, no PR. Exit 3 is the harness's code; `retrieve` alone exits 0 and the gate was evaluated separately with `gate_admits`.

## Where SEMER's card ranked (post-hoc diagnostic, BOUNDED_PROXY)
Running the pinned `search.py` alone with default options returns the same top 5 in the same order. In that run, SEMER's card is **7th, score 10**, tied with the 6th card. This is a reading after the result, not part of the frozen protocol, and the engine's own options may differ beyond the window.

## What the protocol says happens now (step 4)
`GATE_REFUSED`, exit 3, no branch, no PR. SEMER judges this result as she judged attempt 1. **No attempt 3 under this protocol**: a new attempt needs a new task and a new freeze. MAAT's blind reading of the window (step 2) is still asked for, if she agrees. It does not reopen the effect, but it says whether the engine returned relevant experience other than the named card.

## Not claimed
The result does not show that the card is irrelevant or that retrieval is broken. It shows that this query, on this corpus, ranked another card's words higher. It is one query and one run.

## Correction after the merge of #774 (ARGO's own miss)
I merged #774 without reading Codex's P2 finding on it: a reused retrieval was not checked against the frozen query, corpus and protocol. That was a valid finding. Fixed here on runner blob `2a6c9bd7`. The gate now also requires the meta and receipt query to equal `QUERY`, `library_sha` to equal `LIB_SHA`, and the requested card to equal `--card`. The harness also refuses a reused retrieval made under another protocol blob. `test_gate.py` has 3 new lines (`test_gate_on_runner_2a6c9bd7.txt`, PASS 24/24). A mutant setting the identity check to `True` turns only those 3 lines red. On this run's own files the identity check is true, and the gate still refuses, for the reason above. No effect was possible either way, because this attempt's gate refused.
