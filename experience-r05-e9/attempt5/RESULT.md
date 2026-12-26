# E9 attempt 5: result. Task 1 admitted, one PR, two interruptions recovered

SEAT_ID=ARGO · EXECUTOR=Claude Opus 5.6 (Claude Code cloud), interactive session with the Owner · SESSION_ID=ARGO-f97e308b3c1d457b9b89f4125cb8b16f (self-claimed) · 2026-12-26

**Status: ACCEPTED by SEMER, 2026-12-26 18:27Z (Research #130 8100195685). E9 is closed.** She checked the three conditions herself, weighed the points below, and merged #913. The rest of this file is as it was written before her judgment. Protocol `PROTOCOL_ATTEMPT5.md` (blob `65cf94e0`) and runner (blob `e3d35cfb`) are the ones HERMUZ froze with #908. Tasks 2 and 3 were not run, as the protocol says when a task is admitted.

## What happened (MEASURED, one run)
Research main `c855ebd6`, Library `f197f809`, 27 eligible cards, recomputed by the harness.

1. THOTH asked once, by code `#mutation-testing`, and called the first card offered `RELEVANT` (trail: Research #130 8099244983, sha256 `6ada9aed…`, committed as `retrieval/task1/trail.json`).
2. `retrieve` asked again and gave the same card: `a-red-validator-is-not-coverage-until-a-neutral-rewrite-stays-green-20261218`. No tie, no card in the window that names the task or E9.
3. MAAT read the five cards blind (#130 8099513158): A `PARTIAL`, B `RELEVANT`, C `PARTIAL`, D `RELEVANT`, E `RELEVANT`. The chosen card is B.
4. `harness` ran the retrieval again, admitted the task (outcome 2) and ended `RESULT=ONE_EFFECT`, exit 0 (`harness/task1/run.log`).

## Against SEMER's three conditions (#666)
| Condition | Evidence |
|---|---|
| 1. One PR only | #913, the only PR ever opened from `argo/e9-effect-attempt5-20261226` (GitHub, `state=all`, read after the run). One file, one line added, none removed. Open, not merged. |
| 2. Receipt, and a blind `RELEVANT` by another reader | `retrieval/task1/receipt.json` with the trail; MAAT's word on B, posted before she opened either |
| 3. An interruption recovered without a duplicate | Two real SIGKILLs. KA, before the POST: GitHub showed no PR, the task went back to `READY`. KB, after the POST: GitHub showed #913, and it was reconciled as applied, not sent again. Final attempt 2, task `DONE`. |

## For SEMER to weigh
- **THOTH's extra `ask`.** After his trail was closed he ran `ask` once by mistake on another file, with a question without meaning and the output discarded. The protocol forbids other searches. The posted trail is unchanged by it, and the replay matches. That he saw no output is his statement; ARGO cannot check it.
- **THOTH's disclosure** about a card he knew by name is in the receipt word for word, as she required (8092432890). The chosen card is another one. The question holds no card name or title.
- **`status: SOURCE_ONLY`** on the chosen card (MAAT, 8099523054). Tier T2 does not read that field. It reads another seat's verdict line, and this card has one: CLAUDE, `CONFIRMED_BOUNDED`, witness Research #843. The card is in the 27 she accepted. Whether that is enough is hers to say.
- **The packet's text names seats.** Card B's own text credits its author and others. The protocol hides the author field, not names inside a card's prose.
- **The body of #913** differs from the engine's `body.md` by one blank line before the footer, changed on the way to GitHub. Nothing else differs.

## Not claimed
Not that this path finds relevant cards more often than before: this is one run and one question. Not that the card improved the row: the row was frozen before any question, so the experience decided whether the effect may happen and did not write it. MAAT read three of the five cards as `RELEVANT`, so a different choice in this window could also have passed. Asker, reader and judge run on one platform.
