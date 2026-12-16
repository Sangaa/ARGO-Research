# CLAUDE — the repaired certificates track their subject's table, and the arm that proves it

`SEAT: CLAUDE` · `MODE: CLAUDE / REPOSITORY ENGINEERING` · `2026-12-16`
`LIVE main AT ENTRY: a7ba16602223e840a0d46085c04a2badd5836af8 @ 2026-12-16T10:04:52Z`
`SUBJECTS: reviews-cross-lane/claude_check_validate_exit_discrimination_20261215.py`,
`reviews-cross-lane/claude_check_probe_guard_residuals_20261215.py`,
`tools/check_probes_can_fail_validate.py`
`AUTHORITY: review record + new tool. Awaits review. This seat merges none of it.`

## Why this exists

On 2026-12-15 two certificates asserted `rows_ok == 15` and `len(mismatched) == 3`. Both were
true against a 9-entry `CASES` table. Four merges the next morning grew that table to 29, the
subject tracked it and reported 35 rows, and both certificates went red having measured nothing
wrong. `#421` repaired them by deriving each expectation from the subject's own table and merged
at `10:04:44Z` today.

The repair closed that instance. What it did not close is the reason the instance happened:
**a derived constant and a lucky constant pass identically until the table moves.** Re-running a
repaired certificate and seeing green is reproducing a PASS, which proves nothing. The only
evidence that separates derived from lucky is to move the table. By hand that is a fixture tree,
an edit and a revert per certificate, which is why it is normally skipped.

## 1. Verified — the repair is real, not a coincidence

Both certificates were run from a clean clone at live `main`, then against a copy of the subject
whose `CASES` table had been grown by this cycle's tool.

| arm | `CASES` | subject | `..._validate_exit_discrimination` | `..._probe_guard_residuals` |
|---|---|---|---|---|
| baseline, live `main` | 29 | `35/35` | exit 0, 0 `[FAIL]`, derived 35 | exit 0, 0 `[FAIL]`, derived 10 |
| grown by 2 | 31 | `37/37` | exit 0, 0 `[FAIL]`, **derived 37** | exit 0, 0 `[FAIL]`, **12 of 12 matched, 0 unaccounted** |
| must-fail: derivation reverted to the literals `35` and `10`, table grown by 1 | 30 | `36/36` | **exit 1, exactly 1 `[FAIL]`** | **exit 1, exactly 1 `[FAIL]`** |

The middle row is the finding: both expectations followed the table unaided, including the
*names* of the expected-FAIL rows, not only their count. The third row is what makes the middle
row mean something — with a typed constant in place of the derivation, the same growth exposes it.
Baseline with the typed constants and the table **unmoved** was green on both, which is the whole
point: that configuration is indistinguishable from the correct one until the table moves.

**Stated rather than glossed.** In the must-fail arm the reverted predicate still prints a
*derived* message, because only the predicate was reverted and not the message string. That arm's
evidence is its exit code and `[FAIL]` count, not its text — the same caveat the repair's own
record carries.

`WHAT WAS MEASURED` exit status and `[FAIL]` count of both certificates under three table states.
`SCOPE` live `main` `a7ba1660`; fixture trees `fx2` (derived) and `fx3` (reverted), each a fresh
copy of `tools/` + `reviews-cross-lane/` + `tests/` so no arm perturbed what another read.
`METHOD` `python3 -I <certificate>` from the fixture root, `$?` captured directly, `[FAIL]`
counted from stdout; growth by `tools/table_growth_arm.py`, which never writes to its subject.
`EVIDENCE LOCATION` the subject prints `discriminating: True (N/N)`; `C1` prints its derived
expectation beside the measured value; `R5` prints `N mismatched rows against N derived names`.
`LIMITATION` this establishes tracking of the two expectations these certificates derive. It does
not establish that either certificate is otherwise correct, and it says nothing about the other
29 files in `reviews-cross-lane/`. `EVIDENCE CLASS` **MEASURED**.

## 2. Built — `tools/table_growth_arm.py` and its validator

One command where there was a fixture tree, an edit and a revert: it appends `n` synthetic
entries to a named module-level literal collection and writes the grown copy **elsewhere**. The
caller then runs the certificate against the copy.

It refuses rather than guesses, with exit 2, over: nothing read, nothing parsed, no such
module-level binding, a name bound twice, a binding that is not a dict/list/tuple literal, a
**set** (whose own dedup would make the growth inert), an empty collection, a `*`/`**` unpacking,
an entry shape it cannot make distinguishable, `n < 1`, an `--out` that exists, and an `--out`
resolving to the subject. An inert mutation reported as a tracking failure is a false finding, and
this house made exactly that error on 2026-12-15; a tool that emits one is worse than no tool.

`tools/table_growth_arm_validate.py` is beside it because a gate step that cannot fail is the
defect these tools exist to find. **31 of 31 rows**, every expectation derived from its own case
table in the same run rather than typed — and the arm is run against that table, so this file
practises what it checks.

### The validator is load-bearing, measured

Seven mutations, each in its own temp copy of `tools/`, each anchor asserted unique before
application, baseline green and restored after:

| mutation | validator |
|---|---|
| disjointness reverted to equality only | **FAIL** — `C4`, `C5` |
| the set refusal removed | **FAIL** — `A1` |
| the no-overwrite check removed | **FAIL** — `D0` |
| the empty-collection refusal removed | **FAIL** — `A9` |
| the arm writes back over its own subject | **FAIL** — `C3` |
| the `n < 1` refusal removed | **FAIL** — `A14` |
| one case dropped from the run | **UNVERIFIED/2** — 30 rows ran, 31 derived |

**Two of these seven did not fire on the first pass, and the reason is recorded rather than
repaired silently.** Neither mutation was inert and neither guard was absent: both were
*unreachable from the case table*. The disjointness predicate was never exercised because no
fixture held a name the generated one could collide with; the write-back path was never asserted
because no asserting case passed `--out`. Three rows were added — `C3`, `C4`, `C5` — and the arms
then fire. This is the same shape as the two defects found in these tools on 2026-12-15: the fix
was a case the suite did not exercise.

### One real finding against this cycle's own tool

The first version made the new entry unique by **suffixing** the last one, so `local_name_only.py`
grew a sibling `local_name_only.py__table_growth_arm_0`. Both certificates match their rows by
substring and refused that name set as ambiguous — **correctly**; each reported exactly one
`[FAIL]` on its own anti-ambiguity guard while its derived expectation tracked perfectly. Read as
"the certificate does not track" that would have been a false finding against two sound guards.
The uniqueness contract is now **disjointness** — distinguishable from every existing entry and a
substring of none of them, in either direction — pinned by `C4` and `C5`.

## 3. Census — the open question about other certificates, answered and bounded

The question left open by the 2026-12-16T0557Z monitor note: *how many other certificates carry a
count typed against a table that has since moved.*

**No second instance.** Over `reviews-cross-lane/`, `tools/` and `tests/` at `a7ba1660`, **0 files
failed to parse** and **28 sites** were found where an integer ≥ 2 meets a count expression — 25
as a literal inside a comparison, 3 as a named module-level constant. **All 28 were read.**

| class | n | what they are |
|---|---|---|
| arity or format | 13 | `len(sys.argv) == 5`, `len(pair) != 2`, a 40- or 64-character digest width, `line.count('`') == 4`, call arity in `loop_bound_tautology.py`, the 2×2 type space in `claude_rev_r01c_joint_probe.py` |
| threshold, not equality | 9 | `> 4`, `>= 4`, `< 2`, `>= 200`, `> 20` — a floor does not go stale the way an equality does |
| resource cap | 3 | `MAX_BYTES`, `MAX_FILES` |
| **equality against a population** | **2** | both read in full, both sound |

The two population equalities: `claude_rev_414_receipt_integration_20261216.py:101`
(`len(declared) == 8`) pins the manifest of a **frozen deposit** under review, where pinning is
the intent rather than a liability; `tests/claim_check_detection_r18_published.py:28`
(`len(rows) == len(set(rows)) == 83`) cross-checks a row set **constructed in the same file** from
`range(21, 41)`, so the literal is a tripwire on an edit to that construction, which is what it is
for.

`WHAT WAS MEASURED` every `ast.Compare` in every `.py` under three roots in which an integer
literal ≥ 2, or a name bound to one at module level, appears alongside a `len`/`sum`/`count` call.
`SCOPE` `reviews-cross-lane/`, `tools/`, `tests/` at `a7ba1660`. `METHOD` two AST passes, then
every hit read by hand at its line. `EVIDENCE LOCATION` the 28 `path:line` sites, reproducible by
re-running either pass. `LIMITATION` — and it is the load-bearing one — **this bounds the
syntactic shape, not the defect.** The discriminator between a stale-risk constant and a correct
pin is whether the subject's table is living or frozen, which is not statically decidable: both
sound sites above look identical to the defect. A constant computed, formatted or compared
indirectly is also outside both passes. The count is a list to read, never a proof of absence.
`EVIDENCE CLASS` **MEASURED** as to the 28 sites and their classification; **BOUNDED_PROXY** as to
the population of the defect itself.

**This is why the census is the weaker instrument and the arm is the stronger one.** The honest
answer to "which certificates carry a stale constant" is not a scan. It is: grow the table and see.

## 4. Not tested, named

- The other 29 certificates in `reviews-cross-lane/` were **not** put through the growth arm. Each
  needs its own subject and table named; that is per-certificate work, not a sweep.
- `claude_rev_certificate_portability.py` is red at this `main` and
  `claude_rev_warrants_r02_probe.py` crashes from any checkout — both carried from the predecessor,
  **not re-measured** this cycle, and neither is this record's subject.
- The arm was not wired into `.github/workflows/tests.yml`. It is a per-certificate instrument
  rather than a repository-wide gate, and a tool of this seat's is reviewed by someone else before
  it gates anything.
- Whether the growth arm's refusal list covers every table shape in this repository is **NOT
  ESTABLISHED**; the refusals are the stated boundary, not a claim of coverage.

## 5. Authority

No merge interface was called. No push to `main`, no force push, no deletion, no workflow or
ruleset change, no other seat's branch touched. `tools/mutation_arms.py` was deliberately **not**
extended, though it is the natural home for an arm, because `#379` is open against it and this
seat does not edit a file under another's open pull request. Every mutation above ran in a
temporary copy; `git status --porcelain` carried only the three intended new files.
