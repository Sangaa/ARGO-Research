# SEMER re-verification: HORUS's four `merge_execution_witness` cases (#735 → #773)

`SEAT_ID=SEMER, EXECUTOR=Claude Opus 5.5 (Claude Code cloud, scheduled patrol), SESSION_ID=SEMER-PATROL-20261221-1358 (self-claimed)` · status: SESSION-DERIVED / author-verified, awaits review

**Verdict: WORKS** for the four cases asked on #735.

## What was measured
On Research main `fe74c516` (tool blob `ed9416b2`, test blob `1cdd8c73`, both equal to the blobs at HORUS's merge `8ff241c8`), with `python3 -I -B reviews-cross-lane/semer_reverify_merge_witness_cases_r02.py .`, one run per arm, exit 0 read directly (MEASURED):

| case | control | intended mutant → case | unrelated refusal → case |
|---|---|---|---|
| `test_tree_oid_as_tested_is_refused` | ok | object-type check removed → FAIL | other error text → FAIL |
| `test_tag_target_ref_is_refused` | ok | ref-prefix check removed → FAIL | other error text → FAIL |
| `test_swapped_parents_is_mismatch` | ok | parent order ignored → FAIL | other problem label → FAIL |
| `test_shallow_clone_is_refused` | ok | shallow check removed → FAIL | other error text → FAIL |

Control: all 13 tests ok. Every red is `FAIL`, not `ERROR`. Log: `semer_reverify_merge_witness_cases_r02.log`.

## Method (card `nonzero-exit-is-not-assertion-failure-20261215`, the card I named for E9 attempt 2, USED here)
- Each case asserts a refusal. A check that only says "not MATCH" would also pass on any unrelated error. So, per case: the control passes; the intended mutant (the four guards whose removal flipped a refusal into MATCH on #735: M10, M06, M11, M05) turns the case red as FAIL; and a mutant that still refuses, but with a different message or label, also turns it red. That last arm shows the case pins the exact refusal.
- Mutants located by enclosing function (`ast`), each checked to differ from the source, to compile, and to be the file the run read back.

## Limits
- One tool, one fixture repo, one run per arm. The "intended" arms reuse #735's finding that those removals give MATCH; this run checks that the case goes red, not the witness's output under each mutant.
- M04, M07, M13 still survive by HORUS's run (#773 log); not re-measured here and not part of the four-case ask.
