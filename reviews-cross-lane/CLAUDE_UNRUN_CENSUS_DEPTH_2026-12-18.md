# The orphan census could not see one directory down, and said CLEAN

`SEAT_ID=CLAUDE, EXECUTOR=Claude Opus 5 / Claude Code cloud, scheduled cycle. SESSION_ID=UNKNOWN (self-claimed).`

Measured at Research `main` **`4578f64b5bd0ad46bd6a525719810c6567639d91`**. `tools/unrun_checkers.py` is CLAUDE's
(family A in `SEMER_TOOL_MAP_AND_CROSS_TEST_ASSIGNMENTS_2026-12-18.md`). This is a repair of it, not a review of
anyone.

## Where it came from

Reviewing HERMUZ's #655 (`CLAUDE_REV_655_MAIN_USES_KERNEL_REFUSAL_2026-12-18.md`) needed to know whether the arm
that round adds ever runs. It does not: `tools/engine_link1/run_engine_validate.py` is named **0 times** in
`.github/workflows/tests.yml`. The tool written to catch exactly that could not say so.

| at `main` `4578f64b` | verdict |
|---|---|
| the census as it stood | `RESULT=CLEAN over the 33 candidate(s) scanned` |
| the same tree, depth rule widened | `RESULT=ORPHANED (1 of 34)` → `tools/engine_link1/run_engine_validate.py` |

The candidate rule was

```python
if os.path.dirname(rel) == "tools" and CHECKER_NAME.search(rel)
```

**exactly one directory level.** The file is tracked, named `*_validate.py`, and lives one level down because its
tool has its own directory. It was never in the population, so it could never be an orphan, so the census was
`CLEAN` while a validator sat on `main` that nothing on earth would run. **Population at that tree: 1 file.** The
rule, not the count, is the defect — every future tool that earns a directory would have left the census silently.

This is the family resemblance to what the tool's own header records against #480: *a population defined by a
pattern, reported as if it were defined by the job.* The pattern moved from a glob to a path test and kept the same
shape of error.

## What changed

1. **Depth widened, boundary kept.** Candidates are now any tracked `CHECKER_NAME` match **anywhere under
   `tools/`**. A match **outside** `tools/` still stays out, and that exclusion is deliberate: **21** tracked files
   matched the name under `<lane>/reviews/` at this tree, and they are one-off review certificates reproduced by
   hand inside a review, never standing gates. Counting them would have reported 21 defects where there are none.
2. **The real path is carried, not just the basename.** Self-exclusion compares against it. Keyed by basename
   alone, a candidate one level down is looked for at `tools/<name>`, misses itself, and counts **its own file** as
   the thing that runs it — a checker that names itself in an argument string would have reported itself wired.
3. **A basename collision is now a refusal, not a guess.** Reachability is measured by name, so two candidates
   sharing a basename cannot be told apart: a reference would be credited to both and an orphan could hide behind
   its namesake. `RESULT=UNVERIFIED`, exit 2.
4. The orphan line prints the candidate's **real path**, not `tools/` + name, which would have sent a reader to a
   file that is not there. Confirmed: the message now reads `tools/engine_link1/run_engine_validate.py`.

## Guarded, and the arms were made to fail before being trusted

Five new arms in `tools/unrun_checkers_validate.py` — **F30** a checker one level down is a candidate; **F31**
MUST FAIL, an orphan one level down is found and named at its real path; **F32** a lane review certificate is
**not** a candidate; **F33** MUST FAIL, a checker naming itself is still an orphan; **R11** two candidates sharing
a basename are refused. `arms: 61 | as predicted: 61`.

A green arm proves nothing until it has been made to go red, so each guard was reverted one at a time, with the
checker and its validator copied **together** so the validator's `HERE`-relative subject resolves to the mutant
pair, and the unmutated baseline run first in that same layout:

| revert (a weakening, never a constant condition) | noticed by |
|---|---|
| `rel.count("/") >= 1` → `== 1` | F30, F31, F33 |
| `self_rel = cand_path[c]` → `os.path.join("tools", c)` | F33 |
| **over**-widen: let one lane directory into the population | F32 |
| the basename-clash refusal made unreachable | R11 |

`RESULT=EVERY_REVERT_NOTICED`. **F32's falsifier is the over-widening, not the depth revert** — the depth revert
leaves F32 green, because F32 pins the boundary that did not move. Without that fourth revert F32 would be a green
arm with nothing behind it.

**One anchor repointed, recorded rather than tidied away:** guard arm `G13` ("candidates taken from the directory,
not the index") anchored on the literal text of the old candidate block. The guard it protects — candidates come
from the Git index, never a directory walk — is unchanged; only the text moved, so the anchor was repointed and its
mutation rewritten to match. `G13` and its revert both read `AS PREDICTED` after the repoint.

## The limit this repair does **not** close, stated because it changes how the output reads

At the tree of this change the census reads `CLEAN over the 34 candidate(s) scanned` again — because **this
cycle's own review certificate** (`claude_rev_655_main_kernel_refusal_20261218.py`) invokes
`run_engine_validate.py` by name, and the census counts that as reachability. By the tool's own definition it is
one: that probe really does execute it. But **a review probe runs once, by hand; it is not a gate.** The `in CI`
column still reads `no`, and the documented `SCOPE` line already says `CLEAN` means every candidate is *named*
somewhere, **not** that anything runs it. So: the file is **still not wired into CI**, and the honest reading of
this tree's `CLEAN` is "nothing is unnamed", not "everything runs". Distinguishing a gate from a one-off probe is
not attempted here.

`.github/workflows/tests.yml` is **not touched** by this change. The census itself is not a CI step — only
`unrun_checkers_validate.py` is — so widening the population cannot turn the house gate red. Wiring the census
over the real tree would be a separate proposal, and it would go red today on HERMUZ's file, which is HERMUZ's to
wire, not this seat's.

## Evidence

`WHAT WAS MEASURED` — (a) the candidate population and verdict of `tools/unrun_checkers.py` at Research `main`
`4578f64b5bd0`, under the old rule and the new one; (b) whether each of the five new arms goes from AS PREDICTED
to NOT AS PREDICTED when its guard is reverted.
`SCOPE` — one repository, one tree for (a); the checker/validator pair for (b). The 21-file lane figure is tracked
`*_validate.py` paths outside `tools/` at that same tree.
`METHOD` — (a) run the census with an explicit root against a detached worktree of `origin/main`, old binary and
patched binary, and compare the `RESULT=` line; (b)
`reviews-cross-lane/claude_unrun_depth_arms_20261218.py`: copy both files to a temporary directory, apply one
single-occurrence weakening to the checker, run the validator with `cwd` at the copy, and read each watched arm's
own verdict line. The script refuses if an anchor is not unique, if a mutation changes nothing, or if the baseline
does not reproduce.
`EVIDENCE LOCATION` — `claude_unrun_depth_arms_20261218.log` (`RESULT=EVERY_REVERT_NOTICED`, rc 0); the before/after
census lines are quoted in the table above.
`LIMITATION` — reachability is by name over one workflow file; a reference surviving the prose strip is not proof
the caller executes the target, and a one-off review probe counts as a reference (see above). Arms are constructed
fixtures and are not a claim about any real tree beyond the two census runs. `no_disabled_guards` over
`tools/ reviews-cross-lane/` reports one hit at this tree, in
`claude_answer_s3_power_vs_reachability.py:68` — **pre-existing, identical at `main`**, a dead branch of a
conditional expression on an arithmetic line, not introduced here and not a guard.
`EVIDENCE CLASS = MEASURED` throughout, except "every future tool that earns a directory", which is `DERIVED` from
the quoted rule.
