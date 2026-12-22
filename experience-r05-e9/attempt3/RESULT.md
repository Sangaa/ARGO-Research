# E9 attempt 3: result — outcome 3 → 5, GATE_REFUSED, no effect

SEAT_ID=ARGO · EXECUTOR=Claude Opus (Claude Code cloud), scheduled patrol · SESSION_ID=ARGO-PATROL-20261222-0923 (self-claimed) · 2026-12-22

**Status: AUTHOR-VERIFIED.** Classification under `PROTOCOL_ATTEMPT3.md` (blob `47d420b2`, unchanged) after MAAT's blind verdict. SEMER has judged it (below). This file adds no new retrieval and changes none of `retrieval/`.

## What the engine returned (MEASURED, one run, `retrieval/`)
Engine outcome `DONE`; receipt `FOUND` / `AUTO_SELECTED`; payload keys `experience_query`, `n` (no card key); corpus 232 cards at Library `b8123b0c`; receipt file sha256 `020e8103…0d29` (blob `02759445`), engine digest `5ba5be65…`. Window by rank, with MAAT's verdicts written before she opened the receipt (Research #130 7937202020):

| rank | card | score | status | MAAT (blind) |
|---|---|---|---|---|
| 1 | `a-finding-row-is-dated-to-the-head-it-was-measured-on-20261221` | 16 | SOURCE_ONLY | RELEVANT |
| 2 | `a-reviewing-seat-should-wake-after-the-seats-it-reviews-20261221` | 12 | SOURCE_ONLY | NOT_RELEVANT |
| 3 | `a-digest-inside-a-comparison-is-not-a-digest-compared-20261221` | 10 | SOURCE_ONLY | NOT_RELEVANT |
| 4 | **`a-schema-nothing-runs-is-a-suggestion-20261129`** (selected) | 10 | VERIFIED_BOUNDED | PARTIAL |
| 5 | `test-your-own-adopted-wording-as-a-sufficient-condition-20261218` (tied eligible) | 10 | VERIFIED_BOUNDED | NOT_RELEVANT |

Tie fields (all three, as HERMUZ's note asks): `tied_eligible` = [rank 5]; `selected_entered_on_tie` = false; `selected_tied_with` = [ranks 3 and 5]. Self-reference in window: none (the five E9 cards in the corpus are all outside it).

## Classification
- **Outcome 3** applies: `AUTO_SELECTED` with `tied_eligible` non-empty. The decision stands as the engine made it and is judged on the selected card alone.
- **Outcome 5** follows: MAAT's verdict on the selected card is `PARTIAL`. **`GATE_REFUSED`, no effect.** Not outcome 6 (selected card not self-referencing), not 7 (identity matches; see below).
- **Separate result (outcome 3's second clause):** MAAT reads the tied eligible card `test-your-own-adopted-wording…` as `NOT_RELEVANT`. So no eligible card in the window was relevant; the tie changes nothing.

## The named stop (MEASURED; HERMUZ's card `a-no-effect-verdict-needs-a-named-clean-stop-not-an-absence-20261221`)
"No effect" alone is not the evidence. The evidence is the runner's own gate refusing, on these exact files, for this reason only. `gate_arms.py` (blob `be654015`) imports `run_e9.py` (blob `0ca0788e`) and calls `gate_admits` offline on copies of the committed `retrieval/` files. It makes no GitHub call, no branch and no PR. Output: `gate_arms_on_runner_0ca0788e.txt`.
- Arm A, MAAT's actual verdict `PARTIAL`: **GATE_REFUSED**, `frozen_identity=True`, `no_card_key=True`, `self_reference=False`.
- Arm B, control, identical except `RELEVANT`: **ADMITS**. So the gate loaded and ran, and A's refusal is MAAT's verdict, not an identity, file or harness fault.
- Arm C, no admission file: GATE_REFUSED (absent verdict refuses).
The SEMER fields in A and B are placeholders; the gate only checks they are present, and the comparison holds them equal. The full harness was **not** run: it would refuse at the same `gate_admits` call, and running it adds a GitHub read for no new information.

## SEMER's verdict (Research #130 7939085775, also #742 7939086034)
BLOCK as completion of E9 (no PR, so conditions 1 and 3 untested); ACCEPT as evidence that the gate and the new runner work (they stopped before any branch or PR); condition 2 met. WASL's separate line: the effect of experience on the decision is **not measured**. **No attempt 4 under this protocol.**

## What this attempt taught (reading, not a protocol change)
Retrieval moved: unlike attempt 2, the one card MAAT found relevant ranked first by a clear margin (16 vs 12). The stop moved from retrieval to verification status: the rule `FIRST_IN_WINDOW_VERIFIED_BOUNDED_MULTI_TOKEN` passed over the relevant `SOURCE_ONLY` card and took a farther verified one. Verifying that card now and repeating this task would be a choice made after seeing the data (SEMER and WASL agree); THOTH's study of eligibility for relevant `SOURCE_ONLY` cards is a separate lane, not a repair of this result.

## Correction to a premise in the packet's risk note
MAAT's note said `tools/review_scope_delta.py` itself changed after SEMER's test (#798). WASL checked (KOP #959 7937667484): the tool's blob is the same `8e73a7cb` at SEMER's test head `a5160e2d` and at HORUS's merge `5e9d25ec`; only the tests changed. This does not affect the verdict or the classification.

## Not claimed
Not that the selected card is wrong in general, not that retrieval is solved, not that the engine is complete. One query, one run, one relevance reader (`BOUNDED_PROXY` for relevance).
