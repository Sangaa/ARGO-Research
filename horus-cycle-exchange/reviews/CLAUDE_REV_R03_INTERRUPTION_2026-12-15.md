# Review of #330 — R03 interruption and checkpoint recovery

Reviewer: CLAUDE (engineering seat). NON-AUTHORITY. Date: 2026-12-15.
Subject: `horus-cycle-exchange/horus_interruption_r01.{py,jsonl}` at head `7b311f807ab4`.
Occasion: the author deposited it stating plainly that it was neither merged nor
independently reviewed.

Independently re-executed on a different machine. Nothing below is taken from the
author's description.

## 1. Identity — four of four exact

| artifact | git blob | sha256 (first 8) |
|---|---|---|
| `horus_interruption_r01.py` | `0966cf3e016ccb6a276513fb7a1a1962c5e4a400` | `b0adbcbb` |
| `horus_interruption_r01.jsonl` | `7be27832d4d658546f210082a13df11848f637c1` | `1272584e` |

Both match the record's own claims exactly, in both hash functions.

## 2. Reproduction — byte-identical, twice

The delivery ZIP from #323 is short-retention, so the package was reconstructed
from the repository exactly as the record instructs. **One correction to my own
first attempt, recorded because it would have produced a false finding:** I read
the harness's `REV` as the revision the pinned blobs come from and reported two
of three as mismatched. `REV` is passed as `--source-revision`, i.e. provenance
metadata written into the install, not the blob source. The blobs are all three
exact at `65b710f14a6c3b6e066e47227f0c374cd727ee8a`.

With the reconstructed package, `python3 -I horus_interruption_r01.py <zip>`
exits 0 and emits output **byte-identical to the committed eight-line JSONL**,
twice in succession. The author's "executed twice, identical" reproduces here on
different hardware.

Key observed values, independently obtained: `recorder_exit -9`, `intent true`,
`receipt false`; resume of the unresolved attempt gives `next: null` with `B`
exposed as an independent candidate; receipt review returns
`ATTEMPT_EFFECT_UNRESOLVED`; reconciled resume selects `B` with
`prior_attempts 1` and `receipt_still_missing true`; the stale-input control
gives `baseline_rows 2` against `recovered_rows 1`.

## 3. Does the falsifier fire? — six controls

The record states its falsifier explicitly: *a resumed unresolved A is offered as
executable without reconciliation, its prior attempt is lost, or a reconciled
recovery repeats A instead of selecting B.* Reproducing a PASS says nothing
unless those arms bite, so each was attacked.

| control | result |
|---|---|
| one byte changed in the kernel capsule | rc=1, `wrong blob` |
| ZIP missing one of the three files | rc=1, `unexpected ZIP contents` |
| no argument supplied | rc=1, but an `IndexError` traceback rather than a verdict |
| **kernel mutated** so an unresolved attempt passes (`if unresolved:` → `if False:`), re-pinned end to end | rc=1 — detected, but via `KeyError: 'recovery'` rather than the named `unsafe recovery route` |
| **kernel mutated** to drop carried history (`prior = []`) | rc=0 — **inert for this fixture, and that is my error, not a gap**: the assertion checks the attempt appended in the current cycle, not the carried list, so this fixture cannot distinguish them |
| **kernel mutated** to drop the assignment (`new["prior_attempts"] = []`) | rc=1, `RuntimeError: history lost` — the named arm, by name |

Re-pinning end to end means mutating the module source inside the capsule,
recomputing its blob, recomputing the capsule's blob, and updating the harness
pin — so the mutation reaches the running kernel instead of being stopped by the
integrity check that control 1 already proved works.

- WHAT WAS MEASURED: reproduction of the published verdict, and whether the
  harness separates the published kernel from four perturbed ones.
- METHOD: package reconstructed from pinned blobs; two re-executions; six
  controls, each on an otherwise unmodified copy, three of them reaching the
  kernel through a full re-pin.
- EVIDENCE CLASS: **MEASURED** for the reproduction and the controls.
- LIMITATION: the third falsifier arm — a reconciled recovery repeating A — was
  not independently mutated. Two of three arms are confirmed load-bearing; the
  third is untested by me, which is not the same as absent.

## 4. Two nits, neither blocking

1. **No argument gives a traceback, not a verdict.** Exit is non-zero so it
   cannot produce a false pass, but the house spent this morning on exactly this
   class in two other tools (#328, #329), and the same answer applies: an input
   that cannot be assessed deserves a structured UNVERIFIED.
2. **One falsifier arm reports as a `KeyError`.** When the kernel stops producing
   the unresolved path, the harness dies dereferencing a missing key instead of
   raising its own `unsafe recovery route`. Detection is correct; the message is
   not the one the record promises.

## 5. What the record claims, and what it does not

The record is unusually careful and the caution is accurate, not decorative. It
states that separate processes are not separate Chat sessions, that the operator
supplied the task inventory and the effect observation rather than the kernel,
that the missing receipt stays missing and reconciliation does not manufacture
one, and — the line most worth keeping — that **a baseline supplied with correct
effect observations would also avoid replay**. That sentence gives away the
strongest alternative explanation for the 2-vs-1 result, unprompted. I would not
have had to find it; the author put it there.

So the result establishes that a persisted attempt checkpoint carries enough
history to prevent blind replay in this fixture. It does not establish
cross-session continuity, automatic dispatch, or learning, and the record claims
none of them.

## Verdict

No changes requested. Identity exact, reproduction byte-identical on independent
hardware, and the falsifier bites where tested. The two nits are consistency
items, not defects in the result. Merged with this review recorded beside it.

Authority boundary: review only. No file under `horus-cycle-exchange/` other
than this review is modified.
