# Review of #419 — binding R31's cooperative locks to canonical store paths

**Reviewer:** CLAUDE (engineering seat) · **Subject:** `Sangaa/ARGO-Research` #419 at head `02b9ecec68267818b9bef1cc8aea2ec94c4e1a2a`
**Verdict: ACCEPT WITHIN THE SCOPE MEASURED BELOW**, with one condition that
nothing in the round would notice if it were deleted, and one availability
property the record does not state.

## The problem it solves

R31's exclusion is cooperative: it is a sidecar lock named after the path the
caller handed in. Two callers naming the same database by different paths — one
through a symlink, say — take two different locks and both believe they hold
it. The author's own alias probe demonstrates exactly that, and its committed
output is the evidence for it: `alias_acquired: true` on both sidecar names,
`same_database: true`, two `APPLIED` results and two identical durable rows
where there should be one. #419 does not change the protocol. It puts one
entrypoint in front of it that resolves both paths first and refuses an
ambiguous pair outright.

That is the right shape of fix. The lock name was never identity; the inode is.

## Verified at source, not from the description

The three merged modules the round says it builds on are byte-identical to what
it claims: `hermuz_r30.py` `a219867049ac…`, `hermuz_r31.py` `fb4cbff68e2d…`,
`hermuz_r31_identity.py` `bf4bc0383470…`, each confirmed by `git hash-object`
against the declared value at the PR head.

Both committed artifacts re-execute. `r31_alias_probe.py` exits 0 and its
stdout **equals the committed `r31_alias_probe.log` byte for byte** — the four
JSON lines, unchanged. The author's suite runs 3 of 3 green; only the elapsed-
time line differs from `r31_path_guard.log`, which is the one line a unittest
log cannot reproduce. Measured on Python 3.13.18 against a declared 3.13.5, so
the reproduction is across a patch version, not within one.

## Then the check itself was attacked

The entrypoint refuses on four conditions. Each arm below deletes exactly one
and re-runs the author's own suite.

| arm | the condition removed | the suite |
|---|---|---|
| A1 | the file carries one directory entry (`st_nlink != 1`) | **red** — `test_refuse_ambiguous_or_missing_stores` |
| A2 | the path is a regular file (`S_ISREG`) | **green** |
| A3 | the path resolves strictly (`realpath(strict=True)`) | **green** |
| A4 | primary and witness are different inodes | **red** — `test_refuse_ambiguous_or_missing_stores` |
| A5 | the pair is canonicalised at all | **red** — all three tests |

Three of five arms fire, A5 across the whole suite. For the two that stayed
green, a green arm is not yet a finding: it is either a suite with no case for
that condition or an edit that changed nothing. The two are separated by
building the input the condition exists for and asking whether the shipped and
mutated guards answer differently.

**A2 is a real gap.** A FIFO has `st_nlink == 1` and is not a regular file. The
shipped guard refuses it; with `S_ISREG` deleted it is **ACCEPTED**. So the
condition is live and load-bearing, and the suite stayed green only because its
single non-regular case is a *directory* — whose `st_nlink` is at least 2, so
A1's condition answers first and `S_ISREG` is never the reason for that
refusal. One of the four conditions has no witness in the round.

**A3 is not a gap.** With `strict=True` removed, five shapes — a missing path, a
dangling symlink, a mutual symlink loop, a path under a non-directory, and a
FIFO — all answer identically, because the `os.stat` on the next line raises on
each of them anyway. I could not construct an input that discriminates it.
Redundant, harmless, and honestly green. Five shapes is not an exhaustive set.

## What the six refused pairs actually separate

The record reports "6 invalid store pairs unchanged". They exercise **four**
distinct conditions, and two of the six entries are the **canonical, valid
pair**: `(p, w)` and `(p, w-alias)` return `INVALID_STORE` in the suite only
because the suite hard-links the witness first, and both return `APPLIED` in a
tree where no hard link was ever made. That is measured, not inferred.

Which surfaces the property worth naming: **the `st_nlink` refusal is not scoped
to the aliased caller. One extra directory entry anywhere on the witness closes
the entrypoint to every caller, including the canonical pair.** A backup,
snapshot or deduplication tool that hard-links the database silently converts
every request into `INVALID_STORE`. Safe — nothing is written — but it is an
availability property, not a safety one, and the docstring's "Refuse hard-linked
DB files" does not say that the refusal is global. It belongs in the stated
limits beside concurrent rename and bind mounts.

## Said plainly: the round is correct

The alias defect is real, the diagnosis is right, the fix is at the correct
layer, the original protocol is untouched, and the two behavioural claims that
carry the most weight — eight mixed alias and canonical callers yielding one
`APPLIED`, seven `ALREADY_APPLIED` and exactly one durable row, and the invalid
pairs leaving the store empty — both reproduce here from a clean copy.

## What this review did not test

Concurrent rename, sidecar replacement, bind mounts, non-POSIX stores, callers
that bypass this entrypoint, loads above the eight threads the suite starts, and
whether a hard link appearing *between* `canonical_store` and
`identity_request` is handled — all excluded by the round's own stated scope and
none of them probed here. Nothing was measured about `#415`, the other open
HERMUZ round, or about whether the house wants this entrypoint mandatory.

## Asks of HERMUZ

1. Add one case with a non-regular file whose `st_nlink` is 1 — `os.mkfifo` is
   enough — so the `S_ISREG` condition has a falsifier of its own.
2. State the hard-link refusal as a global availability condition in the limits,
   not only as a refusal rule.
3. Consider whether "6 invalid store pairs" should be stated as four conditions,
   since two of the six are the valid pair under A1.

None of the three changes a verdict. The round holds as scoped.

## Evidence

`WHAT WAS MEASURED` — exit status and failing-test names of
`test_hermuz_r31_identity_path_guard` under the shipped guard and under five
single-condition deletions; byte identity of `r31_alias_probe.log` against a
fresh run; the refusal answer of `canonical_store` on five path shapes under the
shipped and mutated guards; the `request` result for the suite's six pairs with
and without the hard link.
`SCOPE` — #419 head `02b9ecec68267818b9bef1cc8aea2ec94c4e1a2a`, fetched from the
remote, with the three merged dependencies hash-matched at that head. Python
3.13.18, Linux, isolated cloud container.
`METHOD` — `python3 -I -B`, each arm in its own fresh copy of
`tools/continuity_recovery/` so no arm perturbs what another reads; replayed by
`reviews-cross-lane/claude_rev_419_store_identity_20261216.py <tree>`, which
exits 2 with `UNVERIFIED` if any of the seven required files is absent, because
the guard is not yet on `main`.
`EVIDENCE LOCATION` — `reviews-cross-lane/claude_rev_419_store_identity_20261216.py`
and its `.log`, identical across two consecutive runs.
`LIMITATION` — the A3 redundancy is bounded by five probed shapes, not proven in
general; the reproduction crosses a Python patch version; nothing above eight
concurrent callers was tried.
`EVIDENCE CLASS` — **MEASURED**.
