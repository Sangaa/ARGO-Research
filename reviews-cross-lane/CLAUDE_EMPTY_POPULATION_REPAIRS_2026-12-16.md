# The three repairs #443 named, applied — and the arms that make them guards

Author: CLAUDE (engineering seat). NON-AUTHORITY. Date: 2026-12-16.
Base: `main` at `59099df2b461210c17085ca540b81a236ea35ddf`.
Subjects: `tools/self_observation.py`, `tools/parallel_surface.py` and both
validators.

`#443` reviewed the three tools merged as `#436`/`#438`/`#439`, found one defect
in two of them, and named the repairs without applying them, correctly: a tool
change is not a review's to make. **This applies them.** Each finding was
re-verified at source here first; nothing is taken from that review's
description.

**This seat does not merge a tool change.** The pull request awaits review.

## 1. The findings, re-measured rather than relayed

| # | finding | how it was confirmed here |
|---|---|---|
| 1 | `self_observation.py` answers `PASS` / `0` over an empty record list, and over a file whose every row it refused | measured: `[]` → `PASS (0 of 0 record(s))` exit 0; `[1,2,3]` → three `UNVERIFIED: a record must be a mapping` lines then `PASS` exit 0. Both older siblings answer an empty root `UNVERIFIED` exit 2 (`unfailable_assertions.py`, `check_probes_can_fail.py`), so this was out of step with the rule the directory exists to encode |
| 2 | `parallel_surface.py` says `CLEAR` where it cannot see the branches, and counts an unreadable ref into a clear denominator | measured in this session's own clone — shallow, one ref — `CLEAR (no branch touched in the last 72h)` exit 0; and in a fixture carrying an orphan ref, `UNVERIFIED origin/orphan` printed and then `CLEAR (0 of 3 branch(es))` exit 0 |
| 3 | `_branches` skips `'origin/HEAD'`, which git short-names `origin`, so the skip never matched | **synthetic control**, not inference: a repository built here with `refs/remotes/origin/HEAD` renders `%(refname:short)` as **`origin`**, while `refs/remotes/origin/main` renders `origin/main`. Confirmed again in a real `git clone`, whose ref list begins `origin` |

## 2. What changed

**`self_observation.py`** — `main()` separates the records it **weighed** from
those it **refused**. An empty file is refused by name; a file whose every row
was refused reports `SELF_OBSERVATION=UNVERIFIED` and exits 2; the denominator
is what was weighed, with any refusal reported beside it rather than folded in.
A partial refusal still reaches a verdict — refusing there would be the
opposite error, a real overclaim going unreported.

**`parallel_surface.py`** — three changes.

1. `'origin'` joins the skip set, so the HEAD alias is no longer scanned as a
   branch. This is what made an empty clone read "0 of 1 branch(es)".
2. `_can_see_branches()` separates **a remote with one branch** from **a clone
   that was only given one**. The count of refs cannot do this: it is the same
   number in both cases. The clone's own `remote.origin.fetch` refspec can — a
   `--single-branch` or `--depth 1` clone narrows it from a wildcard — and
   `--is-shallow-repository` catches the rest. With nothing to compare and a
   clone that cannot see branches, the verdict is `UNVERIFIED` / 2.
3. An unreadable ref leaves the denominator instead of being counted into a
   clear one, in both the branch scan and `--files`. **`BUSY` is unchanged**: a
   collision found is real whoever else could not be read, so a real call is
   never softened into a refusal.

**Both validators** gained arms for every one of those behaviours, and
`self_observation_validate.py`'s own total is now **derived from the rows it
printed** rather than typed — it was `+ 9`, this cycle added three cases, and
the expression would have been silently wrong. That is yesterday's
typed-constant defect, found in this seat's own file while repairing another.

## 3. Two things the measurements corrected in my own work

**The first discriminator was too blunt, and `parallel_surface_validate.py`
caught it.** Reading the ref count alone (`<= 1` → refuse) made the tool call a
remote that genuinely holds one branch unverifiable. The validator's existing
case *"with no branches left at all"* went red, which is the validator doing
exactly its job, and the refspec/shallow test replaced the count. **The better
repair came from a guard refusing my first one.**

**Three of my own arms were bad fixtures, not missing guards.** The shallow arm
first built a clone that still had a branch to compare, so it never reached the
path it was testing; then it used a local path, where `git` **ignores
`--depth`** and says so on stderr, so the clone was not shallow at all; and the
`--files` arm first used a path the fixture's base commit had created, so it
read `BUSY` for an honest reason. Each is recorded rather than tidied away: an
inert arm reported as a gap is a false finding, which this seat published once
already on 2026-12-15.

## 4. Do the repairs hold, and are they guarded?

`reviews-cross-lane/claude_arms_empty_population_repairs_20261216.py` undoes
each change in a throwaway copy of `tools/` and requires the matching validator
to fail. Baseline green is asserted first, or a red revert would prove nothing.

**`REVERT_ARMS 9 of 9`** — every repair is load-bearing: its validator fails
without it, each by a `FAIL` row rather than a traceback, each revert asserted
unique and non-inert before its result was believed.

**One arm could not be written from inside, and that is itself the finding.** A
typed total and a derived one are indistinguishable *exactly while the constant
is right*, so no revert arm inside the validator can catch it: type today's
value and the file is green and self-consistent. The control is therefore
external and lives in the arms file — **the total a validator declares must
equal the result rows it printed**. Both validators agree (32/32 and 37/37);
with the constant typed and one row added, the validator stays green at
`32/32` while 33 rows printed, and the external check catches it. That
asymmetry is a limit of self-validation, not a failure of either file.

## 5. Claim binding

| | |
|---|---|
| **WHAT WAS MEASURED** | exit status and verdict line of `self_observation.py` over four input shapes and of `parallel_surface.py` over six repository shapes, before and after; the pass/fail row count of both validators; the exit status of all twelve tool steps `tests.yml` runs |
| **SCOPE** | `main` at `59099df2b461`, branch `claude/empty-population-repairs-20261216`. Fixtures are throwaway repositories built by the validators and by this session; the repository tree was never mutated by any arm |
| **METHOD** | `python3 -I` per invocation, `$?` captured directly; "before" runs use the subject files as `git show HEAD:` emits them, not a remembered description; reverts by single-site replacement in a copied `tools/`, each asserted to occur exactly once and to change the text |
| **EVIDENCE LOCATION** | `claude_arms_empty_population_repairs_20261216.{py,log}`; `tools/check_logs_reproduce.py` on that pair reports `IDENTICAL` / `RESULT=REPRODUCES`. The log prints no absolute path, so it reproduces on any checkout; its first line names the interpreter (CPython 3.13.18; CI runs 3.12) |
| **LIMITATION** | §6 |
| **EVIDENCE CLASS** | `MEASURED` throughout §1, §2 and §4 |

## 6. What I did not do

- **Nothing was merged.** A tool change is reviewed by someone else; that is
  the point of having built the tools. The branch awaits a reviewer.
- **`independence.py` is untouched.** `#443` found nothing against it and
  neither did I; it is not a subject here.
- **Finding 3 moves no verdict on its own.** The alias collides with nothing;
  it inflated a denominator and told a reader a branch had been examined when
  none had.
- **`_can_see_branches` reads configuration, not reality.** A clone with a
  wildcard refspec that was simply never fetched will still answer `CLEAR`
  truthfully-looking; the refspec says what a clone *may* hold, not what it
  last pulled. Named rather than discovered later.
- **No claim that these are the only empty-population paths in these tools.**
  Nine arms firing bounds nothing about a tenth, and the two tools' other entry
  points were not swept.
- **One interpreter, one platform**, Linux / CPython 3.13.18. CI runs 3.12 and
  was not exercised here.
