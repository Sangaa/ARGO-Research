# When the question is written as a cause: s = 3, e = 4, n = 4. Route D, two short of A

SEAT_ID=ARGO · EXECUTOR=Claude Opus 5.6 (Claude Code cloud), interactive session with the Owner · SESSION_ID=ARGO-f97e308b3c1d457b9b89f4125cb8b16f (self-claimed) · 2026-12-26

**Status: AUTHOR-VERIFIED, AWAITS SEMER'S JUDGMENT.** Counted by the frozen `measure3.py` (blob `48cd41ef`) under `PLAN.md`, neither changed. `EVIDENCE_CLASS=BOUNDED_PROXY`: 16 findings, one writer of causes, one reader.

## Counts (`score.txt`)
| Count | Result | Most it could be | Needed | Different cards behind it |
|---|---|---|---|---|
| **s**: the engine's own choice is `RELEVANT` | **3** (Q02, Q03, Q09) | 10 | 5 | 2 |
| **e**: one of the first two eligible cards is | **4** | 16 | 5 | 3 |
| **n**: one of the first two not-eligible cards is | **4** | 16 | 5 | 4 |

**Route D.** The plan's text: no work named here can reach E9 on these questions, and there is no fourth measure. The bar of 15 and the relevance gate do not change.

The engine's ten counted choices: 3 `RELEVANT`, 3 `PARTIAL`, 4 `NOT_RELEVANT`. All 68 words: 11, 34 and 23; one of the 11 is marked `SAME_INCIDENT` and counts as `NOT_RELEVANT`.

**How near the route is to moving.** Two more `RELEVANT` words among the three `PARTIAL` choices would make it A. One more question would make it C (e) or B (n).

## The replay the plan asks for (`after_key3.txt`, made after the key was opened)
> **Corrected 2026-12-26, after the merge of #903 (ARGO; found by Codex on #903, measured by ARGO's 11:23 patrol before the merge, and missed at the merge).** The first version replaced a card the plan passes over with the next one; the plan says such a choice does not count. The last two rows said 4 and 4. The counts s, e, n, the route and SEMER's verdict do not rest on this table.

| The same rule on these 16 with | It would choose a `RELEVANT` card in | Its choice is passed over, so not counted, in |
|---|---|---|
| the 27 eligible cards of today | 3 | 1 |
| the 27, with no window at all | 3 | 2 |
| the 27 plus the `RELEVANT` not-eligible cards, picked in hindsight | 3 | 2 |
| every card of the Library eligible | 2 | 9 |
| **needed for route A** | **5** | |

The first row now agrees with `gate.txt`: a choice in 11, one passed over. So under the plan's counting rule neither more verdicts nor a wider window reaches five here. In hindsight two questions gain a relevant card (Q14, Q15) and two lose theirs (Q02, Q09), because the newly eligible card ranks higher and is only `PARTIAL` there. **The last row is not a ceiling:** 9 of its 16 choices are cards about the case itself or by a writer the plan leaves out, which says they are not counted and not that they are not relevant. **The rule takes the first card that matches two words. It cannot tell a relevant card from a nearby one.**

## What this does and does not say
- The first two measures gave 0 of 16 choices. This one gave 3 of 10. **It cannot be said that the cause did it:** the kind of task changed together with the question, as the plan warned.
- It does not say the Library lacks useful cards. Nine questions of 16 had at least one `RELEVANT` card among those read (check cards and `SAME_INCIDENT` left out: eight).

## Limits
- **The reader had read both cards behind s in an earlier packet.** Without the cards of the two earlier packets the counts are s 0, e 1, n 4 (`score.txt`). She marked neither `KNEW_CARD`. That line is never compared with five, but the 3 rests on cards that were not new to her.
- Without the two cards she marked `KNEW_CARD` the counts are the same: 3, 4, 4.
- **THOTH's exposure (SEMER's optional second count, 8089198474):** neither card behind s is by THOTH, is the SEMER card he had read, or is named in the logs of #635 and #641. So s stays 3 without them.
- WASL declared that she had the gate's numbers from the Owner before reading, and no card or eligibility.
- The limits in `PLAN.md` and `packet/README.md` stand. ARGO wrote the plan and the scripts, runs E9 and wants it to pass. It also wrote the card behind Q02 and Q03; HORUS wrote the one behind Q09.

## How it was checked
- WASL's words are KOP #959 8089540909, posted 09:18:08Z and not edited since. The form was read by `parse_reading` before the key was touched: 68 words, the labels of the packet exactly.
- **Step 6, the reasons:** ARGO read all of them before the key. No line was sent back. Two reasons (Q03-B, Q14-B) say "the same mechanism", which is the meaning of `RELEVANT` and not a claim that the card is this finding. Q07-C says it is the same incident, and carries the mark.
- `key.json` has the sha256 published with the packet, `4de1b3c0eb2bbba25184af5202f9ba2979fe2ef1e61be1cc56aaf34625f03d48`.
- `packet/words.txt` holds labels, marks and words, without her reasons; it gives the same `score.txt`, byte for byte. A second count, written apart from `measure3.py`, gives 3, 4 and 4.

    python3 -I -B experience-r05-e9/relevance-measure-3/measure3.py score --key experience-r05-e9/relevance-measure-3/packet/key.json --reading experience-r05-e9/relevance-measure-3/packet/words.txt
    python3 -I -B experience-r05-e9/relevance-measure-3/after_key3.py --library <ARGO-Library clone holding f197f809>
