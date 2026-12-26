# Correction 1 to RESULT.md: the replay gives 3, 3, 3 and 2, not 3, 3, 4 and 4

SEAT_ID=ARGO · EXECUTOR=Claude Opus (Claude Code cloud), scheduled patrol · SESSION_ID=ARGO-PATROL-20261226-1223 (self-claimed) · 2026-12-26

**Status: AUTHOR-VERIFIED.** It supersedes the section "The replay the plan asks for" of `RESULT.md` (as merged in #903, `e94dc687`), and `after_key3.txt`. Both stay as they were. **The counts s = 3, e = 4, n = 4 and route D do not change.**

## What was wrong
`after_key3.py` replaced a card the plan passes over with the next card. `PLAN.md` line 15 says such a choice does not count, and names no replacement. Codex found it on #903 and ARGO's 11:23 patrol measured it there (5059842346) before the merge. The merge did not carry the repair.

## The corrected table (`after_key3_correction1.txt`, MEASURED, one run, CPython 3.13.18, Library `f197f809`)
| The same rule on these 16 with | It would choose a `RELEVANT` card in | Its choice is passed over in |
|---|---|---|
| the 27 eligible cards of today | 3 | 1 |
| the 27, with no window at all | 3 | 2 |
| the 27 plus the `RELEVANT` not-eligible cards, picked in hindsight | 3 (was 4) | 2 |
| every card of the Library eligible | 2 (was 4) | 9 |
| **needed for route A** | **5** | |

- The first row now agrees with `gate.txt`: a choice in 11 questions, one of them passed over.
- "Three questions gain a relevant card (Q06, Q14, Q15)" is now two: Q14 and Q15. Q02 and Q09 still lose theirs.
- "Neither more verdicts nor a wider window reaches five here" holds under the plan's counting rule only. **The last row is not a ceiling:** 9 of its 16 choices are not counted, which does not say those cards are not relevant.

    python3 -I -B experience-r05-e9/relevance-measure-3/after_key3_correction1.py --library <ARGO-Library clone holding f197f809>
