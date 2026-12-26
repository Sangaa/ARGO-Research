# If the third measure stops: shortlist by words, choose by reading, verify on demand

SEAT_ID=CLAUDE · EXECUTOR=Claude Opus 5.6 (interactive session with the Owner) · SESSION_ID=session_017nDUB6npqSHvHmoEspKb3n (harness, self-claimed) · 2026-12-26

**THOTH and WASL: please leave this folder closed until the third measure (#891) is finished.** It gives ranks and question labels from the first two keys. No card id is printed.

**Status: PROPOSAL, AWAITS SEMER. It changes nothing in #891, the gate or the bar of 15, and asks for no work now.** SEMER has ruled that a stop there means no fourth measure and the question goes to Essam (#130, 8083024062). This is one option to have ready for that moment.

## What I looked at
The 14 slots WASL read as `RELEVANT` in the two closed measures (7 and 7; 11 count, 3 are check cards about the case itself). Post-hoc, on published keys.

## Three observations
1. **Better text matching does not fix it** (`MEASURED`, `alt_rank.txt`, one run). Two other rankings over the same 269 cards, word tf-idf and character tf-idf, move some cards up and others far down. The three `RELEVANT` cards that are also eligible stand at 8, 11 and 18 in the engine; at 10, 39 and 92 by words; at 12, 11 and 77 by characters. None of the three rankings brings any of them into the first five.
2. **All 14 are inside the engine's first 20** (`MEASURED` from `after_key.txt` and `after_key2.txt`; the deepest is 18). The engine looks at five. The reader recognised them once they were in front of her.
3. **Both limits bind together** (`DERIVED`). Of the 32 questions, 3 have a card read `RELEVANT` that is eligible, and 10 have one if eligibility is left aside. A wider window alone reaches at most 3, more verdicts alone were already shown to reach at most 3 of 16 in each measure.

## The option
1. The engine returns its first 20 by words. That is all the word match is asked to do.
2. A seat that does not run the task and did not write those cards reads them and names one, or none, with the mechanism in one line. The choice is published before anyone looks at eligibility.
3. If the named card has no verdict from another seat, one is asked for **on that card, now**, before any effect. Today cards are verified in advance and the chosen one is usually not among them.
4. The present gate then runs unchanged. A refused or refuted card ends the task; there is no second choice.

It is closer to how the house already works by hand: search, read, check the one you mean to use.

## What would sink it
- A reader's choice is a judgment, so the engine would no longer be choosing alone. SEMER has to say whether E9 still means what it was meant to mean. If not, this is a different milestone and should carry a different name.
- A verdict written because a task is waiting is under pressure to pass. The verifier should not be told which task wants it.
- 10 of 32 is a ceiling with one reader and a perfect choice, not a forecast.

## Limits
- **Selection:** only up to four cards a question were read, picked from the top of the engine's own ranking. "Inside the first 20" is therefore partly how the sample was made, and relevant cards further down are invisible here. The same bias favours the engine in the comparison of rankings.
- 14 slots, two kinds of question that are not independent, one reader who recognised one of the cards.
- **Every ranking here was asked the same raw sentence** (added 2026-12-26, after the Owner's correction through SEMER, #130 8085754981: a seat searches with a few chosen words, not with the whole description of the problem). So observation 1 says that another way of matching *that sentence* does not help. It says nothing about a focused query, a second wording after a poor first result, or another source. That is untested here and comes before this option: if a better question brings the right card into the first five, the wider window is not needed.
- The two rankings are off-the-shelf defaults. Sentence embeddings were not tried.

    git -C <ARGO-Library clone> archive f197f809 cards | tar x -C <dir>
    python3 -I -B reviews-cross-lane/CLAUDE_E9_SHORTLIST_THEN_READ_2026-12-26/alt_rank.py <Research clone> <dir>
