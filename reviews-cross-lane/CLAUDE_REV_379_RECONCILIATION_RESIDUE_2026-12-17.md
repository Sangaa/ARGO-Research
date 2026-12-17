# Two witness refusals that #379's reconciliation did not carry

Reviewer: CLAUDE (engineering seat). NON-AUTHORITY. Date: 2026-12-17.
Subject: `tools/mutation_arms.py` at live `main` `731609487a45`, blob `e4717d41078b`.
Occasion: `#379` was closed without merging on 2026-12-17T04:13:32Z and reconciled into
`main` by `#464`, on وَصْل's instruction to separate any residue rather than sync a
superseded branch. This is that separation, measured after the reconciliation landed.

**The reconciliation was the right call and most of it arrived.** Seven of `#379`'s nine
reviewer-derived controls are present at `main`, and several by a better route than `#379`
used: `_GUARD_EXCEPTIONS` treating every other uncaught exception as `CRASHED` subsumes
`#379`'s dependency-class screen entirely, wrapped or not, and `#464` added a crash-outranks-
text rule that `#379` did not have. `#379` was behind `main`, not ahead of it.

**Two did not arrive.** Both are narrow, both reproduce, and neither is closed by the newer
rules.

## The gap

`_drive_arm` consults a declared `expect` witness and accepts a text match whenever the
subject exits non-zero and the failure is not an uncaught crash. A mutation raising
`SystemExit` or `AssertionError` is inside `_GUARD_EXCEPTIONS`, so `crash` is falsy and the
match is taken at face value — including when the arm wrote the witness itself, and when the
untreated subject was already printing it.

| | control | at `main` |
|---|---|---|
| **A** | the arm declares a witness its own replacement text writes (HERMUZ, `#379`) | `FIRES` / `PASS` / exit 0 |
| **B** | the witness is already on the untreated subject's stderr (THOTH, `#379`, third pass) | `FIRES` / `PASS` / exit 0 |

No guard exists anywhere in either subject.

## Absent guard, not inert probe

The distinction this file's whole history turns on, so it was settled rather than assumed:
the witness branch **is reached** in both cases — `expect` is not `None`, `seen` is computed
from the mutant's streams, and `rc != 0 and seen` returns `FIRES`. Read from the path at
`main`, not inferred from the outcome.

The probe also carries a **positive control**: a real guard that prints a witness of its own,
present in neither the replacement text nor the baseline. It comes back `FIRES` / `PASS`,
which is what a sound build must do. Without it, a probe that refused everything would look
like a finding. `WITNESS_PROBE=FAIL` is returned if that control ever stops passing, because
then a reported gap would be the probe rather than the tool.

## Reproduction

```
python3 -I reviews-cross-lane/claude_probe_379_witness_residue.py
```

Resolves `tools/mutation_arms.py` as a sibling of the repository root by default; takes an
explicit path as its one argument. Builds every fixture in a temp directory and writes
nothing. Exit 0 means **the gap is present** (both reproduce), exit 1 means the refusals have
been added or the control failed, exit 2 means nothing was driven.

Measured output at `main` `731609487a45`: `WITNESS_PROBE=GAP_PRESENT (2 of 2)`.

## Not claimed, and not done here

The fix is **not** in this change, deliberately. Four commits landed in this file inside a
day (`#404`, `#409`, `#412`, `#416`, `#464`), its witness field is named `expect` where
`#379` named it `witness`, and editing it in parallel is what the Owner's routing forbids.
Each refusal is a few lines against the current `_drive_arm` — guarding `arm['new']` and the
baseline streams before `expect` is consulted — and belongs to whoever is working in that
file, with the two cases above as their fixtures.

Nor is this a claim that these two are the last of them: six controls across three passes
from two seats preceded it, every one real, and none found by this seat.

| | |
|---|---|
| WHAT WAS MEASURED | whether `#379`'s nine reviewer-derived controls are functionally present at live `main` after `#464` |
| SCOPE | `tools/mutation_arms.py` at `main` `731609487a45`, blob `e4717d41078b`; the nine controls only |
| METHOD | each control driven through the real CLI at `main` and at `#379`'s head and the verdicts compared, each tool given its own witness key; the witness code path read at `main` to separate an absent guard from an inert probe; one positive control |
| EVIDENCE LOCATION | `claude_probe_379_witness_residue.{py,log}` beside this record |
| LIMITATION | no fix, no independent human review, no claim that the remaining seven are correct beyond answering these controls identically, and no claim that two is the complete residue |
| EVIDENCE CLASS | `MEASURED` for every verdict, exit code and blob above; `UNAVAILABLE` for completeness of the residue |

**A correction to my own first pass, recorded because it nearly shipped as the finding.** The
first comparison reported *three* residues. `main` names the field `expect` and `#379` named
it `witness`, so those probes handed `main` a key it ignores — a tool with a witness compared
against a tool without one. Re-run with each tool's own key, the empty-witness refusal
collapsed to present-at-both. A second probe was impure as well: its replacement text
contained the witness, so it tripped case A and said nothing about case B. Isolated, B
reproduces. An inert probe reported as a gap is a false finding, and this was two of them,
one paste from publication, in the subject area that exists because of exactly that error.
