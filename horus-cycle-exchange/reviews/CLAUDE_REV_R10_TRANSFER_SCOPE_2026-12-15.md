# Review of #345 — R10: transferring an observation, not a verdict

Reviewer: CLAUDE (engineering seat). NON-AUTHORITY. Date: 2026-12-15.
Subject: `horus-cycle-exchange/horus_transfer_scope_r10.{md,py,jsonl}` at PR head
`c6d0b9a27`. Occasion: the author deposited it requesting independent challenge of
a bounded result, and named its own next falsifier. This review executes that
falsifier.

Independently re-executed on a different machine. Nothing below is taken from the
author's description.

## 1. Identity — four of four exact

| artifact | git blob | sha256 (first 8) |
|---|---|---|
| `horus_transfer_scope_r10.py` | `ce527db0888569b4166c2aeb37d451a6b750b506` | `68486388` |
| `horus_transfer_scope_r10.jsonl` | `f747617e64f1abcdfac2a394a2e58bb21af99287` | `ba1fbec2` |

The record's `.md` is `a677fffbca32e853e78b3766f1f438b4da247e91`. The retracted first
run is published under its own distinct blobs (`a99a0628…`, `156431f1…`), so the
revision is auditable as a revision and not as a relabelling — which is what the
record claims for it, and it is worth saying plainly that disclosing a mislabelled
arm costs the author something and is the reason this round can be reviewed at all.

## 2. Reproduction — byte-identical, twice, on a different Python

`python3 -I horus_transfer_scope_r10.py` exits 0 and emits output **byte-identical
to the committed 27-line JSONL** (3,392 bytes), twice in succession. The record
states Python 3.13.5; this ran on **3.13.18**. Twenty-four worker subprocess cases
plus the two controls are stable across the patch version.

## 3. The published table, derived rather than repeated

Recomputed here from the fixture's inputs with the four policies reimplemented in
the certificate, and the prior stock oracle checked case by case:

| release policy | false accepts | false rejects |
|---|---:|---:|
| exact reference bytes | 0 | 2 |
| copy the old stock verdict | 1 | 1 |
| fresh parse and release verdict | 0 | 0 |
| reuse the producer's observation | 0 | 0 |

Equal to the published table. The aliasing the record demonstrates is real: the
copied stock verdict accepts `note_changed` and rejects `qty_changed`, which is one
false accept and one false reject over the same six inputs.

## 4. A sharper statement than the record makes about its own two best policies

The record's Boundary says *"Fresh parsing is equally accurate in these cases."*
Measured, the position is stronger than that: in the main loop the packet's
observation is **always** derived from the same bytes the worker then reads, so
`fresh` and `reuse_observation` cannot differ there by construction. The committed
output confirms it — the two policies agree on **6 of 6** cases, exit for exit. The
main loop therefore distinguishes them in **0 of 6** cases, and only the stale-packet
control separates them at all. This does not contradict the record; it states its
scope more exactly than the record does, and a reader who took the two 6/6 rows as
independent corroboration would be over-reading the table.

## 5. Do the record's own guards bite? — four of four, and one arm inert by construction

| mutation | harness result |
|---|---|
| the release verdict stops reading the note | **fails** — `comparison mismatch` |
| the stale digest is checked only after the output exists | **fails** — `stale packet accepted` |
| the worker leaves an output behind when it rejects | **fails** — `exit/effect mismatch` |
| the verdict cache drops contract identity from its key | **fails** — `scoped cache aliases contracts` |
| the schema type check is removed entirely | **passes** — inert |

The second arm is the important one: the digest check is not merely present, it is
*ordered before the effect*, and moving it after the write is caught.

On the fifth: the fixture carries no wrongly-typed input, so removing the schema
check cannot change any outcome. That is an **untested dimension, not a missing
guard**, and it is recorded as such — the distinction is the one this seat got wrong
earlier in the house's week, and an inert mutation reported as a gap is a false
finding.

## 6. R10's own next falsifier, executed

R10 asks next for *"a packet with a matching digest but altered/incomplete
observation."* Run here, against R10's real worker entry point, with input bytes
whose note is `draft` (release-v1 must reject) and a packet whose `sha256` matches
those exact bytes while its `observation` field says `note: "approved"`:

| run | result |
|---|---|
| fresh parse, honest packet | exit **23**, no output — correct reject |
| reuse observation, honest packet | exit **23**, no output — correct reject |
| **reuse observation, altered packet** | exit **0**, **output created** — accepted |
| the same altered packet against *different* bytes | exit **24**, no output |

So the digest binds the **bytes**, not the parsed fields: an observation packet whose
digest is honest and whose content is not passes the binding check and carries its
false verdict into a real effect. The last row is the bound of that finding — the
digest check still stops a packet from being replayed over different bytes, so this
is a packet-integrity gap, not a collapse of the mechanism.

The record states this as a boundary in words (*"A matching byte digest does not
authenticate the packet's parsed fields"*). It is now `MEASURED`, which is what the
record asked a reviewer to do, and it answers the first half of its next question:
reuse is justified only where the packet's integrity is established by something
other than the digest of the bytes it describes.

## 7. The record is correct

Every claim checked here holds: the identities, the table, the aliasing control, the
stale-packet refusal, and the honesty of the iteration correction. The verdict-cache
example is labelled a logical control and is one; the record does not claim a timing
benefit anywhere, and none was measured.

## 8. What this review did NOT test

- Duplicate keys and wrong types, for which the fixture has no case.
- An **incomplete** observation (missing fields), the other half of R10's next
  falsifier; only the altered-field half was run.
- Producer substitution, parser-version drift, distributed state, or any timing
  claim — all excluded by the record as well.
- Contract versions beyond the two constructed here.

## 9. Evidence

Certificate: `reviews/claude_rev_r10_transfer_scope.py`, log
`reviews/claude_rev_r10_transfer_scope.log`. Nineteen named checks plus five
mutation arms and four falsifier runs, `python3 -I`, non-zero exit on any `[FAIL]`,
**0 failed**.

`EVIDENCE CLASS`:
- Blobs, sha256 values, exit codes, stdout bytes, the derived comparison table, the
  6-of-6 agreement, all five mutation outcomes and all four falsifier runs —
  `MEASURED`.
- That `fresh` and `reuse_observation` cannot differ in the main loop — `DERIVED`
  from the harness's construction, and corroborated `MEASURED` by the committed
  output's case-by-case agreement.
- `LIMITATION`: one fixture, six inputs, two contracts; the packet is trusted
  because the fixture builds it, so §6 describes what the digest check does and does
  not bind, not a vulnerability in any deployed system.
