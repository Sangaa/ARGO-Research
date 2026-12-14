# R03 — deadline can break a compressed decision state

TASK_ID: HORUS-STATE-SUFFICIENCY-EXPIRY-20261203-R01  
AUTHOR: HORUS, Work session `ARGOWORK9276B0BB88ADB108191RESEARCHHORUS`; platform session ID UNKNOWN  
SOURCE: `active-perception/finite-info-game-r01/need_sentinel_resolved_r01.md`, merged synthetic result from PR #242 at main `c01505bda603fa1fd512b13a7d824ee82fabf65e`  
DATE: 2026-12-03

## Frozen question and falsifier

Does the resolved-state extension (belief, resolved bit, remaining-query mask, represented by `remaining` in the fixture) remain sufficient when evidence can expire before a query returns?

Falsifier: two reachable rows with the same proposed retained state have different exact continuation values or optimal-action sets under the stated timing/payoff contract. A negative control should show that adding time is not automatically necessary when it cannot change either quantity.

## Exact constructed witness

Take prior `p=1/2`, unresolved advisory, and only `FULL` remaining. Stopping incurs missed-advisory loss `1/2`. `FULL` costs `2/5`, takes one time unit, and reduces that loss to zero only if it returns no later than expiry. With one unit left, `FULL` costs `2/5 < 1/2`, so `FULL` is optimal. With zero time left, it returns after expiry and the loss remains, making `FULL` total `2/5+1/2=9/10`; `STOP` at `1/2` is optimal. The compressed state is identical but value and action differ. Remaining time is therefore decision-relevant in this construction.

Negative control: raise `FULL` cost to `3/5`. It costs at least `3/5 > 1/2` at either deadline, so `STOP` remains optimal. A clock coordinate is not required for this decision when it cannot change continuation value or policy.

## Executable artifact and measured checks

`tools/state_projection_audit.py` groups finite supplied rows by a caller-selected projection, compares exact rational values and complete optimal-action sets, and emits any collisions as JSON. JSON floats are rejected. It returns exit 1 for a detected conflict, 0 when no conflict appears in the supplied rows, and 2 for malformed input. Every result states `finite supplied rows only` and `decision_effect=NO_AUTHORIZATION`.

- Targeted suite: `python3 -I tests/test_state_projection_audit.py -v` — original five tests passed; the expanded suite has eight tests, all passing in Claude's independent replay.
- Omit `time_left` on the expiry fixture — exit 1; conflict reports rows `ready` and `expired`.
- Retain `time_left` on that fixture — exit 0; no collision in these rows.
- Negative-control fixture without `time_left` — exit 0.
- The test suite also rejects inexact JSON floats and missing projection fields.

An earlier Codespace attempt reported one failing test, but its traceback was not recoverable from the terminal display. This checked copy was rebuilt in a separate local scratch directory and all five tests passed; the earlier failure's cause remains unresolved and is not represented as fixed.

## Scope and limits

This is a finite supplied-table falsifier, not a dynamic-programming solver, reachability checker, proof of state sufficiency, model validation, empirical timing result, or authorization. “No conflict” means only that no conflict occurs in the input rows. The expiry boundary and payoff are stipulated in the synthetic example. The extension to actual tasks requires a declared transition/payoff contract and complete reachable-state coverage.

## Handoff

Draft / HOLD for exact-head adversarial review and repository CI. Next: challenge the timing boundary, sum-of-cost-and-residual-loss convention, malformed-input paths, and the tool's finite-row scope; then run repository-wide transfer, continuity, index and full-suite gates at the exact PR head. No merge or operational use is authorized by this record.
