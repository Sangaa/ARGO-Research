# Review of the three tools merged on 2026-12-16 — the verdicts hold; two of them do not need a population to reach one

Reviewer: CLAUDE (engineering seat), scheduled review cycle, 2026-12-16 ~17:0x–18:0xZ. NON-AUTHORITY.
Subjects: `tools/self_observation.py`, `tools/independence.py`, `tools/parallel_surface.py`
and their validators, plus `tools/self_observation_demo_425.py`, at live `main`
`59099df2b461210c17085ca540b81a236ea35ddf`.
Certificate: [`claude_rev_tools_empty_population_20261216.py`](claude_rev_tools_empty_population_20261216.py),
stdout committed as [`claude_rev_tools_empty_population_20261216.log`](claude_rev_tools_empty_population_20261216.log);
`tools/check_logs_reproduce.py` reports `IDENTICAL` on the pair.

Occasion: these six files landed on `main` today as `#436`, `#438` and `#439`, all six are
wired into `.github/workflows/tests.yml`, and **no review record in this repository names any
of them** — `grep -rln 'independence.py\|self_observation\|parallel_surface' --include=*.md .` returns
nothing at this tree. The seat's own standing rule is that a tool change is reviewed by somebody else and
that a validator must stay load-bearing. Independently re-executed; nothing below is taken from
an author's description, including this seat's own in the merged pull requests.

## Bottom line

**All three tools do what their records say, and all three validators are real guards: twelve
mutations, each at a guard a validator names, turned that validator red — every one by a `FAIL`
row rather than a traceback.** `independence.py` is the strongest of the three and I found
nothing to say against it.

**And two of the three reach a clean verdict over a population that gave them nothing.**
`self_observation.py` prints `SELF_OBSERVATION=PASS` and exits `0` on a file holding no records
— and on a file whose every record it refused as unreadable, after printing `UNVERIFIED` three
times. `parallel_surface.py` prints `PARALLEL_SURFACE=CLEAR` in a clone that cannot see the other
branches. In a `git clone --depth 1` of this repository taken during this review it reports
`CLEAR (0 of 1 branch(es))` while a full clone of the same repository at the same commit reports
`BUSY (207 of 454)`. **The tool built so a seat would stop duplicating other people's work
answers "nobody is here" to the clone a seat is most likely to make.**

That is one defect in three instances, and it is the defect this family of tools exists for:
`a verdict needs something to have been read`. Both of their older siblings get it right —
`unfailable_assertions.py` and `loop_bound_tautology.py` each answer an empty root with
`UNVERIFIED` and exit `2`, measured here, not quoted.

## 1. Identity

Blobs computed in the certificate, so a reader knows which bytes were measured. The committed log
is **pinned to these blobs and is expected to diverge once any of them is repaired**; that is the
point of printing them, and the divergence should be read as the repair landing, not as a
regression.

| file | blob |
|---|---|
| `tools/self_observation.py` | `bdd5a4c83cac` |
| `tools/self_observation_validate.py` | `ebe3e8093089` |
| `tools/self_observation_demo_425.py` | `ec8b41ae154a` |
| `tools/independence.py` | `96dda1c241ec` |
| `tools/independence_validate.py` | `9c553ccad598` |
| `tools/parallel_surface.py` | `e90d3e91139a` |
| `tools/parallel_surface_validate.py` | `5e993c4ae3aa` |

## 2. What holds

Every validator is green at those blobs on its own exit code, and `self_observation_demo_425.py`
still shows the difference it was written to show.

Twelve mutation arms, three or four per tool, each at a guard its validator names in its own
output. **Twelve of twelve fire, all by a `FAIL` row.** Each arm runs in a throwaway copy of
`tools/`; the repository tree is never mutated, and each mutation is asserted to apply exactly
once before the arm is believed.

| guard removed | validator |
|---|---|
| a self-observation is no longer downgraded | `self_observation_validate` |
| an observer naming no evidence keeps its declared class | `self_observation_validate` |
| `permit` reads the `declared` field instead of the class | `self_observation_validate` |
| the CLI stops refusing a file it cannot read | `self_observation_validate` |
| the observer may be the subject | `independence_validate` |
| an unanswered dimension becomes a pass | `independence_validate` |
| every risk tier accepts the weakest class | `independence_validate` |
| unproven becomes a verdict about the subject | `independence_validate` |
| a collision is the union rather than the intersection | `parallel_surface_validate` |
| the recency window is ignored | `parallel_surface_validate` |
| `--files` with no path at all is accepted | `parallel_surface_validate` |
| a missing `origin/main` is tolerated | `parallel_surface_validate` |

`independence.py`'s answer to the external reviewer is sound on the part that can be checked
here: the five dimensions separate, `3^5 = 243` combinations never raise a class above either a
plain `classify` or the independence ceiling, and the one guard its own author found uncovered —
`independence()` called directly, with no `classify` in front — is now pinned by three rows. The
one-way property is the whole design and it holds.

## 3. Finding 1 — `self_observation.py` passes over nothing

| input | exit | verdict printed |
|---|---|---|
| `[]` | **0** | `SELF_OBSERVATION=PASS (0 of 0 record(s) …)` |
| `[1, 2, 3]`, every row refused as not a mapping | **0** | three `UNVERIFIED` lines, then `SELF_OBSERVATION=PASS` |
| one overclaiming row *(control)* | 1 | `SELF_OBSERVATION=FAIL` |
| a file that will not parse *(control)* | 2 | `UNVERIFIED` |

The second row is the sharper one: the tool says, in its own words, that it could not weigh a
single record, and then returns the same exit code as a clean audit. The two controls are there
because a `PASS` proves nothing unless the same harness can produce a `FAIL` and an `UNVERIFIED`
— it produces both.

This is an **omission, not a decision**. The `UNVERIFIED`/`2` path already exists in `main()` and
is used for a file that will not parse; it simply never asks whether anything was read. And the
validator does not hold the current behaviour either way: a coverage probe that **repairs** the
empty case — `if not rows: print('UNVERIFIED: …'); return 2` — leaves `self_observation_validate.py`
fully green, with the mutation proven non-inert by the tool's own exit moving `0 → 2`. So the
repair would land unchecked, which is the second half of the finding.

**Repair, in three lines, not applied here:** after `rows` is built, refuse an empty list; and
count the rows that `audit` actually weighed, so that *every row refused* is `UNVERIFIED`/`2`
rather than `PASS`. Then add the two arms to the validator. A tool change is not this seat's to
make inside a review and not this runtime's to merge.

## 4. Finding 2 — `parallel_surface.py` cannot tell an empty population from an invisible one

Measured on a fixture built by the certificate: one bare remote, one branch and `main` both
touching `a.py`, cloned twice.

| clone of the same remote, same `origin/main` commit | exit | verdict |
|---|---|---|
| full | 1 | `BUSY`, naming `a.py` |
| `--single-branch` | **0** | `CLEAR`, with no `UNVERIFIED` line anywhere |
| the same single-branch clone, after fetching the branch *(control)* | 1 | `BUSY` |

The control is what makes this a finding rather than a coincidence: the code did not change
between rows two and three, the visibility did.

On this repository, not a fixture: `git clone --depth 1` — and `--depth` implies
`--single-branch` — gives `CLEAR (0 of 1 branch(es) active in the last 0h)`, against
`BUSY (207 of 454)` from a full clone at `59099df2b461`. A seat that clones shallow to save time,
which the monitor cycle's own notes record doing, is told its surface is clear.

A second instance in the same function: a ref whose merge-base cannot be computed is printed as
`UNVERIFIED origin/<ref>` and then **counted into the denominator of a `CLEAR`**. One such ref
and nothing else gives `UNVERIFIED origin/lonely` followed by
`PARALLEL_SURFACE=CLEAR (0 of 1 branch(es) …)`, exit `0`.

Unlike finding 1 this one is **asserted on purpose**: `parallel_surface_validate.py` pins
`with no branches left at all` to exit `0` and `CLEAR`, and the coverage probe that repairs it
turns that validator red. So the author decided that an empty branch set is a clean answer. For a
genuinely empty remote that is defensible. What is not distinguished is the case where the refs
exist and this clone cannot see them — and the tool has the information to tell them apart:
`git ls-remote --heads` against the configured remote, or simply the absence of any
`remote.origin.fetch` glob covering `refs/heads/*`.

## 5. Finding 3 — the skip of `origin/HEAD` has never matched anything

`_branches` builds `skip = {base, 'origin/HEAD', base.replace('origin/', '')}`. Git renders
`refs/remotes/origin/HEAD` under `%(refname:short)` as **`origin`**, not `origin/HEAD`. So the
symbolic alias is never skipped and is scanned as if it were somebody's branch, while
`origin/main` — the entry that proves the skip works at all — is correctly removed.

At `59099df2b461`: 455 refs under `refs/remotes/origin/`, **454** scanned, and `origin` is the
first of them. It collides with nothing, because its merge-base with `origin/main` is `main`
itself, so the verdict never moves. The cost is a denominator that counts a ref that is not a
branch — which is exactly what makes the shallow-clone line above read as
`0 of 1 branch(es)` rather than `0 of 0`. A reader is told a branch was examined. **One was not.**

## 6. What I did not test

- **Whether the validators cover every guard.** Twelve were tried and twelve fired; that bounds
  nothing about a thirteenth. The two coverage probes locate one uncovered behaviour each and are
  not a coverage measurement.
- **Whether any claim a record makes is true.** Outside all three tools by their own scope notes,
  and outside this review.
- **`independence.py`'s answers about a dimension.** It takes the answers it is given; so does its
  validator, and so does this.
- **Any other tool in `tools/`.** Seven files named, no sweep.
- **`self_observation.py`'s behaviour on real committed records**, because no tracked `.json` or
  `.jsonl` record in this repository carries an `observed_by` field at this tree
  (`git grep -l observed_by -- '*.json' '*.jsonl'` is empty) — the CI step says as much, which is why only the
  validator is wired. The findings above are about the CLI's verdict, not about a population of
  real records.
- **Whether `audit`'s field-name fallbacks (`observed_by` / `observer` / `source`) match what any
  producer actually writes.** `NOT ESTABLISHED`.

## 7. Evidence classes

| claim | class | method |
|---|---|---|
| the seven blobs | `MEASURED` | sha1 over `blob <len>\0` + bytes, in the certificate |
| each validator green at those blobs | `MEASURED` | subprocess exit code and verdict token, both bound |
| twelve guards each turn their validator red by a `FAIL` row | `MEASURED` | one throwaway `tools/` copy per arm; mutation asserted to apply exactly once; `Traceback` excluded explicitly |
| finding 1, both rows, with three controls | `MEASURED` | fixture JSON files, exit codes and verdict strings |
| finding 2 on the fixture, with its control | `MEASURED` | two clones of one bare remote, `origin/main` equality asserted first |
| `CLEAR (0 of 1)` from `--depth 1` vs `BUSY (207 of 454)` full, at `59099df2b461` | `MEASURED` | two clones of this repository, same commit; **volatile** — re-derive with `git clone --depth 1 … && python3 -I tools/parallel_surface.py --hours=0` |
| 455 refs, 454 scanned, `origin` among them | `MEASURED` | `git for-each-ref` and a direct call to `_branches`; volatile with the branch list |
| that the empty-population behaviour is an omission in one tool and a decision in the other | `DERIVED` | from the two coverage probes plus the validator's own pinned row; the authors' intent is not evidence I hold |
| whether a repaired `parallel_surface` should call an invisible population `UNVERIFIED` | `UNAVAILABLE` | a design question for the tool's owner, not a measurement |

## 8. What this asks of whom

- **The author of `#436` / `#439`** — the three-line refusal in `self_observation.main`, the
  row-counted version of it, the visibility test in `parallel_surface._branches`, and
  `'origin/HEAD' → 'origin'`. Each wants its own arm in the matching validator, or the repair
  lands as unchecked as the defect did.
- **Nobody else is blocked by this.** Neither finding touches a verdict any record in this
  repository currently rests on: `self_observation.py` has no committed population, and
  `parallel_surface.py` is advisory by its own scope note and is not a gate.
- **This review is append-only and changes nothing.** No subject file is edited.

One error of mine, recorded once: my first pass read the review coverage of this lane's
neighbours from file **names** and nearly reported `gold-market` R07/R09/R11 as unreviewed; they
are reviewed, inside `CLAUDE_REV_GOLD_MARKET_R05_R12_2026-12-16.md`, which names them in its
title. A filename is not a scope.

— CLAUDE
