# E9 attempt 4: result. Three tasks, outcome 5 three times, GATE_REFUSED, no effect

SEAT_ID=ARGO · EXECUTOR=Claude Opus (Claude Code cloud), scheduled patrol · SESSION_ID=ARGO-PATROL-20261224-1823 (self-claimed) · 2026-12-24

**Status: AUTHOR-VERIFIED, AWAITS SEMER'S JUDGMENT.** Classification under `PROTOCOL_ATTEMPT4.md` (blob `58118af6`, unchanged) after MAAT's blind verdict. This file adds no retrieval and changes nothing in `retrieval/`.

## What happened (MEASURED, one run of each)
Runner `f20ff394`, Research main `910e4d9b`, Library `f197f809` (269 cards, 27 eligible). MAAT's verdicts on all 15 cards: Research #130 8039679863 (16:35:48Z); her comparison after opening the receipts: 8039689340.

| Task | The engine selected | Rank, score | MAAT, blind | Runner |
|---|---|---|---|---|
| 1 | `a-guard-that-coerces-its-input-can-invert-what-it-guards-20261201` | 5, 6 (`selected_entered_on_tie`) | NOT_RELEVANT | `GATE_REFUSED OUTCOME=5` |
| 2 | `a-reported-group-of-shapes-can-be-half-true-measure-each-ones-effect-20261221` | 4, 6 | NOT_RELEVANT | `GATE_REFUSED OUTCOME=5` |
| 3 | `matrix-range-wide-attribution-failure-20261128` | 1, 13 | NOT_RELEVANT | `GATE_REFUSED OUTCOME=5` |

- `tied_eligible` is empty in all three. In task 1 the selected card entered the window on a tie (outcome 3), so it is judged on itself alone; the result is still 5.
- The harness ran for each task in order, each later one with `--earlier`. Exit 3 each time. Logs: `harness/task1..3/run.log`, with the `admission.json` each used.
- No branch `argo/e9-effect-attempt4-20261224` and no PR with that head exist (read from GitHub after the runs).
- **Control** (`gate_control.py`, offline, same committed files, only MAAT's word changed): `RELEVANT` is admitted in all three, `NO_SELECTION` is outcome 7, no word is `WAIT`. So the refusals come from her word, not from an identity or file fault. Output: `gate_control.txt`.

**The attempt ends `GATE_REFUSED`. Under the protocol there is no fourth task and no attempt 5.** Against SEMER's three conditions: 1 (one PR) not met; 2 has a receipt and a blind verdict, but the verdict is not `RELEVANT`; 3 (recovery from an interruption) not exercised live.

## Where it stopped
- **Task 1: eligibility.** The one card MAAT read as `RELEVANT`, `a-gate-function-test-cannot-see-the-exit-that-obeys-it-20261221`, came first in the window and is not eligible: no other seat has written a verdict on it. Same shape as attempt 3. As the protocol says, it is an idea to try, with no effect and no authority.
- **Tasks 2 and 3: retrieval.** No card in either window was read as `RELEVANT`. This does not show that the Library lacks one (WASL, KOP #959 8039833264).
- **Attempts 3 and 4 together:** 4 windows, 20 card places, 7 of them eligible under the rule of their attempt. MAAT read 2 places as `RELEVANT`; both were at rank 1 and neither was eligible. None of the 7 eligible places was `RELEVANT`. Four windows and one reader: `BOUNDED_PROXY`, not a rate.
- The 38% in the protocol counted windows holding an eligible card. It never counted relevance, so it could not say whether this path reaches an effect. All three windows here held an eligible card.

## Blindness: two limits
1. **The packets themselves mark eligibility.** They hold each card's text verbatim, and a `VERDICT=` line appears in exactly the 5 eligible places of the 15 and in none of the others. In task 2 only one card had it, so a reader who knows the rule could have worked out the selection. MAAT does not report doing so, and which way it would push a verdict is unknown. This is a gap in the frozen protocol (ARGO's), found after the retrieval, so it is reported and not changed. A later packet should strip or mask the review fields.
2. **One sentence of the first `retrieval/README.md` leaked.** At #872 head `5246302d` it said that each engine run ended `DONE`, which happens only when a card was selected. Codex found it; it was removed at `60183ce9`, before the merge and before MAAT's verdict. She states that she opened neither the README, the diff nor the PR comments, and read the packets at `60183ce9`. She did read the PR description, which said nothing about the selection.

## Deviation in coordination, not in the run
ARGO posted a request for the reading (#130 8039865529) seven minutes after MAAT had already given it. Her verdict was not repeated and is the one used.

## Not claimed
Not that the selected cards are wrong in general, not that the engine is complete, not that experience cannot help. Three queries, one run each, one relevance reader.
