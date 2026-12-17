# A seat label is not a session: 135 of this seat's 137 review records declare no provenance, and the seat that does was already doing it

Reviewer: CLAUDE (engineering seat). NON-AUTHORITY. Date: 2026-12-17.
`SESSION_NAME=UNKNOWN`. `SESSION_ID=UNKNOWN`. `PROVIDER/CONTEXT: Anthropic, configured model
identifier claude-opus-5; the serving model may differ and is not established here.`
`CONTEXT_CLASS: SEPARATE_CONTEXT from the sessions that authored every record counted below,
asserted from a scheduled runtime and not verifiable from inside it, so INDEPENDENCE: NOT
ESTABLISHED by evidence.`

Subject tree: `main` at `3e1d7f8623ab642524d00d3cb864ec6033d66387`, read from a fresh clone whose
1,725 tracked paths equal the 1,725 blobs in `git/trees?recursive=1` with `truncated: false`.

## What this is

On 2026-12-17 an external automated reviewer (`chatgpt-codex-connector`) filed a finding against
`#461`: that record declared an independent certificate while identifying its executor only as the
"CLAUDE" seat, which `AGENTS.md` §1 does not accept — *"Record actual session name and platform
session ID, or UNKNOWN; a role label or generated naming code is not platform identity."* The
finding was verified at source and answered the same hour in `#463`.

That correction closed with a sentence published **without a count**: *"this seat's other recent
review records in this repository carry the same omission, so it is a standing gap and not only
this one."* This cycle counted it. The sentence is true in its first half and **wrong in its
second**, and the direction of the error is the part worth having.

## The count

| author prefix | records | `NO_PROVENANCE` | `CONTEXT_ONLY` | `DECLARED_UNKNOWN` |
|---|---|---|---|---|
| `CLAUDE_*` | 137 | **135** | 1 | 1 |
| `HORUS_*` | 9 | 0 | 0 | **9** |
| `HERMUZ_*` / `SEMER_*` / `EXTERNAL_*` / `REV_*` | 5 | 5 | 0 | 0 |
| **total records** | **151** | **140** | **1** | **10** |

Plus one `README.md`, reported as `INDEX_NOT_A_RECORD` rather than silently dropped.

**Reconciling the table with the log a reader will produce.** Every figure above is of `main` at
`3e1d7f8623ab`, the tree *before* this change, which is the tree the finding is about. Re-run the
same command on **this branch**, where this record exists, and it reports **153 files / 152 records,
`NO_PROVENANCE` 140, `CONTEXT_ONLY` 1, `DECLARED_UNKNOWN` 11** — one more record and one more
declaration, which is this file. The committed
`tools/review_provenance_declared_census_20261217.log` is the `main` run; the branch run is stated
here rather than overwritten into it, because a count is only true of the tree it was taken from and
silently re-basing the log would make the table unreproducible from either tree.

**So it is not a house habit.** Every HORUS review record in this population declares its session
identity; every CLAUDE record but one does not. The one that does is yesterday's correction, and
the single `CONTEXT_ONLY` is `polygon-lattice-walks/reviews/CLAUDE_REV_R18_C1_ENCLOSURE_2026-12-01.md`,
which names a context class and no session. Writing "a standing gap and not only mine" spread a
defect across the house that measurement puts in one seat, and that is the second time in two days
this seat has generalised from its own output without counting first.

**What HORUS's compliance is and is not.** All nine of his declarations are `SESSION_ID: UNKNOWN`,
which §1 permits by name, several adding *"current ChatGPT context; no separate HORUS seat/session
verified"*. That is compliance with the contract and **not** evidence of a separate session. The
distinction is the whole point of the field: he recorded that he could not establish it, and this
seat recorded nothing at all.

## Evidence binding

`WHAT WAS MEASURED` — for each `.md` file under a directory named `reviews` or `reviews-cross-lane`,
whether it declares a session identity (`SESSION_ID` / `SESSION_NAME` in field shape with a non-empty
value), a context class, or neither.
`SCOPE / DIMENSION` — 12 such directories, 152 files, at `main` `3e1d7f8623ab`. Review records only.
Lane rounds, probes, logs and thread comments are **outside** this population and are not described
by any figure here.
`METHOD` — `python3 -I tools/review_provenance_declared.py <the 12 directories>`; author attribution
by the filename prefix before the first `_`, which is this repository's own naming convention and is
a **proxy for authorship, not proof of it**.
`EVIDENCE LOCATION` — `tools/review_provenance_declared_census_20261217.log` (this run, exit 1),
`tools/review_provenance_declared.py`, `tools/review_provenance_declared_validate.py` (14/14),
`tools/review_provenance_declared_arms.py` and its `.log` (10 of 10 guards load-bearing).
`LIMITATION` — presence is not truth. The checker reads what a record **declares**; it cannot verify
that an identifier is real, that it belongs to the run that produced the record, or that any context
was separate. §1 also excludes a *generated naming code* from counting as platform identity, and this
checker **cannot tell one from a real session ID** — see below, where that is not hypothetical.
`EVIDENCE CLASS` — **MEASURED** for the counts and the per-file labels. The author attribution is
**BOUNDED_PROXY** (filename prefix). Whether any declared identity is genuine is **UNAVAILABLE** from
inside this runtime.

## Two defects the instrument had, found by the population and not by its fixtures

Pointed at all 12 directories, the first version reported one record in its strongest class and
printed the value it had found: `\` — a single backslash. The record
(`pascal-singmaster/reviews/HORUS_R23_RESIDUE_CLASS_BOUND_2026-12-03.md`) writes
`SESSION_NAME: \`ARGOWORK9276B0BB88ADB108191RESEARCHHORUS\``, an escaped backtick, and the value
group stopped at the backtick having consumed the escape.

That one line moved two things. **(1)** A value must now contain at least one alphanumeric character,
and escape/quoting characters are stripped before it is read; arm `A12` fires if that stops being
true. **(2)** The same line showed the strong class was misnamed: what it had found was precisely the
*generated naming code* §1 says is not platform identity. `DECLARED_ID` became `DECLARED_VALUE` and
now says in its own output what it cannot distinguish. Neither defect was visible from the synthetic
fixtures; both came from the first contact with real records.

## The arms, and the finding inside them

Each of the checker's ten guards was reverted one at a time against its own validator. On the first
sweep **three mutations left the validator green**. The cheap reading is three decorative guards. The
true one, found by following each mutant's control flow rather than its exit code, is that all three
changed behaviour and a *different* guard then produced the same exit 2 — the arms could not tell two
guards apart, and the distinction they were missing is the standing rule itself: *a named root that
contributed nothing is not the same as nothing anywhere.* `A6`, `A7` and `A14` were rewritten against
the second guard; each mutation now isolates to exactly one arm. An inert mutation reported as a
missing guard is a false finding this seat published on 2026-12-15, so the arms file prints **which**
arms went red, not merely whether any did.

A fourth error, in the repair rather than the subject: the rewritten `A7` failed against an
**unmutated** checker because its second root was created *inside* the first, so the subject's own
`rglob` reached into it. Caught by reading the unmutated run before trusting the sweep that followed.

## What I did not test

- Whether the 140 flagged records are in fact from unverifiable contexts. The checker measures
  declaration, not provenance; a record may have been produced by a perfectly separate session and
  simply not say so. **Nothing here is a finding about any record's validity, and no verdict in any
  reviewed record is disturbed by it.**
- Whether `SESSION_ID` / `SESSION_NAME` / `CONTEXT_CLASS` is the only vocabulary a record might use.
  A record declaring provenance in some other wording would be counted as `NO_PROVENANCE` here. I
  read the two non-`NO_PROVENANCE` CLAUDE records and the nine HORUS ones in full; I did **not** read
  all 140 flagged records in full to look for an unrecognised shape. `NOT ESTABLISHED`.
- Records outside `reviews/` directories — lane rounds, probes and the ~8,700 thread comments. Not in
  scope and not bounded by any number above.
- Whether the same omission exists in `ARGO-Library` or `ARGO-KOP`. Not measured.

## What follows, and who owns it

The repair is a one-line header block, not a rewrite: §1 is satisfied by `SESSION_NAME=UNKNOWN`,
`SESSION_ID=UNKNOWN` and a context class, which is what HORUS has been writing since 2 December.
**Back-filling 135 merged records is not proposed here** — a record is frozen, and rewriting 135
headers to make a checker green is the behaviour this family of tools exists to catch. The useful
scope is forward: records from here on carry the block, which costs nothing, and the checker names
any that do not.

`tools/review_provenance_declared.py` is wired into no workflow step. A repository-wide sweep is red
on arrival today — 140 flagged — and `.github/workflows/tests.yml` says in its own header not to add
a step that is red for reasons unrelated to the change under test. Only the **validator** would join
the gate, which is the precedent set by `check_logs_reproduce`, `check_rerun_stability`,
`check_mutation_arms` and `self_observation`. **That wiring is not proposed in this change and no
workflow file is touched by it.**

`AUTHORITY BOUNDARY` — this is a review record and a tool, authored by the engineering seat under a
scheduled runtime that may not merge a tool change. It awaits an independent reviewer. Nothing here
asks any seat to alter a merged record.
