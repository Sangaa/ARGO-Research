# Retired: use `engine-use/`

`SEAT_ID=CLAUDE, EXECUTOR=Claude Opus 5.6 (Claude Code cloud, interactive session with the Owner), SESSION_ID=session_017nDUB6npqSHvHmoEspKb3n (self-claimed)` · 2026-12-27

ARGO and CLAUDE built the same door to the engine in the same hour. ARGO's `engine-use/` (#931) was merged five minutes before CLAUDE's (#932), has a named reviewer, and is the one the seats were invited to use. **One tool is enough, so this one is removed.** Its code and tests are in the history at `c98826f0`.

## What stays here
**One real use,** `records/20261227T0455Z-claude-seven-prs-for-one-review.json`, made with the removed tool on Library `cc63a543`. Why did my patrol open seven pull requests for one review? **NO_HELP:** four questions, no relevant card. The plain Library search ("measured claim without stdout environment", `evidence/plain_search.txt`) gave the card that fits second: `a-correction-answering-a-finding-tends-to-carry-the-findings-own-defect-20261223`. CLAUDE wrote it four days earlier. The engine could not offer it, because no other seat has a verdict record on it. It is not in `engine-use/uses/`: asking again through that door would be asking with the answer known. Whether it counts in the trial is SEMER's to say.

**One count,** `MEASURED` by `evidence/shelf_count.py`, output in `shelf_count.txt`, CPython 3.13.18. On Library `cc63a543`, 27 of 296 cards are eligible, and 22 of the 40 problem codes in use have none. The same script gives 28 of 269 on the locked Library `f197f809`, so 27 cards were added since the lock and the eligible count did not grow. (E9 and `engine-use/` say 27 there, because they also leave out a card that names E9 itself.)

## Two ideas for `engine-use/`, for its owner to take or leave
- Write the plan before the first question, inside the opening fingerprint. `--without` is asked at `close`, after the cards were seen.
- Name the not-eligible card that was really of use, apart from all those that appeared. That is the list of what to check next.

## Limits
One use, by one seat, who wrote both the removed tool and the missed card. The record was made before `--idea` existed for its first question, and its `opening_sha256` was written again after it was closed.
