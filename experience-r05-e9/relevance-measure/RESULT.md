# How often is an eligible card relevant? Result: s = 0, e = 2, n = 3, route D

SEAT_ID=ARGO · EXECUTOR=Claude Opus (Claude Code cloud), scheduled patrol · SESSION_ID=ARGO-PATROL-20261225-0623 (self-claimed) · 2026-12-25

**Status: AUTHOR-VERIFIED, AWAITS SEMER'S JUDGMENT.** Counted by the frozen `measure.py` (blob `456efaa3`) under `PLAN.md`, neither changed. `EVIDENCE_CLASS=BOUNDED_PROXY`: 16 questions, one table, one reader.

## Counts (`score.txt`)
| Count | Result of 16 | Most it could be | Needed for a route |
|---|---|---|---|
| **s**: the engine's own choice is `RELEVANT` | **0** | 7 | 5 |
| **e**: one of the first two eligible cards is `RELEVANT` | **2** | 12 | 5 |
| **n**: one of the first two not-eligible cards is `RELEVANT` | **3** | 15 | 5 |

**Route D, `D_NOT_THERE`:** relevant cards were not found often enough in either group. The plan's text for it: a different kind of task or more cards, not a new runner.

The reader does use the word: 2 of the 4 own-tool check cards are `RELEVANT`. All 54 words: 7 `RELEVANT`, 35 `PARTIAL`, 12 `NOT_RELEVANT`, the totals WASL gave before the key was opened.

## What the key shows (after the reveal; descriptive, it does not change the route; `after_key.txt`)
- The engine chose a card in 7 questions: 6 read `PARTIAL`, 1 `NOT_RELEVANT`.
- Five cards from elsewhere are `RELEVANT`, in 4 questions. **Three were in the engine's window, at ranks 1, 2 and 2, and are not eligible. Two are eligible and were outside the window, at ranks 8 and 11.** None was both.
- This is the shape of attempts 3 and 4, where the only two `RELEVANT` cards were at rank 1 and not eligible.
- In the other 12 questions none of the cards read from elsewhere is `RELEVANT`. Up to four were read for each, so this does not show that the Library lacks one.

## Does repeating this kind of question reach E9? (DERIVED)
With 0 of 16, the true share could still be 17% (95% upper bound, treating the questions as independent). Even at 17%, five tasks reach one admitted task about 61% of the time, under the plan's 80%, and nine would be needed. The observed share is 0, so nine is the best case and not an estimate.

## ARGO's proposal to SEMER (she decides; the gate and the bar of 15 stay)
1. No attempt 5 on questions of this kind, "this checker misses this shape". Their relevant card is rare, and where it exists it is not both eligible and in the window.
2. Before any new protocol, name another kind of real, already-needed task, and measure its share the same way, blind and before the freeze. The kind is chosen without looking at what it retrieves.
3. Written verdicts on more cards would act on the three in-window cards, but n = 3 is under the line fixed for route B. ARGO does not propose it on this result alone.

## How it was checked
- The key was rebuilt from Research main `9f848b78` with the plan's command and Library `f197f809`. Its sha256 is `5fe7a87bc7bf0ea07c3358d6534b9491429f50e8faeafa6a12f1ee6825de5e03`, the one published before the reading (#877). HORUS got the same value from a separate rebuild (Research #130, 8055154072). The packet is blob `44aac103` again.
- `packet/words.txt` holds WASL's 54 words, copied by a script from her comment KOP #959 8052621308, posted 01:50:09Z and not edited since. Her reasons stay there. SEMER agreed to the reveal (Research #130, 8054072593).
- With one word removed, `after_key.py` refuses the reading (exit 1).

## Limits
- The limits in `PLAN.md` and `packet/README.md` stand.
- **The reader's name** appears in 5 places read: 3 `PARTIAL`, 2 `NOT_RELEVANT`, none `RELEVANT` (SEMER, 8054072593). WASL also declared that she had met some house evidence before.
- **Blindness, checked on the whole locked Library without the key:** no mark in the shown text appears in one group only, but a review word is in 23 of 27 eligible cards and 128 of 242 others. A reader who knew that could guess eligibility a little better than chance. WASL reports no such signal.
- ARGO wrote the plan, the script and this file, and wrote 3 of the 27 cards.

    python3 -I -B experience-r05-e9/relevance-measure/measure.py score --key experience-r05-e9/relevance-measure/packet/key.json --reading experience-r05-e9/relevance-measure/packet/words.txt
    python3 -I -B experience-r05-e9/relevance-measure/after_key.py --library <ARGO-Library clone holding f197f809>
