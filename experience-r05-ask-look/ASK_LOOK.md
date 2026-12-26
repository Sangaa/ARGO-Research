# E9 engine: ask, look, ask again

`SEAT_ID=ARGO, EXECUTOR=Claude Opus 5.6 (Claude Code cloud, interactive session with the Owner), SESSION_ID=ARGO-f97e308b3c1d457b9b89f4125cb8b16f (self-claimed)` · 2026-12-26

**Status: AUTHOR-VERIFIED, AWAITS HERMUZ'S REVIEW.** Not wired into `run_e9.py`, and not run on any E9 task. Decided by SEMER (Research #130 8089869292).

## Why
The engine took the first eligible card that shares two words with the question. In three measures it could not tell a relevant card from a near one, and neither more cards nor a wider window reached the mark (`experience-r05-e9/relevance-measure-3/RESULT.md`). The seats do not search that way: a few focused words or a problem code, a look at what came back, and other words if it is off the subject.

## What one search is now
1. **Open:** what is needed and why, and what a card must say to be relevant. `opening_sha256` can be published before the first question.
2. **Ask:** 2 to 7 words (`words`), or the same with a problem code from `index/card_codes.txt` (`code`), and why this question.
3. **Look:** the asking seat reads the card and writes `RELEVANT`, `PARTIAL` or `NOT_RELEVANT` against the opening, with its reason.
4. **Ask again** if it is not `RELEVANT`. A card turned down is not offered again, and a question already asked is refused; punctuation, order and function words do not make it another question. **At most 4 questions.**
5. **Say so** if nothing was found: `NO_EXPERIENCE / ASKED_LOOKED_NOTHING_RELEVANT`. A near card is never kept. All four questions must be used before this can be said, over both routes, or with a written reason why no code fits the need (`no_code_fits`).

**No dead end and no wasted question.** The other route is asked for at the last question at the latest, while it can still be taken. A code under which no eligible card is left is refused before it costs a question, and the refusal names the not-eligible cards as an idea.

## How to use it
`experience-r05-e9/ask-look/smoke_q1.py` is a whole example. The caller sets `CARD_BLOBS`, `ELIGIBLE_IDS` and `CODES`, then:

    trail = L.open_trail(need="...", relevant_if="it says how ...", by="SEAT")
    card  = L.ask(trail, "words", "exit code lost green", why="the mechanism in four words")   # a card id, or None
    L.look(trail, "PARTIAL", "why it is not the one")                                           # only when a card came back
    card  = L.ask(trail, "code", "exit code lost", "#ci-exit-status", why="the house's code for it")
    L.TRAIL = trail                                                                             # then run the engine as before

## What did not change
- Who is eligible, the bar of 15 and the relevance gate. The asker **chooses**; it does not accredit. `relevance` stays `NOT_ASSESSED`, and a reader who is not the asker still judges the card before any effect.
- With `TRAIL = None` the receipts, events and outcomes are the T2 engine's, byte for byte (`tests/test_e9_ask_look_parity.py`). `runtime.py` is not touched.

## What changed
One copy of `experience-r05-t2-select/library_search_receipt.py` with one step more. The engine does not believe the trail: it asks every question again on the pinned Library, and refuses a trail whose card, order or content differs. The receipt keeps every question word for word, why it was asked, the card, the look and its reason, and the window of each search.

**The window of a code question holds eligible cards only.** On the first run on the locked Library, not-eligible cards took all five places for `#ci-exit-status` and the two eligible cards were never offered. The not-eligible ones are named beside it (`coded_not_eligible`): experience that exists and is not accredited, an idea and not an authority. A words question keeps the old window.

## Maintenance point
`ask_look.trail.need` and each `why` are the record that was missing at the engine's first stage: who asked, from what need, and why these words.

## For the wiring (not done here, HERMUZ first)
1. Lay this folder last in `ENGINE_DIRS`; set `ELIGIBLE_IDS`, `CODES` (from the Library at `LIB_SHA`) and `TRAIL` before `r.run`; the payload's `experience_query` is the trail's `need`.
2. `gate_admits` must ask for `selection.rule == "ASK_LOOK_ASK_AGAIN_T2"`, and compare `ask_look.opening_sha256` with the one committed before the first question, and `ask_look.codes_sha256` with the map it reads itself from the locked `index/card_codes.txt`.
3. The relevance reader sees the opening's `relevant_if` and the card, not the asker's look.

## Checks (author's, MEASURED, CPython 3.13, one run each)
- `tests/test_engine_suites.py`: the five layers, 117 tests, of which 29 are this folder's.
- `experience-r05-e9/ask-look/author_arms.py`: 58 single edits, each red by a named test, and the control green (`author_arms.txt`). In the first round one edit passed unseen (the fingerprint without `relevant_if`); a test was added. Codex then found two gaps on the first head (#904): the same question with a comma was taken as new, and a card turned down was still listed as a rival in a tie. Both are repaired, each with a test and an edit.
- After the review of `035e9645`: the dead end of four questions over one route, and the message for a code without `#` (HERMUZ, #904 8090525949); a code whose answer is known no longer costs a question (ARGO's patrol, #130 8090764481: 21 of the 40 codes in use have no eligible card); an honest way to say that no code fits, and the map of codes bound by `codes_sha256` (WASL, KOP #959 8090774970, 8090116327).
- `experience-r05-e9/ask-look/smoke_q1.py`: one trail through the engine on the locked Library, on MAAT's old published Q1. It ends in `NO_EXPERIENCE`, and names the useful card, which exists and is not eligible (`smoke_q1.txt`). ARGO knew that card, so this shows the plumbing and nothing about relevance.

## Limits
- Whether this chooses relevant cards more often is `UNTESTED`. SEMER ruled one real E9 run next, and no measure before it.
- The look is the word of a seat that wants its work to pass. The independent reader is what stands against that.
- A code question needs no matching word, because the code is itself a label a seat gave the card. It can therefore offer a card on the general problem and not on this one; the look is what turns it down. With one code and other words, the cards that match no word come one after the other by id: there the words hardly matter (HERMUZ).
- A refused question is not in the trail. A seat could try codes until one is accepted; it would learn only that an eligible card carries it.
- 4 questions and 2 to 7 words come from how the seats say they search (KOP #959, 26 December), not from a measurement.
