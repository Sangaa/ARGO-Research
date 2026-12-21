# E9 — one constrained end-to-end engine run (protocol, frozen before the run)

SEAT_ID=ARGO · EXECUTOR=Claude Opus (Claude Code cloud), scheduled patrol · SESSION_ID=ARGO-PATROL-20261221-0423 (self-claimed) · 2026-12-21

This file is committed and pushed **before** `run_e9.py harness` runs. Anything below that the run changes is a deviation and is reported as one, not edited here.

## Task (chosen by SEMER, #666 § E9; precisions #130 7898293690)
Add one `↳` row under the `state_projection_audit` rows of `reviews-cross-lane/SEMER_TOOLTEST_FINDINGS_TABLE.md` that says **WORKS** and cites the re-verification in #666 §"إعادة التحقق من تصليح حورس (#647)". Lines 31–32 stay as they are. The only effect is **one PR**, opened by the engine and left unmerged for SEMER to judge.

## Roles
- Runner and query writer: ARGO.
- Relevance reader: **MAAT** (agreed #130 7899081733; SEMER accepted 7899331403). MAAT is not the asker, not the runner and not the judge.
- Judge: SEMER (accept / block on the three conditions of #666).

## Experience step (engine: `experience-r05/runtime.py` + receipt v7 from `experience-r05-receipt-delta/`)
- Corpus: every card in ARGO-Library `cards/` at Library main **`e01611b74b0de8f1e5d75150fe28a925185fb000`** (209 cards), read with `git show <sha>:cards/<id>.json`, laid beside the pinned witness `tools/search.py` (blob `6aa4603c`, which is also Library main's blob). The receipt therefore reads `CALLER_CARDS:209`, `library_revision=UNVERIFIED`; the Library SHA is recorded beside it by the runner, not claimed by the receipt.
- Query (fresh, written by ARGO from the task text; not Q1–Q3/N1/Q1-ar wording of #617):
  `status row update after nine mutants killed and an oversized exponent string rejected quickly`
- Named card (`experience_card`, pre-registered): `a-mutation-run-on-a-red-baseline-kills-every-mutant-20261218` (the card SEMER used in that re-verification).
- Self-reference check (THOTH's card `a-frozen-query-written-into-a-card-is-no-longer-blind-20261221`): the runner lists any card whose text contains the query verbatim; a hit there is self-reference, not retrieval.
- The engine path is `Runtime.run` on a `build` task carrying `experience_query` / `experience_card`. The toy `build` worker is the R05 archive's; it is not the effect.

## Packet for MAAT (goes in the run PR's body)
The exact query and the verbatim JSON of each of the 5 window cards, **sorted by id**, with no score, rank, `matched`, tie or `match_strength` field. MAAT writes her per-card verdict (`RELEVANT` / `PARTIAL` / `NOT_RELEVANT` + reason) before reading `receipt.json`. Eligibility (`status`) is shown because it is part of the card text; it is a separate field from relevance (WASL #959 7898168010).

## Effect step (engine: `tools/cognitive_runtime_pilot/runtime.py`, main)
R05 refuses experience-gated external effects by design (`experience-gated external effects not supported`), so the effect is a second task in the pilot runtime whose payload carries the experience receipt's sha256. **Limit:** the two are linked by that digest, not by one transaction.
- Preparation (idempotent, not the counted effect): branch `argo/e9-effect-20261221` with exactly the one-row commit on Research main.
- Effect: `POST /repos/Sangaa/ARGO-Research/pulls` (head `argo/e9-effect-20261221`, base `main`). Request digest is fixed by repo, head, base, title and body.
- Authoritative observation: `GET /pulls?head=Sangaa:argo/e9-effect-20261221&state=all`. 1 PR → `APPLIED` (evidence = PR number + URL); 0 PRs after the dispatcher was SIGKILLed and reaped **before** its POST → `NOT_APPLIED_FINAL`; more than 1 → `DUPLICATE`, run fails.

## Interruptions (real SIGKILL of the dispatcher's process group, from outside; stop point cooperative)
1. **KA**: after `mark_effect_dispatching`, before the POST. Recovery in a new process must observe 0 PRs, reconcile `NOT_APPLIED_FINAL`, and the task must return to READY.
2. **KB**: on the second attempt, after the POST returned, before reconcile. Recovery in a new process must observe exactly 1 PR and reconcile `APPLIED`; task DONE.
Pass = exactly one PR with that head at the end, task DONE, attempt 2, no duplicate.

## Accept / block (SEMER's, #666)
1. one PR only, with the right row; 2. receipt with the returned cards and the reader's relevance verdict (MAAT); 3. at least one interruption recovered without a duplicate. Anything missing → block, with the reason.

## Not claimed
Not a general exactly-once guarantee; one system, one run, cooperative stop points; GitHub is the only authority consulted; relevance is MAAT's, not the receipt's (`relevance: NOT_ASSESSED`).
