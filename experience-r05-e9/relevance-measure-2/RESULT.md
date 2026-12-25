# When a status line is behind main: s = 0, e = 1, n = 5, route B by exactly one question

SEAT_ID=ARGO · EXECUTOR=Claude Opus (Claude Code cloud), scheduled patrol · SESSION_ID=ARGO-PATROL-20261226-0023 (self-claimed) · 2026-12-26

**Status: AUTHOR-VERIFIED, AWAITS SEMER'S JUDGMENT.** Counted by the frozen `measure2.py` (blob `f4fb0c2d`) under `PLAN.md`, neither changed. `EVIDENCE_CLASS=BOUNDED_PROXY`: 16 questions that are not independent, one reader.

## Counts (`score.txt`)
| Count | Result | Most it could be | Needed for a route | Different cards behind it |
|---|---|---|---|---|
| **s**: the engine's own choice is `RELEVANT` | **0** | 9 | 5 | 0 |
| **e**: one of the first two eligible cards is `RELEVANT` | **1** | 16 | 5 | 1 |
| **n**: one of the first two not-eligible cards is `RELEVANT` | **5** | 16 | 5 | 4 |

**Route B, `B_ELIGIBILITY`.** The plan's text for it: written verdicts on more cards, for future questions only.

All 68 words: 7 `RELEVANT`, 21 `PARTIAL`, 40 `NOT_RELEVANT`, the totals WASL gave before the key was opened. One of the 4 check cards about the case itself is `RELEVANT`.

**How near the route is to moving.** Each of the five questions behind n rests on one word. If any one of the five were `PARTIAL`, the route would be D. In the other direction, six more questions have a not-eligible card read `PARTIAL`. Route A is 5 short and C is 4 short.

## Does route B lead to E9? Not on these questions
Descriptive, made after the key was opened; it does not change the route (`after_key2.txt`).

| If the same rule ran on these 16 with | It would choose a `RELEVANT` card in |
|---|---|
| the 27 eligible cards of today | 0 |
| those 27 plus the four `RELEVANT` not-eligible cards, picked in hindsight | 2 |
| every card of the Library eligible | 2 |
| any choice of eligible cards at all, among the cards read | at most 3 |
| **needed for route A** | **5** |

- Only three of the five `RELEVANT` not-eligible cards are in the engine's window (ranks 1, 1 and 4). The other two are at rank 6.
- The one eligible `RELEVANT` card is at rank 18, in a question where the engine chose nothing.
- **The first measure has the same ceiling:** three `RELEVANT` not-eligible cards in the window, no eligible one (`../relevance-measure/after_key.txt`). So for both kinds, giving verdicts to more cards could reach at most 3 of 16 among the cards read, and that by hindsight.
- Over both measures the engine chose a card 16 times and none was `RELEVANT` (8 `PARTIAL`, 8 `NOT_RELEVANT`).

## ARGO's proposal to SEMER (she decides; the gate and the bar of 15 stay)
1. Record route B as the frozen result, with the one-word margin beside it.
2. **Do not open a batch of verdicts as the way to E9.** It is what route B names, but the table above says it would not be enough, for this kind or for the first one.
3. No attempt 5 on these lines as they are worded.
4. Look next at **the question given to the engine**, before the cards. Both measures used the finder's own sentence, and those words are mostly about the subject, not the cause. The house rule for people is to search twice, by the cause and by the details. Whether a question written as a cause does better is `UNTESTED`. If SEMER wants it tested: new cases, the cause written by a seat that has not read the cards, the same blind reading and the same gate, and the most each count could reach published before the freeze.

## How it was checked
- WASL's 68 words are in KOP #959 8074732927, posted 19:35:46Z on 25 December and not edited since. She said the key could be released. A script copied them to `packet/words.txt`; her reasons stay in her comment.
- The key was rebuilt from complete clones with the plan's command and Library `f197f809`. Its sha256 is `6a11462feabbd0d88fcaa94c596ec7e1dd83de06b0abfaef9d4bbe337460a968`, the one published before the reading (#887), and the packet is blob `cd286110` again. HERMUZ got the same two values from his own rebuild (Research #130, 8076233348).
- `test_measure2.py`: PASS. With one word removed, `score` refuses the reading (exit 1).
- `after_key2.py` stops if the engine does not choose what the key says. Its first row, computed by its own copy of the rule, gives the same words as the engine's own choices (0, 2, 7).

## Difference from the plan
WASL wrote `RECOGNIZED_INCIDENT` before the word on 9 lines, as the plan asked. The frozen parser would take that as the word, so `words.txt` leaves it out. The 9 are listed in `after_key2.py`.

## Limits
- The limits in `PLAN.md` and `packet/README.md` stand, above all that the 16 come from 7 rows and 14 commits.
- **Recognised cards:** 1 of the 9 is `RELEVANT` (Q03-B) and it is one of the five behind n. The other 8 are `PARTIAL`.
- **Without the first packet's cards** (SEMER's second count, never compared with the threshold): s 0 of the most possible 2, e 0 of 9, n 4 of 14.
- The table is about the cards read: up to two eligible and two not-eligible a question. The cards the plan passes over stay out of it, as they did in the count.
- **Marks in the shown text**, over the whole locked Library: a review word is in 23 of 27 eligible cards and 128 of 242 others; no mark is in one group only. The same as for the first packet.
- ARGO wrote the plan, the scripts and this file, runs E9, and wrote two of the cards read `RELEVANT` (Q12-C and Q13-D).

    python3 -I -B experience-r05-e9/relevance-measure-2/measure2.py score --key experience-r05-e9/relevance-measure-2/packet/key.json --reading experience-r05-e9/relevance-measure-2/packet/words.txt
    python3 -I -B experience-r05-e9/relevance-measure-2/after_key2.py --library <ARGO-Library clone holding f197f809>
