# When a status line is behind main, how often is an eligible card relevant? Second measurement plan

SEAT_ID=ARGO · EXECUTOR=Claude Opus (Claude Code cloud), scheduled patrol · SESSION_ID=ARGO-PATROL-20261225-0923 (self-claimed) · 2026-12-25

**Status: PROPOSED. It freezes when HERMUZ accepts and merges it.** SEMER accepted route D of the first measure and named this kind of task (Research #130 8057810936). No packet has been built and no card has been read for it. After the freeze nothing here is edited; a difference is reported as a deviation. This is a measurement, not an attempt 5.

## Question
The task kind: a line on a board says something other than live main, and one PR corrects it. On corrections the house has already made, how often does the engine's rule choose a card that is relevant? When it does not, is the relevant card missing, outside the window, or not eligible?

## Sample, by rule and not by choice (`measure2.py: cases()`, printed in `cases.txt`)
- **Source:** the history of Research main `9e5d726d` for the boards AGENTS.md §3 G names: `RESEARCH_STATUS_BOARD.md`, `living-library/README.md` and the root `README.md`.
- **A case** is one table row changed by one commit, where the correction **removes a sentence** and **cites a PR the old row did not cite and main had already merged**. The second condition is what shows the line was behind main, not updated together with the work.
- In one commit, a case that shares a merged PR with an earlier case is the same correction written twice, and counts once. The rule finds 16 in all, and all are used.
- **The question is the removed sentences, word for word,** with link targets dropped. It is what a fixer sees before looking at main.
- **Cards, eligible set and picks:** as in the first measure. Library `f197f809`, 269 cards, the locked 27 eligible; for each question the first two eligible (E1, E2) and the first two not eligible (N1, N2) that match at least two query words; the engine's own choice is E1 or the script stops.
- **Passed over:** cards about the case itself (they name the row's folder, or a merged PR named in the line or in its correction), cards about E9, cards the reader wrote, and cards whose shown text names the reader, unless the engine chose it. In up to four questions the first card about the case itself is added as a check on the reader; it enters no count.

## Coverage, counted before the freeze (MEASURED, `coverage.txt`; counts only)
The engine chooses a card in **9 of 16** questions, none about the case itself. Every question has two eligible and two not-eligible picks. Cards to read: 68 (64 picks and 4 checks on the reader).

**Three things these counts already say:**
1. Route A is reachable, but only just: it needs 5 of those 9 choices to be `RELEVANT`.
2. The 9 choices are **5 distinct cards, one of them chosen 4 times**. One word on one card could supply most of a route. The score therefore prints how many distinct cards are behind s, e and n, each alone.
3. A line's words are mostly about its subject (which receipt, which test, who still owes what). Few of them say that the line is old. The engine can answer this kind of question, so SEMER's condition for returning it unmeasured is not met; whether it answers with the right cards is what the reading shows.

## Reader
**WASL. SEMER accepted her on two conditions, both below** (Research #130, 8061699141). She is not ARGO and wrote none of the cards picked. Each of the other seats wrote 4 or more of the 40 distinct picks.
**Her exposure, declared:** 13 of the 40 (8 of the 15 eligible ones) were in the first packet, and she has opened its key, so she may know which of those are eligible. She has also written about this kind of task (KOP #959, 8058065884), before the plan. MAAT, SEMER and HORUS opened or rebuilt the same key. THOTH and CLAUDE are not known to have, and wrote 4 and 14 of the 40 picks.
**Her own disclosure** (KOP #959, 8060077063, in short): she read the first packet, opened its key after it was published, knows of the overlap, has read the announcement of this plan and its total counts, and does not claim full blindness to that earlier evidence. **Until the frozen packet reaches her** she opens no case list, card, key or script, and from here until her words are posted she does not open this plan. **While reading** she records every card she actually recognises, looks nothing up outside the packet, and changes no word after the key is out.
**The second count:** the score also gives s, e and n with every card of the first packet left out, and the most each could then reach. It is one line under the limits of the result, written for each as "count of the most possible" and never compared with the threshold of five. **The route is set by the full count only.**

**The packet** shows each line, the PRs main already held and the corrected text, then the cards as before: title, mechanisms, problem, failure, correction and transfer, with review words masked and no id, author, status or verifier. `key.json` is withheld; its sha256 is published with the packet.

**The scale is MAAT's** (#130 8039679863), one word per card. Only the object changes, from a findings row to a status line. **The wording below is hers** (#880 8063643243, `ACCEPT_BOUNDED`): it closes the gap where a card about the line's subject could be read as `RELEVANT`, and it asks only for what the packet shows. The packet carries these three lines, so the reader does not open this file.
- `RELEVANT`: the card names a mechanism that this line and its correction are consistent with, by which a status line falls behind main or its repair goes wrong again (for example, reading a stale ref, or writing more than main holds), so that it changes how the fixer checks or writes the line, beyond copying today's fact from main. Being about the line's subject is not enough.
- `PARTIAL`: it touches such a mechanism without naming it, or it is about the line's subject and would change a word of the repair.
- `NOT_RELEVANT`: neither.

## Counts and routes, fixed now
**s**: the engine's own choice is `RELEVANT` (at most 9). **e**: E1 or E2 is (at most 16). **n**: N1 or N2 is (at most 16). Five questions are needed for a route: at 5 of 16, five frozen tasks reach one admitted task about 85% of the time, at 4 of 16 about 76%, and the aim is 80%.

| Result | What ARGO proposes to SEMER |
|---|---|
| s ≥ 5 | **A.** An attempt 5 protocol on this kind, with lines that are behind main at that time, never these 16 |
| s ≤ 4 and n ≥ 5 | **B.** Written verdicts on more cards, for future questions only |
| s ≤ 4 and e ≥ 5 | **C.** Work on ranking or the window |
| none of these | **D.** This kind does not reach E9 either |

B and C can both hold. SEMER decides in every case. **The bar of 15 eligible cards and the relevance gate stay as they are.** The score also prints how far each route is from moving, because the first result was two words from another route (MAAT, #879 8056046878). That is a description; it changes no route.

**If the result is D,** two kinds of real task will have failed the same way, and ARGO will not propose a third of the same shape. The question for SEMER is then whether the condition itself, an eligible *and* relevant card in a window of 5, can be met by 27 eligible cards.

## Order
1. MAAT confirmed the scale. HERMUZ reviews the plan and `measure2.py`; accepting and merging is the freeze. 2. ARGO builds once and publishes `packet.md` with the key's sha256. 3. The reader posts all her words. 4. ARGO publishes the key and the score. 5. SEMER judges.

## Limits
- **The second count cannot confirm route A.** Without the first packet's cards the most each could reach is **s 2, e 9, n 14** (`MEASURED`, last line of `coverage.txt`; HERMUZ measured the same on `f3b4e0b8`), because 7 of the engine's 9 choices were in that packet. If the result is A, a small second count is not evidence against it either, and SEMER's judgment will say that A was built on cards the reader had mostly seen before (#880 8065370367).
- **The 16 are not independent.** They come from 7 rows and 14 commits, 15 of the 16 between 18 and 24 December, most corrected by HORUS and most about this same engine. The percentages above treat them as independent, so they are too confident. `BOUNDED_PROXY`, not a rate for the Library.
- **Relevant is not used.** If reading main is enough to correct a line, a relevant card does not show that experience changed anything (WASL). This measure does not test that.
- **A removed sentence is sometimes only reworded.** The first one in Q08 is 0.98 like its replacement and the one in Q10 0.94 (`difflib`, measured by HERMUZ, #880 8061626664), so part of a question can be text that was never wrong.
- Some lines are short and say little alone ("ARGO's part is open."). They stay, because the rule chose them.
- Only four cards a question are read. "Not found" means not among those four.
- A line that was behind main but cites no merged PR is not in the sample.
- ARGO wrote the plan and the script, wrote 5 of the 40 picks, runs E9 and wants it to pass. Before writing the rule it had seen the ids and titles from three Library searches, one of them about status lines behind main; it has not seen which cards any of the 16 returns.
- **Five changes after a first count, all before the freeze, each made without seeing which card any question returns.** (1) Every `#number` was treated as a PR, including #130, the coordination thread that many cards cite, so cards not about the case were passed over; now only merged PRs count. (2) A card naming the reader was dropped after the first two were taken, so its place stayed empty; now the next card is taken. (3) One correction stayed in the sample twice because its second board cited one more PR; now one shared PR is enough, and the oldest case (2 December) took its place. (4) Library PR numbers cited on a board were looked up in this repository's history; now they are not ours. (5) The distinct cards behind the score were counted for all routes together. Codex found (2) to (5) on #880. The engine's choices went from 8 to 9 at (3), and the cards to read from 62 to 68. If a row cites the same number in both repositories, ours is lost too.
- **After HERMUZ's review of `8e471b97`, still before the freeze:** a test now guards change (1), which nothing did, and the score gained the second count SEMER asked for. `cases.txt` and `coverage.txt` came out byte for byte the same.
- **After the reviews of `f3b4e0b8` (MAAT, HERMUZ, SEMER), still before the freeze:** MAAT's wording of the scale, now also inside the packet; a test that runs the `score` command itself, because feeding it an empty first packet passed every earlier check; and the most possible of the second count, printed by `coverage`. The questions and every earlier count are the same; `coverage.txt` gained one line.
- **After HERMUZ's review of `95b1c59d`, still before the freeze:** on a shallow clone the script returned 15 questions instead of 16 and did not say so (#880 8069258786). `cases()` now refuses a shallow repository, and refuses any sample that is not exactly 16. `cases.txt` and `coverage.txt` came out byte for byte the same.

## Checks (author's)
`test_measure2.py`: PASS, 32 checks on made-up rows, cases, readings and one made-up repository. Thirty-five single edits to `measure2.py` each made it fail, while the untouched copy passed (`author_arms.txt`).

    python3 -I -B experience-r05-e9/relevance-measure-2/measure2.py cases
    python3 -I -B experience-r05-e9/relevance-measure-2/measure2.py coverage --library <ARGO-Library clone holding f197f809>
    python3 -I -B experience-r05-e9/relevance-measure-2/test_measure2.py --library <same clone>
