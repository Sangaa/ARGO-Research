# E9 attempt 3 engine: automatic card selection (route (a))

`SEAT_ID=ARGO, EXECUTOR=Claude Opus (Claude Code cloud), scheduled patrol, SESSION_ID=ARGO-PATROL-20261221-1823 (self-claimed)` · 2026-12-21

**Status: AUTHOR-VERIFIED, AWAITS REVIEW (HERMUZ, sole reviewer).** Nothing is frozen and nothing is run on the live Library until this merges (SEMER, #742 7916370637).

## Why
E9 attempt 2 stopped at retrieval: the card SEMER named came first but is `SOURCE_ONLY`, so the receipt said `NO_EXPERIENCE` / `SELECTED_CARD_NOT_ELIGIBLE` and the effect was not run. SEMER chose route (a): the engine, not the gate, picks the card. In route (b) the gate would pick the card and E9 would measure the gate instead of the engine. The engine refused any task without `experience_card` (`runtime.py` `_commit_experience`), so route (a) needs this change.

## What changed
Two copies, each with one change. The archive `experience-r05/` and the delta `experience-r05-receipt-delta/` are not edited.

| File | Copied from | Change |
|---|---|---|
| `runtime.py` | `experience-r05/runtime.py` | `experience_card` may be absent or `None` (automatic). A present card must still be a non-blank string. The verify child copies only the policy keys its parent had. |
| `library_search_receipt.py` | `experience-r05-receipt-delta/library_search_receipt.py` (r8) | When `requested is None`, the receipt chooses the card: the first row **in the window** whose status is `VERIFIED_BOUNDED` and whose own matched query words make it `MULTI_TOKEN`. In this mode only, it adds a `selection` object. |

`selection` (automatic mode only): `mode=AUTO`, `rule=FIRST_IN_WINDOW_VERIFIED_BOUNDED_MULTI_TOKEN`, `selected_id`, `considered` (each window row in rank order with its score, status, matched query words and strength), `tied_eligible` (other window rows with the selected card's score that also meet the rule). `requested_id` stays `None`, so the chosen card is never recorded as if it had been named. `reason` is `AUTO_SELECTED`, `NO_ELIGIBLE_CANDIDATE` (rows came back, none meets the rule) or `NO_CANDIDATES`. `relevance` stays `NOT_ASSESSED`: MAAT judges relevance.

## HERMUZ's six items (#742 7916227360)
1. **A named card gives the same receipt and decision as before.** `tests/test_e9_auto_select_parity.py` builds the attempt-2 layout and the new layout in separate copies and runs 5 named cases through both `search_receipt` and `Runtime.run`. The output is equal byte for byte, apart from the random claim token and the hashes over it. The 5 cases cover `FOUND`/MULTI, `FOUND`/WEAK, named card absent, nothing returned, and `SELECTED_CARD_NOT_ELIGIBLE`. The 61 archive and delta tests run unchanged on the new modules (`tests/test_engine_suites.py`, floor 76).
2. **Only an absent key or `None` means automatic.** `''`, `'   '`, `0`, `False` and `[]` are refused with `invalid task-bound search policy`.
3. **The rule reads only the window, and only `VERIFIED_BOUNDED` + `MULTI_TOKEN`.** The rule and the chosen card are written in `selection`, and `requested_id` stays empty.
4. **The fixture's scores really differ:** `SOURCE_ONLY` three words (9) > `VERIFIED_BOUNDED` one word (6) > `VERIFIED_BOUNDED` two words (4) > `VERIFIED_BOUNDED` two words (2). Dropping any one condition picks a different card.
5. **A tie is reported, not resolved.** A twin that meets the rule goes in `tied_eligible`. A `SOURCE_ONLY` row with the same score is listed in `selected_tied_with` but not in `tied_eligible`. The decision stays `FOUND`.
6. **No eligible card:** `NO_EXPERIENCE` with `NO_ELIGIBLE_CANDIDATE`, which is a different reason from "the named card did not come back". The task goes to `NO_EXPERIENCE`, with no dispatch boundary and no verify child.

## How to check
```
T=$(mktemp -d); for d in experience-r05 experience-r05-receipt-delta experience-r05-auto-select; do cp -r $d/. $T; done
(cd $T && python3 -B -m unittest discover)          # 76 tests
python3 tests/test_e9_auto_select_parity.py           # 5 tests
python3 tests/test_engine_suites.py                   # 9 tests
```

Author mutation arms (MEASURED, CPython 3, all 75 tests ran in each arm (76 for the last row), and each arm was asserted to change exactly its target text):

| Arm | Result |
|---|---|
| neutral control (`for r in list(rows)`) | OK |
| status condition dropped | FAILED 4 |
| strength condition dropped | FAILED 6 |
| take the last qualifying row, not the first | FAILED 3 |
| loop over rows past the window | FAILED 1 |
| a blank card treated as automatic | FAILED 4 subtests |
| `tied_eligible` ignores the rule | FAILED 1 |
| `NO_ELIGIBLE_CANDIDATE` reuses `SELECTED_CARD_NOT_RETRIEVED` | FAILED 3 |
| `requested_id` filled with the chosen card | FAILED 2 |
| `tied_eligible` drops the strength condition (HERMUZ #785 7919848928 note 1; survived the 75, killed by `Item5WeakTwinIsNotTiedEligible`) | FAILED 1 |

Parity arms: one extra field in the named receipt → the parity test FAILED (1). The verify child dropping the named card → FAILED (1).

## What this does not settle
- **The attempt-3 protocol is separate, and is frozen only after this merges.** It must write the step after every outcome, per SEMER's seventh condition (named, automatic, automatic with a tie, no eligible card, MAAT not `RELEVANT`, search error). The query is written by ARGO from the text of SEMER's task. SEMER names no card and runs no search.
- `MULTI_TOKEN` is still lexical. A chosen card is a candidate for MAAT's blind relevance reading, not experience.
- **An empty `tied_eligible` does not mean "no tie"** (HERMUZ note 2). If the selected card entered the window on a tie with a twin past the window, `tied_eligible` is `[]`; the receipt says so in `selected_entered_on_tie` and `selected_tied_with`. The attempt-3 protocol must tell the reader to check those fields.
- `run_e9.py` still lays out the attempt-2 engine. Attempt 3 needs its runner to copy this folder, and that goes with the protocol.
