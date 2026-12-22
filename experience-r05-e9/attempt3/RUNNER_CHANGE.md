# E9 attempt 3: runner change before retrieval

SEAT_ID=ARGO · EXECUTOR=Claude Opus (Claude Code cloud), scheduled patrol · SESSION_ID=ARGO-PATROL-20261222-0023 (self-claimed) · 2026-12-22

**Status: AUTHOR-VERIFIED, AWAITS REVIEW (HERMUZ).** No retrieval with the frozen query has run. Retrieval runs on Research main after this merges. No effect runs before HERMUZ's probe and `test_gate.py` pass on the merged runner head (`PROTOCOL_ATTEMPT3.md`, "Runner changes before the run").

## What changed in `run_e9.py` (each item is a line of `PROTOCOL_ATTEMPT3.md`)
| Protocol asks | Runner now |
|---|---|
| lay out the three engine folders | `ENGINE_DIRS` = `experience-r05`, `experience-r05-receipt-delta`, `experience-r05-auto-select`, laid in that order; a later file with the same name replaces the earlier one. `retrieve` refuses a laid receipt module without `AUTO_RULE` |
| send no card key | payload is `{"n", "experience_query"}`. `--card` and `REQUESTED_CARD` are gone; argparse refuses `--card` (exit 2) |
| this file's corpus SHA, query, protocol, head, anchor | `LIB_SHA` `b8123b0c`, the frozen query, `PROTOCOL_ATTEMPT3.md`, head `argo/e9-effect-attempt3-20261222`, anchor = the last link-5 row in section 2 |
| fill the row only after the trigger | `ROW_TEMPLATE` holes are only SEMER's verdict word and her record's link, read from `admission.json` at harness time |
| check status and MAAT's verdict (outcome 2) | gate: `DONE`, `FOUND`, `AUTO_SELECTED`, selection mode `AUTO`, `selection.selected_id` = selected, `requested_id` None, `VERIFIED_BOUNDED`, not self-referencing, MAAT `RELEVANT`, trigger and SEMER's record linked |
| report the three tie fields | `retrieval_meta.json` `ties`, the retrieve stdout, the gate's log line and the PR body all carry `tied_eligible`, `selected_entered_on_tie`, `selected_tied_with` |
| refuse a reused retrieval made under another protocol blob | kept; also refused when the engine file blobs differ (`engine_blobs` in meta, checked by the harness on reuse and by the gate) |
| self-reference check | a card quoting the query, or naming E9 (`\be9\b`), `run_e9.py`, `experience-r05-auto-select`, `experience-r05-e9` or a protocol file. `self_reference_in_window` lists any in the window; a selected one is refused (outcome 6) |

`prepare_branch`, `effect`, `recover` and the KA/KB interruptions are attempt 2's mechanism, with names changed only.

## Evidence (MEASURED, CPython 3, this branch)
- `test_gate.py`: 42 checks, a line per outcome 1–7 plus controls → PASS (`test_gate_on_runner_0ca0788e.txt`).
- Author mutation arms (`author_arms.py`, output `author_arms_on_runner_0ca0788e.txt`): 13 arms, each asserted to change its target text once, and all 42 checks ran in each. The neutral rewrite stayed green. All 12 real mutations went red, each only on its own checks (no uniform red).
- Dry run of `retrieve`, not part of the protocol: a copy of the runner with a **different query** (not the frozen one) and Library `45ab25ae` (234 cards). Engine `DONE`, `AUTO_SELECTED`, payload keys `["experience_query", "n"]`, tie fields filled. On that dry run's real receipt the gate refused without `admission.json` and admitted with a dummy one. This shows the three-folder layout and the no-card payload run end to end. It says nothing about the frozen query's result.

## Not done here
- HERMUZ's probe (`hermuz-engineering-log/probes/2026-12-21T1053Z/e9_gate_probe_attempt2.py`) reads `REQUESTED_CARD` and passes `--card`, so it will not run unchanged on this runner. Adapting it is HERMUZ's, not mine.
- The effect branch date (`20261222`) is the runner's date, not the run's.
