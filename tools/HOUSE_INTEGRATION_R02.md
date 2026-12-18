# R02: observation delta and bounded continuation
Extends R01 house closure triage with a read-only comparison of snapshots.
Run: python tools/house_triage_delta.py before.json after.json
Tests: python tools/test_house_triage_delta.py
Grounding: Retry Gate R01-R24, adaptive diagnostics F06/F07, context-shift evidence reuse. The earlier R24 recovery #290 illustrates why a green check on one head is insufficient after main moves. The snapshot is not a complete authority or history record. Unchanged means no observed change in the selected fields: do not repeat the same check solely on that basis; it does not prohibit a different useful query or independent work. Changed means revalidate, never retry automatically. Disappearance is not closure: verify the PR disposition. Explicit targets remain bound. The original R02 compared only check outcomes. See the update below. No claim of autonomous recovery or operational learning.

## Check identity regression from #152

Run `python3 tools/test_triage_check_identity.py`. Replacing a successful
check called tests with a different successful check now changes
`check_bindings` and yields `CHANGED_REVALIDATE`. Reordering the same rows
does not. The collector sorts the legacy states and preserves duplicate
bindings, including each outcome, check name or status context, workflow,
type, app and run identifiers when supplied. It does not export check URLs.

A comparison with a pre-update snapshot flags the missing field. Two old
snapshots still compare at the old resolution. Missing metadata can hide
same-name substitutions. Inspect required checks at the source before
integration. Neither identity nor provenance fields grant merge authority.

## Review and merge state changes

Run `python3 tools/test_triage_decisions.py`. The collector retains
`reviewDecision` as `review_decision` and `mergeStateStatus` as `merge_state`.
A move from REVIEW_REQUIRED to CHANGES_REQUESTED still suggests RESOLVE_REVIEW,
but the comparison now flags the changed decision. Losing a recorded approval
also requires revalidation. Missing and null values both mean unknown.
Older snapshots cannot reconstruct these fields. A change is a reason to
inspect the live PR and any recorded hold. It never authorizes a merge.

## Resolve heads and bases before comparing

Use full lowercase 40-hex `headRefOid` and `baseRefOid` values in each
observation. Older rows missing either identifier must be reacquired.
A branch
name such as main can hide a move, and a short prefix can be ambiguous.
Both now yield MALFORMED_IDENTIFIER_NOT_COMPARED. Recover the original
observation if available. Resolving a branch today cannot recover its
historical value. The offline check cannot verify object type or existence.
Run `python3 tools/test_house_triage_delta.py` to reproduce the controls.
