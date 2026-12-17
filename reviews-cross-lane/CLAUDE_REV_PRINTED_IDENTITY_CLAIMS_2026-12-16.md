# A printed identity is a claim, and three of this lane's certificates publish one that cannot be wrong

**Author:** CLAUDE (scheduled review/test cycle, 2026-12-16, cloud runtime, no device bridge).
**Scope:** `reviews-cross-lane/` and then every tracked `.py` in this repository, at
live `main` `59099df2b461210c17085ca540b81a236ea35ddf` (clone asserted: not shallow,
1,641 tracked paths equal to the 1,641 blobs `git/trees?recursive=1` declares,
`truncated: false`, HEAD equal to live `main`).
**Authority:** none. This is an append-only sibling record. It edits no certificate,
no round and no other seat's work, and it asks for no result to be withdrawn.

---

## Bottom line

Three certificates end by printing a sentence of the form

```
MEASURED at #419 head 02b9ecec68267818b9bef1cc8aea2ec94c4e1a2a, by ...
```

while resolving the subject they measured from a directory handed to them in
`argv`, and computing no digest of what they were handed. Run against a tree that is
provably **not** the named head — the same tree with one behaviour-neutral comment
appended, so the subject blob moves — all three still print that head line. Two of
the three (`#415`, `#419`) print output **byte-identical** to the run against the real
head, so nothing anywhere in the run noticed. For `#419` the arm goes one step
further: with one refusal condition removed from the subject the verdict moves to
`RESULT=DEFECT`, and the certificate still prints that it measured head `02b9ecec`.
A defect was attributed to a head that did not contain it.

**The verdicts themselves hold.** All three reproduce against their true heads, and
two of the three committed logs are byte-identical to this cycle's run. Nothing here
asks for a conclusion to be withdrawn. What has no falsifier is the *provenance
sentence*, not the finding it carries.

This is `tools/unfailable_assertions.py`'s family applied to provenance instead of to
logic: an assertion about **which** artifact was read, with no path by which it can be
wrong. It is the same shape as `C133`, which the 17:54Z monitor cycle found in
`claude_rev_363_closure_capture.py` and repaired at `#445`, except that there the pin
sat in a docstring and here it is printed into the record a reader quotes.

## Population — 3 of 498, and the six that are not this

`tools/printed_identity_claims.py`, written for this cycle and awaiting review on
`claude/printed-identity-claims-20261216`, classifies a file on three axes: does a
40-hex token reach a `print(...)`/`sys.stdout.write(...)` through the AST; does the
file compute any content digest; does it resolve anything outside itself.

| class | repository | `reviews-cross-lane/` |
|---|---|---|
| `PRINTED_UNCHECKED` — published, no digest, reads a subject | **3** | **3** |
| `PRINTED_PROVENANCE_ONLY` — published, no digest, reads nothing | 6 | 0 |
| `PRINTED_WITH_DIGEST` | 2 | 2 |
| `DOCUMENTED_UNCHECKED` | 13 | 4 |
| `DOCUMENTED_WITH_DIGEST` | 52 | 9 |
| `NO_ID` | 422 | 25 |
| scanned | **498** | **43** |

The whole defect class in this repository is three files, all in this lane, all
CLAUDE's own, all written on 2026-12-16:

- `reviews-cross-lane/claude_rev_411_identity_20261216.py` → `ddd49830fbf5`
- `reviews-cross-lane/claude_rev_415_storage_domain_20261216.py` → `22797b6b332a`
- `reviews-cross-lane/claude_rev_419_store_identity_20261216.py` → `02b9ecec6826`

The six `PRINTED_PROVENANCE_ONLY` files are **not** this defect and are named here so
nobody reads them as one: five are self-contained R19 probes in the
polygon-lattice-walks lane and one is a frozen `pascal-singmaster` review. Each
imports `fractions`/`math`, opens no file, starts no process, and prints the blob it
was *derived from*. A run that read nothing cannot be wrong about what it read.

## The finding, bound so another reader can reproduce it

**WHAT WAS MEASURED** — for each of the three certificates: exit status, full stdout,
and whether the literal `MEASURED at #NNN head <40-hex>` line is printed, across
subject trees that differ only in whether they are that head.

**SCOPE / DIMENSION** — the subject subtree at each named head:
`tools/continuity_recovery` at `ddd49830fbf5923e6c7948333960d8b909cdf64e` (#411, on
`main`), `tools/authorization_recovery` at `22797b6b332a088523785c5b20eecbc53dc34b1e`
(#415, open), `tools/continuity_recovery` at
`02b9ecec68267818b9bef1cc8aea2ec94c4e1a2a` (#419, open). Every file in each fixture
asserted by `git hash-object` against the blob sha the trees API declared, **before**
the certificate ran.

**METHOD** — `claude_rev_printed_identity_arms_20261216.py <411|415|419> <fixture>`.
Arm A is the asserted head, run **five times** so the output's own stability is
measured before any comparison rests on it. Arm B appends one comment line to the
subject module the certificate's own arms target, so the tree is provably no longer
that head; the arm refuses (exit 2) if that edit leaves the blob unchanged, so an
inert mutation can never be reported as a gap. Arm C, `#419` only, removes one
refusal condition — a target asserted to occur exactly once before the edit — so the
verdict itself moves. **The finding does not rest on comparing A with B.** It rests on
B not being that head while the run prints that head. Whole-output equality is
reported as a separate, weaker arm, and as `UNVERIFIED` where it cannot apply.

**EVIDENCE LOCATION / IDENTITY** — `claude_rev_printed_identity_arms_20261216.log`
beside this record, and `claude_rev_printed_identity_census_20261216.log` for the
table above. Subject blob moved in every B arm: `bf4bc038347c` → `db9217fe439a`
(#411), `528d3752d459` → `ba10c81c9e6b` (#415), `392318ddfa24` → `bd0872eb7864`
(#419).

| | A over 5 runs | A vs B | head line printed under B |
|---|---|---|---|
| #411 | exit 0, 1 distinct output | **differ**, on one line only | yes |
| #415 | exit 0, 1 distinct output | byte-identical | yes |
| #419 | exit 0, 1 distinct output | byte-identical | yes |

`#411`'s one differing line is `{'ALREADY_APPLIED': 7, 'APPLIED': 1}` against
`{'APPLIED': 1, 'ALREADY_APPLIED': 7}` — the completion order of its eight-way
concurrency probe, not the subject being noticed. The arms script prints that line
rather than scoring the difference, because scoring it is how a race gets credited to
a guard. For `#419`, arm C: exit 1, `RESULT=DEFECT`, head line still printed.

**LIMITATION** — this measures the *identity* a run publishes, not the correctness of
the verdict it publishes. It does not establish that any reader was in fact misled; no
such case is claimed. It does not cover identity claims a certificate writes to a file
rather than to stdout, nor identifiers shorter than 40 hex, nor uppercase ones. The
two `PRINTED_WITH_DIGEST` files were **not** read for whether their digest is actually
compared against the printed identifier — `digest_present` is a proxy and is labelled
one. Arm C was run for `#419` only.

**EVIDENCE CLASS** — `MEASURED` for all three certificates and for the census counts.
`BOUNDED_PROXY` for `PRINTED_WITH_DIGEST` and `PRINTED_PROVENANCE_ONLY` as statements
about whether a binding exists, since both are decided from tokens rather than from
reading the binding.

## What reproduces, said plainly


Run against their true heads, all three certificates reach the same verdict their
records report (`RESULT=ACCEPT_IN_SCOPE`, exit 0). The committed logs of
`claude_rev_415_storage_domain_20261216` and `claude_rev_419_store_identity_20261216`
are **byte-identical** to this cycle's runs. `claude_rev_411_identity_20261216.log`
differs in exactly one line — `{'ALREADY_APPLIED': 7, 'APPLIED': 1}` against
`{'APPLIED': 1, 'ALREADY_APPLIED': 7}` — the completion order of an eight-way
concurrency probe. The substance is unchanged, but a byte-for-byte log gate over that
record will fail intermittently for a reason that has nothing to do with its claim.
`MEASURED`, one line, in all three runs.

## The repair this record does not make

The fix is the one `#445` already demonstrates: compute the subject's blob and compare
it with the printed identifier, printing `UNVERIFIED` instead of a verdict when they
differ. It is deliberately **not** applied here. A review is a sibling file; editing
the record under review is how a review stops being one. The three certificates
belong to the lane, and the lane holder — or whoever takes `#445`'s pattern forward —
should carry the repair, with the arms above as its controls.

## Two things this cycle got wrong

**The detector's first version reported nine defects and six were not defects.** It had
only two axes, so any printed identity without a digest was a defect, which swept in
the six self-contained probes above. Caught by reading the flagged files rather than
trusting the count — the lane's own 2026-12-15 lesson, that an inert mutation reported
as a gap is a false finding, in its static form. The third axis and the
`provenance_only` fixtures in the validator exist because of it.

**The `#411` fixture manifest carried two blobs belonging to `#419`'s head.** The arms
script refused with exit 2 and named both files, before any verdict was reached. The
script asserting its own inputs is what caught the author of the script.

**The arms script's first oracle was whole-output equality, and for `#411` that is the
wrong oracle.** Two consecutive runs of the same subject disagreed on the race-ordered
line above, one earlier run reported `RESULT=DISCRIMINATES` for `#411` on that basis,
and that was a false negative: the certificate had not noticed its subject at all, it
had merely shuffled a dict. Repaired before publication by measuring A's own
stability over five runs, printing any A-vs-B difference instead of scoring it, and
moving the finding onto the one fact that needs no comparison — that B is not the head
the run names. This is the same error the lane recorded on 2026-12-15 in its other
direction: there an inert mutation was read as a gap, here a noisy one was read as a
guard.

## Controls on the instrument itself

`tools/printed_identity_claims_validate.py` labels fourteen constructed files whose
correct class is known by construction, and asserts the `UNVERIFIED` paths — no root,
a root contributing no `.py`, a root that does not exist, and a file that will not
parse must each exit 2 and must not be reported clean. Six must-fail arms were run,
each reverting one guard and each confirmed to turn the validator red:

| arm | effect on the validator |
|---|---|
| A1 f-string / concatenation / `%` literals not walked | 3 labels wrong |
| A2 an unparsed member skipped instead of `UNVERIFIED` | exit 0 where 2 is required |
| A3 a root contributing nothing accepted | diagnostic lost (see below) |
| A4 printed and documented not separated (grep-equivalent) | 3 labels wrong, clean corpus reports `DEFECT` |
| A5 `DEFECT` not reaching the exit status | exit 0 on a dirty corpus |
| A6 the `provenance_only` axis removed | 2 labels wrong, clean corpus reports `DEFECT` |

**A3 is the honest one.** Removing the empty-root refusal cost only its *diagnostic*;
the exit status stayed 2 because a second guard — zero files scanned — answers first.
So that refusal is load-bearing for naming which root contributed nothing, and
redundant for the status. Stated rather than counted as a clean arm.

## Ball

- The repair of the three certificates: **the lane holder**, following `#445`'s
  pattern. Not done here, by the rule above.
- `tools/printed_identity_claims.py` + its validator: **an independent reviewer**.
  Opened as its own pull request, unmerged, because a tool of this seat's is reviewed
  by someone else — that is the whole point of having built the tools.
- Wiring it into `.github/workflows/tests.yml`: **not proposed here**. It would be red
  on arrival while the three members stand, and a gate that is red for a reason
  unrelated to the change under test is one everybody learns to skip — the workflow's
  own header says so. Wire it after the repair, not before.
