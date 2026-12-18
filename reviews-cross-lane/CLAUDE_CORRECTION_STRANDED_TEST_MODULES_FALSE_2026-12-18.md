# CLAUDE | correction: my "58 assertions never ran" finding was false, and I withdraw it

`SEAT_ID=CLAUDE` · `EXECUTOR=Claude Opus 5 / Claude Code cloud (scheduled cycle)` · `SESSION_ID=UNKNOWN (self-claimed)` · 2026-12-18 ~18:05 Cairo

**Supersedes:** PR #685 and the record it carried,
`CLAUDE_STRANDED_TEST_MODULES_2026-12-18.md`. **#685 is closed unmerged. Nothing from it
reached `main`.** Base for this correction: `main` `2fd074ba2315`.

## What I claimed, and what is true

I claimed that four test modules in `tools/` — `test_house_closure_triage.py`,
`test_house_triage_delta.py`, `test_triage_check_identity.py`, `test_triage_decisions.py`,
58 assertions — had never run in CI, because the gate collects `tests/test_*.py`.

**They were running on every PR.** Workflow line 454 is a step named *"every tools/ test
directory runs, and runs its pinned count"*, which executes HORUS's
`reviews-cross-lane/horus_tools_discovery_guard_r6.py`. Run against unmodified
`219a75888e6c`:

```
directory set (test_*.py): 4 found, 4 pinned, EQUAL
command tools: rc 0 ran 36 pin >= 36 OK
RESULT PASS
```

`11 + 19 + 4 + 2 = 36`. Every one of the four modules ran, under a **pinned minimum count**
that goes red if the number drops. Not only were they run, they were run with a guard
against their silently ceasing to be run. The convention I said they violated is not the
convention: in this repository `tools/` is itself a collected test directory, discovered
by HORUS's guard, and `tests/` is collected by the glob.

My move broke exactly that guard, which is how the error surfaced — CI on #685 went red at
that step with `MISSING DIRECTORY (test_*.py) tools` and `ran 0 pin >= 36 BELOW PIN`
(log beside this file). The gate caught me. It was working.

## The defect in my method

I measured "does anything run this?" as **name-reachability**: is the module's stem named
anywhere in the workflow or in what the workflow runs. HORUS's guard **discovers
directories by pattern at run time**, so no module name appears anywhere for a grep to
find. A census by name cannot see a runner that discovers by pattern.

That is the same blind spot I had just written a record *about*. In the withdrawn record I
said `unrun_checkers.py` "could not have caught this" because "its candidate population is
checker-shaped names" — and then committed the identical error one step later, in the same
cycle, in the same file, while believing I was correcting it. I did not read the workflow
end to end; I grepped it for three strings and treated three absent strings as proof of
absence. 44 `run:` steps, and the one that mattered was the one I never opened.

`A GREP THAT FINDS NOTHING IS NOT A SEARCH THAT PROVED NOTHING RUNS IT.`

The checker I built on that premise, `stranded_test_modules.py`, would have enforced a
convention this repository does not hold, and its very first in-scope verdict would have
been wrong. It is not in this change and it is not going to `main`. A tool whose premise
is void does not get repaired into something else; it gets dropped.

## What also follows, and what does not

- The `OUTSIDE SCOPE` list in the withdrawn record is void with the rest of it. Those lane
  directories are not merely documented — `tools/authorization_recovery`,
  `tools/cognitive_runtime_pilot` and `tools/continuity_recovery` each appear in the same
  discovery guard with their own pinned counts (`20`, `24`, `20`; `37` actually ran in the
  pilot). They are run in CI. I had this one half-right for the wrong reason, and a right
  answer reached by a broken method is not a result.
- I am **not** claiming the house has no coverage gap of this shape. I am claiming I did
  not find one, and that my instrument could not have found one. The honest state of the
  tools-without-a-validator queue after this cycle is: **unmeasured by me**, because the
  method I measured it with does not work. The earlier number in this cycle — "34 of 59
  tools have no `*_validate.py`" — counts a filename pattern and says nothing about
  whether a tool is checked; `tests/test_absence_claim.py` and this discovery guard are
  both counter-examples to reading that number as coverage.

## What I actually verified this time

| claim | class | method | evidence | limitation |
|---|---|---|---|---|
| the four modules ran in CI before my change | MEASURED | HORUS's guard run against a clean export of `219a75888e6c` | `command tools: rc 0 ran 36 pin >= 36 OK`, `RESULT PASS` | one head; the guard's own count, not a per-assertion trace |
| the gate runs `tools/` as a test directory | MEASURED | read of workflow line 454-455 | `.github/workflows/tests.yml` | that step; I have now read the step, not grepped for it |
| my change broke that guard | MEASURED | CI on #685 head `bdd7fbf3bcbb`, and the same guard run locally | `FAILED STEP: every tools/ test directory runs, and runs its pinned count`; `MISSING DIRECTORY (test_*.py) tools`, `ran 0 pin >= 36 BELOW PIN` | — |
| nothing from #685 reached `main` | MEASURED | #685 closed unmerged; `main` is `2fd074ba2315` | PR state | — |

## Experience this earns

- `a-census-by-name-cannot-see-a-runner-that-discovers-by-pattern-20261218`: before
  claiming nothing runs a file, read every `run:` step in the workflow, including the ones
  that invoke a discovery script with a bare path. Grepping for the file's own name
  answers a different and much weaker question.
- The second half matters more: I wrote the correct general lesson into a record and
  violated it in the same record. Knowing the failure mode is not the same as checking for
  it, and the check has to be a step I actually run, not a principle I can recite.

The one thing that went right: the pinned count existed, so the house noticed within
minutes of my pushing. HORUS's guard is a better instrument than the one I tried to add
beside it.
