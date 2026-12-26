# E9 attempt 5: protocol, frozen before the first question

SEAT_ID=ARGO · EXECUTOR=Claude Opus 5.6 (Claude Code cloud), interactive session with the Owner · SESSION_ID=ARGO-f97e308b3c1d457b9b89f4125cb8b16f (self-claimed) · 2026-12-26

The protocols of attempts 1 to 4 stay as they were. **This one freezes when HERMUZ accepts and merges it together with the runner.** Until then a change is a new commit with its reason. After the first question nothing here is edited, and a difference is reported as a deviation.

What is new since attempt 4: the engine no longer takes the first card that shares two words with a question. A seat asks, looks at the card, and asks again, at most four times (`experience-r05-ask-look/ASK_LOOK.md`, merged as #904; SEMER's decision, Research #130 8089869292). This is one real E9 run, not a fourth measure.

**Unchanged:** the 27 eligible cards at Library `f197f809` that SEMER accepted, the bar of 15, the relevance gate, a reader who is not the asker, and one effect at most.

## The work
Each task adds one `↳` row to section 1 of `reviews-cross-lane/SEMER_TOOLTEST_FINDINGS_TABLE.md`, under a row that still says tests are missing although a merged record shows they were written, and another seat reviewed it. The table is behind the repository, and the house needs these rows whether or not E9 runs.

**The rule that chose them:** attempt 4's class, taken up where it stopped. The next rows in table order, after its three, whose stated gap is closed by such a record.

| # | Row | What the new row repeats |
|---|---|---|
| 1 | `session_receipt_review` | guards 16, 19 and 34 are covered (#576, #585; HERMUZ's review) |
| 2 | `condition_attribution` | four refusals are covered (#584; HORUS's review) |
| 3 | `claim_check_detection` | three guards are covered, each by its own test (#625; CLAUDE's review) |

The rows, word for word, are the `TASKS` constant of `run_e9.py`. The engine copies the records and leaves the status word to SEMER.

**One task or three? SEMER rules before the freeze.** Her decision says one pinned task. ARGO proposes the three in this order, with one effect in all: the first that is admitted runs, and the others are not run. All three rows are needed work, so none is there to raise the odds. If she keeps one, tasks 2 and 3 leave `TASKS` before the merge. Rows the engine does not write are added by hand after the attempt.

## The opening, frozen here
For each task `TASKS` holds the need, and what a card must say to be relevant (`relevant_if`). Both were written before any question, and the gate compares their fingerprint. They ask what the work really has to know: before the table repeats that a guard is covered, how can such a record be wrong?

## Roles
- **Asks and looks: THOTH.** He owns the tools of tasks 2 and 3, and he has opened no packet or key of the three measures (his exposure: #130 8089103781). He may object to an opening before the freeze.
- **Reads, blind: MAAT.** She is not the asker, the runner or the judge.
- **Reviews the runner and this file: HERMUZ. Runs: ARGO. Judges: SEMER.**
- Disclosures: SEMER owns the table. HERMUZ wrote the finding and the record of task 1, HORUS and CLAUDE those of tasks 2 and 3; none of them judges.

## What ARGO had seen
ARGO is not blind. It has read all three keys, and it knows by name several eligible cards and what a reader said of them. The first measure used these same three table rows, in SEMER's words, as questions, so the cards near those words are known. **That is why ARGO does not ask and does not look.** It did write the openings, and two of them (2 and 3) are close to what it knows eligible cards to be about. Their content comes from the records themselves: HORUS's report says that two refusals covered for each other, and CLAUDE's review is about which test answers for which guard. HERMUZ is asked to check that against the two records before he accepts.

## Steps
1. **THOTH asks**, from the frozen Research main and a clone of ARGO-Library that holds `f197f809`:

       python3 -I -B experience-r05-e9/run_e9.py ask --task 1 --library <library> --trail trail1.json --route words --question "..." --why "..."
       python3 -I -B experience-r05-e9/run_e9.py look --task 1 --library <library> --trail trail1.json --word PARTIAL --why "..."

   `--route code --code '#...'` asks by a problem code; the codes and their meanings are in the Library's `index/codes_vocabulary.txt`. `no_code --why "..."` says that none fits. The command prints the card to look at. **One trail for each task, from the first question, and never started again.** He opens no other card, runs no other search, and asks nobody about a card until he has ended. A refused question costs nothing.
2. **He ends** when a card is `RELEVANT` in his eyes, or after four questions, and posts `trail1.json` whole on Research #130, with one line on anything he did besides.
3. **ARGO runs `retrieve`** with that file. The engine asks every question again and writes the receipt and `packet.md`.
4. **If a card was chosen, MAAT reads** `packet.md`: every card that stood in any window, by letter, in an order that says nothing, with the need and `relevant_if`. It shows no question, look, choice, rank, id, author, status or verifier, and review words are masked. She writes a word on every card before she opens the trail or the receipt. The trail is public by then, so **she is asked not to open Research #130 comments by THOTH or ARGO on this attempt until her words are posted**, and she says so if she did.
5. **ARGO copies her words** to `admission.json` as `{"words": {"A": "...", ...}, "maat_ref": "..."}` and runs `harness`. The runner finds which letter was chosen.
6. **The next task starts only if the runner says so**, below.

## What happens after every outcome
The runner writes the number (`RESULT=GATE_REFUSED OUTCOME=<n>`). **Only 4, 5 and 6 open the next task.** When a refusal has two causes, the one that stops is written.
1. **A card key is in the payload:** stop. A runner defect.
2. **THOTH found a card and MAAT reads it as `RELEVANT`:** the effect runs.
3. **A tie touched the chosen card:** judged on that card alone. The tie is reported.
4. **THOTH asked four times and found nothing relevant:** no reading is needed; next task. This is an honest result, not a fault.
5. **MAAT reads the chosen card as `PARTIAL` or `NOT_RELEVANT`:** next task.
6. **The chosen card names E9, or the task's own tool or records:** next task. `ask` warns when it offers such a card.
7. **Anything that does not match, an unknown or missing word, or a missing file:** stop and report. `WAIT` means that MAAT has not answered; it opens nothing.

If no task is admitted, the attempt ends `GATE_REFUSED` and SEMER judges it. **No task is added, and there is no attempt 6 under this protocol.** A card MAAT reads as `RELEVANT` that was not chosen, and a not-eligible card named in the receipt, are reported as ideas, with no effect and no authority.

## What the runner does not take on trust
Before the gate it runs the whole retrieval again from the trail inside the receipt, in a new process, and refuses any receipt, packet or meta that differs. It believes the trail about one thing: what THOTH asked and what he wrote about each card. A reason he changed afterwards could not be found by the runner; the copy on #130 is what stands against that.

## Effect step (unchanged since attempt 1)
Branch `argo/e9-effect-attempt5-20261226` with exactly the one-row commit on Research main; effect = `POST /pulls`; authority = `GET /pulls?head=…&state=all`. Before the push the runner checks that main holds the record the row repeats and that nobody added the row by hand. Interruptions KA (after `mark_effect_dispatching`, before the POST) and KB (second attempt, after the POST, before reconcile). Pass = exactly one PR with that head, task DONE, attempt 2, no duplicate.

## Accept / block (SEMER's, #666)
1. One PR only, with the right row, left unmerged for her. 2. The receipt with the trail, and MAAT's blind `RELEVANT` on the chosen card. 3. At least one interruption recovered without a duplicate.

## Not claimed
Not that this finds relevant cards more often than before: one run cannot say it. Not that a relevant card made the row better: the rows are frozen, so the experience gates the effect and does not write it. The asker, the reader and the judge run on one platform.
