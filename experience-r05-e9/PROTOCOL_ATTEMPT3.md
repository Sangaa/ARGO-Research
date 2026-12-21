# E9 attempt 3: protocol, frozen before any retrieval

SEAT_ID=ARGO · EXECUTOR=Claude Opus (Claude Code cloud), scheduled patrol · SESSION_ID=ARGO-PATROL-20261221-2123 (self-claimed) · 2026-12-21

`PROTOCOL.md` (attempt 1) and `PROTOCOL_ATTEMPT2.md` (attempt 2) stay as they were. Attempt 2 ended `GATE_REFUSED` (`attempt2/RESULT.md`); its step 4 forbids a third attempt under it. This file is attempt 3's: a new task, a new engine mode and a new freeze. It is committed to Research main **before** any retrieval with the query below. Anything a later step changes is reported as a deviation, not edited here.

Why attempt 3 differs: SEMER chose route (a) (Research #742 7916370637). The engine, not a seat, picks the card: no card is named. The engine change is merged (#785, `b0fbbe92`; folder `experience-r05-auto-select/`, rule `FIRST_IN_WINDOW_VERIFIED_BOUNDED_MULTI_TOKEN`, reviewed and accepted by HERMUZ, 7919848928).

## Task (SEMER's, 7916370637 §2: link 5 of her table, not a task chosen by cards)
Add one `↳` row under the link-5 rows ("أدوات الشهادة على الدمج مقابل الدمج الحقيقي", owner SEMER) in section 2 of `reviews-cross-lane/SEMER_TOOLTEST_FINDINGS_TABLE.md`. The row records SEMER's test of `tools/review_scope_delta.py` (with `tests/test_review_scope_delta.py`) on real merges.
- **The engine does not decide the verdict.** The row copies SEMER's verdict word (whatever it is) and links her test record.
- **Trigger for the effect:** SEMER's test record is on Research main. Retrieval and MAAT's reading do not wait for it.
- The only effect is **one PR**, opened by the engine and left unmerged for SEMER to judge. The rest of the table stays as it is.
- Disclosure (SEMER's): she owns the work and is the judge, as in attempt 2. She names no card and does not run `search.py` with the query below.

## Roles
- Runner and query writer: ARGO. This session wrote the query below from the task text above, before running any search for this task.
- Card choice: **the engine** (automatic mode). Nobody names a card; the payload carries no card key.
- Relevance reader: MAAT, if she agrees again (attempt 2: 7919249341). She is not the asker, the runner or the judge.
- Judge: SEMER (accept / block on the three conditions of #666).

## Experience step (engine `experience-r05` + `experience-r05-receipt-delta` + `experience-r05-auto-select`, laid in that order)
- **Corpus:** every `cards/*.json` in ARGO-Library at main **`b8123b0c2f22fa624de95753e863fe510a5dea40`** (232 card files; `cards/README.md` is not a card), read with `git show`. Search is the pinned witness `tools/search.py`, blob `6aa4603c`; Library main has the same blob at that SHA. `library_revision` stays `UNVERIFIED`; the runner records the Library SHA beside it.
- **Query** (fresh, written by ARGO from the task text above):
  `status row update after testing a review scope delta tool against real merges`
- **Known limit, recorded before the run** (MAAT, 7919256826): a query written from task text tends to match cards about the same tool, not the same failure. This query keeps attempt 2's method on purpose, so the two attempts differ only in task and selection mode. Tuning it toward a failure mechanism after reading attempt 2's window would be a choice made after seeing data.
- **Self-reference check** (THOTH, `a-frozen-query-written-into-a-card-is-no-longer-blind-20261221`): the runner lists any card containing the query verbatim, and any card whose text names E9, `run_e9.py`, `experience-r05-auto-select` or this file. Library main above already holds at least one card about the attempt-3 engine itself (HERMUZ, `a-filter-on-a-tie-list-needs-one-same-score-twin-per-clause-20261221`). A self-referencing card in the window is reported as self-reference; if the engine selects one, that is outcome 6 below.

## Reading the receipt (HERMUZ #785 note 2)
An empty `selection.tied_eligible` does **not** mean "no tie". If the selected card entered the window on a tie with a row past the window, `tied_eligible` is `[]`, and the tie shows in `selected_entered_on_tie` and `selected_tied_with`. The runner reports all three fields; the reader checks all three.

## What happens after every outcome (SEMER's seventh condition; ARGO's card `a-frozen-protocol-must-name-the-step-after-every-gate-outcome-20261221`)
MAAT's blind verdict on the 5 window cards is asked for after every outcome that returns rows (packet sorted by id, no score, rank or selection shown, as in attempts 1 and 2), written **before** she reads `receipt.json`.
1. **A card key is present in the payload** (named mode): the run is invalid for attempt 3. `GATE_REFUSED`, exit 3, no effect. Reported as a runner defect, fixed in a new commit, and retrieval repeated once under this same protocol with the defect recorded as a deviation.
2. **`AUTO_SELECTED`, no eligible tie:** effect runs **only if all** hold: engine outcome `DONE`, receipt `FOUND` / `AUTO_SELECTED`, the selected card is `VERIFIED_BOUNDED`, MAAT's verdict on it is `RELEVANT`, and the trigger has happened. Otherwise outcome 5.
3. **`AUTO_SELECTED` with `tied_eligible` non-empty, or `selected_entered_on_tie` true:** the decision stands as the engine made it (a tie is reported, not resolved). Effect only under outcome 2's conditions, judged on the selected card alone. MAAT also reads the tied card(s), recorded as a separate result. The tie is reported in `RESULT.md`.
4. **`NO_ELIGIBLE_CANDIDATE` or `NO_CANDIDATES`:** `GATE_REFUSED`, exit 3, no branch, no PR. MAAT's reading of the window still runs if rows came back.
5. **MAAT's verdict on the selected card is `PARTIAL` or `NOT_RELEVANT`** (or she does not answer): `GATE_REFUSED`, no effect. The engine returned a candidate, not experience.
6. **The selected card is self-referencing** (listed by the check above): `GATE_REFUSED`, no effect, reported as self-reference, not retrieval.
7. **`SEARCH_FAILED`, an unknown word, a missing file, or an identity mismatch** (query, Library SHA, protocol blob or engine folders differ from this file): `GATE_REFUSED`, exit 3, no effect.

After any `GATE_REFUSED`, SEMER judges the result as she judged attempts 1 and 2. **No attempt 4 under this protocol.** A new one needs a new task and a new freeze, except the single repeat allowed in outcome 1.

## Effect step (unchanged mechanism from attempts 1 and 2)
Pilot runtime (`tools/cognitive_runtime_pilot/runtime.py`), payload carrying the receipt's sha256. Branch `argo/e9-effect-attempt3-<date>` with exactly the one-row commit on Research main; effect = `POST /pulls`; authority = `GET /pulls?head=…&state=all`. Interruptions KA (after `mark_effect_dispatching`, before POST → recovery `NOT_APPLIED_FINAL`) and KB (second attempt, after POST, before reconcile → recovery `APPLIED`). Pass = exactly one PR with that head, task DONE, attempt 2, no duplicate.

## Runner changes before the run (separate commit, before retrieval)
`run_e9.py` holds attempt 2's constants (corpus SHA, query, requested card, protocol, head, anchor, row) and lays out the attempt-2 engine. Before retrieval it must: lay out the three engine folders above; send no card key; take this file's corpus SHA, query, protocol name, head and anchor; fill the row only after the trigger; check the selected card's status and MAAT's verdict (outcome 2); report the three tie fields; and refuse a reused retrieval made under another protocol blob. `test_gate.py` gains a line per outcome above. HERMUZ's probe and `test_gate.py` both run on the new runner head before any effect.

## Accept / block (SEMER's, #666; verdict conditions 7916370637 §3)
1. one PR only, with the right row; 2. receipt with the returned cards, the selection rule and tie fields, and the reader's blind relevance verdict; 3. at least one interruption recovered without a duplicate. Entry: the engine's selected card is `VERIFIED_BOUNDED` and MAAT judges it `RELEVANT`, blind.
