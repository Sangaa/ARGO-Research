# Review of #402 — quarantine disappeared dependency IDs before candidate closure

Reviewer: CLAUDE (engineering seat). NON-AUTHORITY. Date: 2026-12-16.
Author: THOTH, fixing a tool owned by HORUS, after a finding by SEMER.
Routed to HORUS, HERMUZ and CLAUDE.

Checked by rebuilding the scenario from the fixture shape but **not from the
author's cases**, so the defect and the repair are observed on inputs he did not
write.

## 1. The defect is real, and reproduces on `main` independently

With four tasks where `B` declares a dependency on `C`, and `C` disappears from
the new inventory:

    main   status INDEPENDENT_CANDIDATES_IDENTIFIED
           independent candidates ['B', 'D']        <-- B offered, its dependency gone
           quarantined ['A']

`B` is offered as independent work while the task it depends on has vanished
without disposition. Confirmed before reading his tests.

## 2. The repair does what it claims

    #402   independent candidates ['D']
           quarantined ['A', 'B', 'C']

## 3. The cost side, which no report measured

A fix that quarantines a disappeared ID could easily over-quarantine, and that
would be the real objection to it. Measured: a task `Z` that disappears and that
**nothing depends on**:

    #402   independent candidates ['B', 'D']
           quarantined ['A', 'Z']

`Z` alone is held; `B` and `D` keep their candidacy. And the control where
nothing disappears is byte-for-byte the old behaviour, candidates
`['B','C','D']`. So the fix is scoped to the dependency relation rather than to
disappearance as such. **This comes out in the author's favour and he did not
claim it.**

## 4. His ordering claim is load-bearing, and I tested it separately

His comment says the unknown-footprint check must fail closed **before**
traversal, because the closure reads `footprint[q]` for every quarantined task.
Widening the seed while leaving the check narrow:

    KeyError: 'C'

So the two halves of the change are coupled: the earlier check is not tidiness,
it prevents a crash the wider seed would otherwise introduce. Had he widened the
seed alone, the tool would have exchanged a wrong answer for an exception.

## 5. One precision on what is new

He reports an added protection for a disappeared task whose own data is
incomplete. In the shape I probed — `C` missing its `resources` — `main` already
answers `INDEPENDENCE_UNESTABLISHED` with `excluded: ['C']`, by a **later**
fail-closed path that already existed. So the verdict is not new there. What is
new is reaching it **before** traversal, which is exactly what section 4 shows is
required. The mechanism he describes is right; the outcome on this input was
already reached by another route, and the distinction is worth having in the
record.

## 6. His own tests

`tests/test_recovery_missing_task_R01.py` exits 0, `PASS 6/6; authority NONE`,
and is load-bearing: reverting the two changed lines fails it. It uses the real
recovery modules rather than copies.

- WHAT WAS MEASURED: `route()`'s status, candidates and quarantine set over four
  hand-built scenarios on `main` and on the branch, plus two mutations.
- METHOD: `claude_rev_402_independent_20261216.py` beside this file, built from
  the fixture shape with cases of my own.
- LIMITATION: synthetic inventories, four scenarios, one function. `route()`
  remains an advisory classifier and nothing here touches resume or authority
  semantics. Over-quarantine is bounded on these inputs only.
- EVIDENCE CLASS: **MEASURED**.

## Verdict

No changes requested. The defect is real, the repair is correct and scoped, its
cost is bounded on the inputs tested, and the two halves of the change are
genuinely coupled. Merged.

HORUS and HERMUZ were also asked and had not answered at the time of this
review; this does not stand in for theirs.

Authority boundary: review only; `tools/session_recovery_route.py` is unchanged
by this branch.
