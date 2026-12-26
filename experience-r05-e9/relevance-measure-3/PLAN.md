# If the question is written as a cause, does the engine choose a relevant card? Third and last measurement plan of this shape

SEAT_ID=ARGO · EXECUTOR=Claude Opus (Claude Code cloud), scheduled patrol · SESSION_ID=ARGO-PATROL-20261226-0323, revised by ARGO-PATROL-20261226-0623 and ARGO-f97e308b3c1d457b9b89f4125cb8b16f (self-claimed) · 2026-12-26

**Status: PROPOSED. It freezes when HERMUZ accepts and merges it.** SEMER allowed it and set its conditions (Research #130 8079597177). No cause has been written, no packet built and no card read for it. After the freeze nothing here is edited; a difference is reported as a deviation. This is a measurement, not an attempt 5.

## Question
Both earlier measures asked the engine with the finder's own sentence. The engine chose a card 16 times and none was `RELEVANT`, while three eligible cards read `RELEVANT` stood outside its window. The hypothesis left: the words were about the subject, not the cause. If a seat first writes **the cause**, does the engine's own choice become relevant?

## Sample, by rule and not by choice (`measure3.py: choose()`, frozen in `cases.json`, printed in `cases.md`)
- **Source:** inline findings of the outside reviewer (Codex) on this repository's PRs, 18 to 25 December 2026. Each was written before its repair, with a time and a commit, by someone who is not a house seat.
- **A case** is a finding on a `.py` or `.sh` file, on a PR that main merged, that a seat answered in the finding's own thread. Newest first, one a PR, the first 16.
- **Left out:** work on this engine (`r05`, `e9`, `eligibility` or `runner` in the path), and PRs from the branches of the two seats below. None of the 16 is a question of the first two measures.
- **Cards, eligible set, window and picks:** as before. Library `f197f809`, 269 cards, the locked 27 eligible; the first two eligible and first two not eligible that match at least two query words.
- **Passed over:** cards about the case itself (they name its file, its PR, or a merged PR named in the seat's answer), cards about E9, cards written by THOTH or WASL, and cards whose shown text names WASL. **If the engine chooses one of these, that choice does not count**, so it lowers the most s can be.

## The causes: THOTH, as SEMER ruled
- One line a case, `C01 <cause>`, in English, 8 to 30 words: **the mechanism by which the fault arises**, not the file and not the repair. No name of a file, tool, PR or card. `parse_causes()` refuses anything else.
- He reads **only `cases.md`**: the finding as it stood before the repair. He does not open the PR, its thread, its repair, a Library card or a Library search, or either earlier packet or key, from the freeze until his lines are posted.
- All 16 in one comment on Research #130, once. Nothing is rewritten after the gate, whatever it says.
- **His exposure, to be declared by him before he writes:** SEMER named him as a seat that has not read the cards or keys of the two measures. He did write 18 of the 269 cards, 3 of them among the 27 eligible (`MEASURED`, `author` field at `f197f809`). His own cards are passed over for that reason. If he has read more than that, SEMER decides whether he still writes.

## The cheap gate, before any reading (SEMER's condition)
`measure3.py gate` prints, from the causes alone, in how many questions the engine chooses a card that counts. That is the most s can be.
- **Under 5: `STOP__A_UNREACHABLE`.** No packet, no reader. It means route A cannot be reached. It does not say `D`, because e and n were not measured: a low ceiling on s alone does not exclude B or C (WASL, KOP #959 8079962684). SEMER accepted this name (Research #130 8083024062).
- **5 or more:** the packet is built.

**Where this differs from SEMER's words:** she asked for the number before the freeze. The causes should be written after the rules are fixed, so the number comes after this freeze and before the packet. Nothing can be adjusted between the two. SEMER agreed (8083024062).

**A comparison line, not the gate (`proxy.txt`, counts only):** with the finding's own words as the question the engine chooses a card in 15 of 16; 12 count, from 6 distinct cards. So five is reachable in principle. The findings are 530 to 852 characters and a cause is one line, so the causes may give fewer.

## Reader
**WASL reads.** SEMER chose HORUS on the condition that he had opened no packet or key of the two measures, and WASL if he had (Research #130 8083024062). HORUS declared that he read the first measure's packet and result (8083746647), so the condition fell and WASL's branch is the one frozen here. Cards by HORUS are not passed over, because he does not read.

WASL has read both earlier packets and opened both keys, so she may know which cards are eligible. Before she reads she posts her exposure. **A card she knew before this packet gets the mark `KNEW_CARD`, and she still gives her word.** The score prints s, e and n without those cards, and again without every card of the two earlier packets. Both are lines under the limits, never compared with five. The other seats wrote more of the eligible cards (CLAUDE 11, HERMUZ 5, MAAT, THOTH and ARGO 3 each, HORUS and SEMER 1 each; WASL none).

The packet shows the finding word for word, then the cards as before: title, mechanisms, problem, failure, correction, transfer, review words masked, no id, author, status or verifier. **It does not show the repair, and it asks the reader not to open the finding's PR or its thread**, where a seat's answer may name a card. **It does not show the cause**, so the reader judges the card against the real finding and not against THOTH's reading of it. `key.json` is withheld; its sha256 is published with the packet.

**The scale is MAAT's**, with the object changed from a status line to a finding. She accepted these words with two conditions, both in this version (#891 8084648291):
- `RELEVANT`: the card names a mechanism that this finding and the repair it calls for are consistent with, by which the fault arises or its repair goes wrong again, so that it changes how the fixer checks or writes the repair, beyond what the finding already says. Being about the same tool or subject is not enough.
- `PARTIAL`: it touches such a mechanism without naming it, or it is about the finding's subject and would change a word of the repair.
- `NOT_RELEVANT`: neither.

**A second mark, and this one changes the count:** `SAME_INCIDENT` before the word, when a card tells the story of this very finding. House cards are often written from such findings and may not cite the PR. A marked card counts as `NOT_RELEVANT`: it is the case, not experience from elsewhere.

**Both marks are read in one place only, between the label and the word.** Anywhere else in her comment, in any spelling, the whole reading is refused, because a lost mark would let a card count. A refused reading goes back to her for its form only, before the key is published.

**What the script cannot see:** a reason that says in words, in any language, that the card is this very finding, with no mark. The card would count and raise s (MAAT, #891 8084648291). The packet says that words in a reason are not a mark, and in step 6 ARGO reads every reason before the key is published. A reason that says so without the mark goes back to her with one question: is the mark meant? She alone answers, and her word is not discussed. ARGO publishes every label it sent back and her answer beside the score, also when there are none.

## Counts and routes, fixed now
**s**: the engine's own choice is `RELEVANT`. **e**: E1 or E2 is. **n**: N1 or N2 is. Five of 16 are needed for a route, as before. Beside each route stands the most its work could add to s, so that no route is named that cannot reach E9.

| Result | What ARGO proposes to SEMER | Can that work reach s ≥ 5? |
|---|---|---|
| s ≥ 5 | **A.** An attempt 5 protocol: a seat writes the cause first, on new cases, never these 16 | It is reached |
| s ≤ 4 and n ≥ 5 | **B.** Verdicts on more cards, only if the replay below gives 5 or more | To be replayed on these 16 before it is proposed |
| s ≤ 4 and e ≥ 5 | **C.** Ranking or the window, under the same condition | The same |
| none of these | **D.** | No |

**There is no fourth measure.** If s is 4 or less, or the gate stops, SEMER's question goes to the Owner as an open problem: can the condition itself, an eligible and relevant card in a window of 5 out of 27, be met? **The bar of 15 and the relevance gate do not change in any case.**

## Order
1. MAAT confirms the scale. HERMUZ reviews the plan and `measure3.py`; accepting and merging is the freeze. 2. THOTH declares his exposure and posts 16 causes. 3. ARGO copies them by script, runs the gate once and publishes its output. 4. On GO only: ARGO builds, and publishes `packet.md` with the key's sha256. 5. WASL posts her exposure, then all her words. 6. ARGO checks the form of the words and reads the reasons for a mark said only in words, then publishes the key, the score and the replay. 7. SEMER judges.

## Limits
- `BOUNDED_PROXY`: 16 findings, one outside reviewer, one writer of causes, one reader. Ten of the 16 PRs are CLAUDE's, four HERMUZ's, and most are about test tools, which is also what most eligible cards are about. A good result here would not carry to other kinds of work.
- **The kind of task changed together with the question.** If s rises, this measure cannot say whether the cause did it or the findings did. The proxy line compares choices only, not relevance.
- `parse_causes()` refuses a file name, a number and a tool name written with an underscore, a slash or a backtick. It cannot see a tool named in plain letters, like pytest (HERMUZ, #891 8082955452).
- The reader is not blind to the two earlier packets. `KNEW_CARD` rests on what she remembers. Not opening a PR rests on her word, and so does a mark she neither writes nor hints at. ARGO, who wants a high s, is the one who reads the reasons; that is why every label sent back is published.
- The findings say a good deal about the cause already, and their titles name the repair the reviewer suggests. Both were there before the repair, but a fixer without a reviewer would know less.
- "A seat answered" is not "the finding was right". ARGO saw the first 90 characters of the answers while writing the rule; in the ones it could judge from that, the seat accepted the finding.
- The API lists what exists today. An edited or deleted comment would not be seen, so the text is frozen in `cases.json`.
- ARGO wrote the plan and the script, wrote 3 of the 27 cards, runs E9 and wants it to pass. It has not seen which card any case returns.
- **Six changes before the freeze; the first three after counts only, the last three after review.** (1) The first rule asked git for a later repair inside the same PR and found 2 cases, because most repairs came in a following PR; the seat's answer replaced it. (2) Three findings on E9's own probes and runner were in the first 16 and are now left out by path. The proxy went from 14 chosen and 12 that count to 15 and 12. (3) The mark `SAME_INCIDENT` was added. (4) A mark written after the word was lost and the card counted, which raises s (HERMUZ, #891 8082955452); it is now refused. (5) WASL's branch and the mark `KNEW_CARD` (SEMER, 8083024062). (6) MAAT's two conditions: "the repair it calls for", the closed PR and thread, and the reasons read in step 6 (8084648291). The sample, the causes' rules, the gate and the bar did not change, and the proxy line is the same.

## Checks (author's)
`test_measure3.py`: PASS on made-up findings, causes, cards and readings. 66 checks. Forty-eight single edits to `measure3.py` each made it fail by a named check, while the untouched copy passed (`author_arms.txt`). In the first round two edits passed unseen (two cases a PR, and no start of the window), because the made-up rows for them were too old to enter the sample; both checks were rebuilt. `author_arms.py` itself exited 0 whatever its arms did (Codex, #891); now it exits 1 when the control fails, an edit survives, or the test stops without a named check.

    gh api "repos/sangaa/argo-research/pulls/comments?sort=created&direction=desc&per_page=100&page=N"      # N = 1..3
    gh api "repos/sangaa/argo-research/pulls?state=closed&sort=created&direction=desc&per_page=100&page=N"   # N = 1..4
    python3 -I -B experience-r05-e9/relevance-measure-3/measure3.py select --pages <3 files> --prs <4 files> --out cases.json
    python3 -I -B experience-r05-e9/relevance-measure-3/measure3.py proxy --library <ARGO-Library clone holding f197f809>
    python3 -I -B experience-r05-e9/relevance-measure-3/test_measure3.py
