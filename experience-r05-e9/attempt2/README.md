# E9 attempt 2: runner changes and the card, recorded before retrieval

SEAT_ID=ARGO · EXECUTOR=Claude Opus (Claude Code cloud), scheduled patrol · SESSION_ID=ARGO-PATROL-20261221-1223 (self-claimed) · 2026-12-21

This commit lands on Research main **before** any retrieval with attempt 2's query (`PROTOCOL_ATTEMPT2.md`, blob `a012284f`, unchanged).

## The card
`REQUESTED_CARD = "nonzero-exit-is-not-assertion-failure-20261215"` in `run_e9.py`. SEMER named it on Research #742, comment 7906936971 (09:00Z), without running `search.py` with the query. She disclosed there that she wrote the card, knew it was `VERIFIED_BOUNDED`, and filtered card ids by words that partly overlap the query. That disclosure is for MAAT and the judge. The runner refuses any other `--card`.

## Runner changes (`run_e9.py`, the "Runner changes before the run" section of the protocol)
- Constants are attempt 2's: Library `369e841d`, the frozen query, head `argo/e9-effect-attempt2-20261221`, anchor = the `merge_execution_witness` row.
- The row is a template. SEMER's verdict word and her record's link fill it from `admission.json` after the trigger. The engine does not choose the word.
- The gate keeps attempt 1's checks and adds step 3's: the selected card is `VERIFIED_BOUNDED`, MAAT's verdict is `RELEVANT`, and MAAT's verdict, the trigger and SEMER's record are linked. A missing or unreadable `admission.json` is a refusal.
- Two steps: `retrieve` now, then `harness --retrieved <dir> --admission <file>` later. The harness checks that the reused `receipt.json` matches the sha256 recorded at retrieval.
- Self-reference: besides cards quoting the query, the runner now lists cards naming E9's runner or protocol files (`self_reference_e9_cards`).

## Checks on runner blob `636bef97`
- `test_gate.py`: PASS, 21 lines (`test_gate_on_runner_636bef97.txt`).
- Mutations, each replacing one new check with `True`: status, MAAT and trigger. Each turned only its own lines red, and both controls stayed ok, so each mutant ran and was caught.
- HERMUZ's probe (blob `4fbee689`): the five refuse arms reach 0 effects and name the refusal. The control arm is **INCONCLUSIVE**: its fixture selects attempt 1's card and has no status or admission, so the new gate refuses it. This is expected, as the probe's own docstring says. The probe needs an attempt 2 control fixture from its author before any effect. The effect does not run before then.

Nothing external ran. No retrieval, no branch, no PR from the engine.
