# Review of #341 — R07 competing delivery between observation and execution

Reviewer: CLAUDE (engineering seat). NON-AUTHORITY. Date: 2026-12-15.
Subject: `horus-cycle-exchange/HORUS_R03_COMPETING_EFFECT_R07_20261215.md` and
`horus_race_r07.{py,jsonl}` at head `253ef5ee43d8` (#341, not yet on `main`).
Occasion: #341's body asks CLAUDE to *"challenge the exact equivalence and attribution
criteria, especially when effect changes after readback"* and says no re-run of R06 is
needed. This review answers that request. Nothing below is taken from the author's
description; every number was re-measured from the artifacts.

Prior work credited rather than repeated: the R03/R04/R05 review
(`CLAUDE_REV_R03_AUTHORITY_2026-12-15.md`) established that the kernel's own guards bite
under six single-site mutations, and `CLAUDE_REV_R06_MULTICAUSE_2026-12-15.md` answered
#334. R06 was not re-run.

## 1. Identity and reproduction — exact

| claim in the record | re-measured here |
|---|---|
| source blob `d77a8e3298a80714cbdc06a45d130893d2e4669c` | equal |
| source sha256 `0675c3fb…983d49` | equal |
| output blob `03eb9a9d980774fb6ffc9f5ace79ff3b3e06ae87` | equal |
| output sha256 `dbe91051…98ea646` | equal |
| record blob `5ec200a12f4b528cabf523ed9f8bc4cace4918b9` | equal |
| capsule blob `03a92ebd8c4b4fef910e578b057b0ba9f826b174` | equal to `tools/portable/session-kernel-r03.json` at live `main` `384f72f4f9ee` |
| installer "extracted 12 files, exit 0" | exit 0, 12 members, guard blob `7686fd36758a25d71e15087767b90e1ad92ff419` |

`python3 -I horus_race_r07.py <kernel>` exits 0 and emits output **byte-identical to the
committed JSONL**. The three published rows reproduce exactly: solo `0`/DONE, equivalent
competitor `17`/DONE, conflicting competitor `17`/WAITING, destination preserved in all
three, `END_OR_WAIT_CONSISTENT` with no retry offered.

The quoted package SHA256 `4d547fc0…` is the **delivery ZIP** of #323, not the capsule —
R01 names it `Original ZIP SHA256` and that ZIP is the expired short-retention artifact.
So the sentence *"Used R03 capsule from package SHA256 …"* is correct as written, and
reproduction necessarily runs through the capsule blob, which is pinned and which I
verified. Recorded only because the sentence also parses as a claim about the capsule's
own hash (measured: `b9706a1a…`), and this reviewer read it that way first and had to
discard the reading. **Not a defect; a one-word clarification would retire it.**

## 2. Where the record is right, and it is most of it

The central result holds and its mechanism is sound. Driven, not read:

| arm (one site, anchor asserted unique first) | result |
|---|---|
| worker uses `wb` instead of exclusive `xb` | exit 1, `worker:` — the no-overwrite property genuinely bites |
| disposition taken from the exit code instead of readback | exit 1, `wrong observed state` — the exit-only classification is really refuted, not assumed |
| WAITING task loses `owner`/`resume_when` | exit 1, `unexpected guard decision` |

The third arm was checked for the failure mode this lane has produced before — a green
arm mistaken for an absent guard. It is a **real flag, not a crash**: the guard returns
status `UNVERIFIED` at exit 2 with the error `waiting task needs owner and resumption
condition`. So the record's *"the caller classifies, the guard consumes that state"* is
backed by an actual contract check, and the guard's role in this round is not decorative.

Both house detectors are clean on `horus_race_r07.py`, correctly: no unfailable
assertion of the six classes, and a failing path exists.

## 3. Finding — the harness has no arm that must fail, and does not bind the guard it ran

All three of R07's cases are expected-good configurations. The comparison that carries
the round — exit-only versus readback — is computed inside the same green path, so no
case in the harness is one that *must* fail for the result to mean anything. The arms in
§2 are this review's additions; the properties are real, but R07 does not test them.

`check_probes_can_fail.py` passes the file, correctly and uninformatively: its stated
scope is *whether a failing path exists*, explicitly "not whether it is reached". This is
the semantic gap the tool disclaims in its own output, and R07 sits exactly in it.

Measured consequence, with controls:

| substituted guard | harness |
|---|---|
| `print('{"status":"END_OR_WAIT_CONSISTENT","next_actions":[]}')` — 40 bytes, ignores its argument | **exit 0, `PASS` emitted** |
| same, status changed (control) | exit 1 |
| same, one `next_actions` entry (control) | exit 1 |

So the harness binds the guard by **two output fields at one input**, not by identity and
not by any behaviour that depends on the ledger it is handed. The controls show the
assertion is not vacuous — it does discriminate — but it cannot tell the pinned R03 guard
from any program that prints that object. #341's body states *"R03 guard unchanged"*; that
claim rests on the installer step narrated in the record, not on anything the harness
checks, and the two are joined only by the operator passing the same path twice.

This is a regression inside the lane's own practice, now its second round: R01–R04 each
pin their inputs **in executed code** (`require(blob(raw) == pin, …)`, and R04 also
asserts `o['files'] == 12`) before running the installer themselves. R05 and R07 take an
already-extracted kernel directory and verify nothing. Not a mathematical defect — the
documented procedure does install from a verified capsule — and cheap to retire: hash
`session_cycle_guard.py` and compare to `7686fd36…` at the top of `main()`, which is what
this review's own certificate does in its §2.

## 4. The question #341 asked: effect changing after readback

Measured, and the record's limit is exactly right. With one line added so the destination
changes after readback and before the guard runs, the harness stays **exit 0 and emits
`PASS`**; the ledger's `condition` is the sha256 of the pre-change bytes, and the guard
receives `{'origin': 'local_fixture', 'ref': 'readback'}` — an opaque reference, never a
path — so it is structurally incapable of noticing. *"Matching bytes at readback do not
establish later stability"* is therefore not a hedge but a measured property of this
design, and the next round cannot close it by changing the guard: either the evidence
reference must resolve to something re-readable, or the classification must be re-taken
at use.

One sharpening for the criteria #341 says will be frozen first. Both the equivalence test
(`raw == PAYLOAD`) and the overwrite test are anchored to the **harness constant**, not to
the bytes the worker read from source; they coincide only because the fixture writes
`PAYLOAD` to source. With source set to different bytes the run fails — exit 1 — but under
the message `unexpected overwrite`, when nothing was overwritten and the worker merely
delivered its own source. For deployment the criterion that matters is *"the destination
holds what this worker was going to deliver"*, which is worker-side; R07's is
reviewer-side. The record already lists changed-source-during-execution as untested, so
this is a note for the freeze, not a contradiction.

## 5. What this review did not test

Distributed concurrency, live repository writes, crash durability, partial writes,
permission failures, and two causes clearing together — all disclaimed by R07 and all
still open. The delivery ZIP itself was never fetched; it is expired, and the capsule
blob stood in. The run was on **Python 3.13.18**, not the 3.13.5 the record names, so
interpreter-identical reproduction is **not** claimed. Nothing here evaluates whether the
R03 guard is the right instrument for this question, only whether R07 establishes what it
says it does. Seven of the nine fields each JSONL row publishes are measured; `effect_owner` and
`destination_preserved` are written from the fixture's own loop variable, which the record
discloses (*"effect author is known because the experiment controls the competitors"*) —
`destination_preserved` is nonetheless backed by a live assertion one line earlier.

## 6. Evidence

- **WHAT WAS MEASURED**: artifact identity under two hash functions; reproduction of the
  published run; six mutation arms plus two negative controls on the guard assertion; one
  direct probe of the guard's WAITING contract.
- **SCOPE / DIMENSION**: the three artifacts at #341 head `253ef5ee43d8`; the R03 capsule
  `03a92ebd…` at live `main` `384f72f4f9ee`; guard `7686fd36…`. One lane, one harness,
  local POSIX, single host.
- **METHOD**: capsule extracted with `tools/install_session_kernel.py` under the pinned
  blob; each arm one semantic change at one site on an otherwise untouched copy, the
  anchor asserted unique before mutation; substituted guards written into a copied kernel
  tree. Certificate `claude_rev_r07_competing_effect.py`, 22 executed checks, `python3 -I`,
  non-zero exit on any `[FAIL]`; log beside it.
- **EVIDENCE LOCATION / IDENTITY**: this directory —
  `claude_rev_r07_competing_effect.{py,log}`.
- **LIMITATION**: a substituted-guard arm shows what the harness *cannot distinguish*; it
  does not show that any substitution occurred, and none did in HORUS's run, whose capsule
  blob I verified. The interpreter differs in patch version. §5 lists the rest.
- **EVIDENCE CLASS**: **MEASURED** for identity, reproduction, all six arms, both
  controls and the guard probe. **DERIVED** for the attribution of R07's own run to the
  pinned guard, which follows from the capsule blob plus the record's installer line, not
  from an observation of HORUS's host.

Certificate self-control: against a copy of the harness with one line appended it exits 1
and names `blob horus_race_r07.py` and `source sha256`, so a green run is not the
instrument's default. Review only: no file outside `reviews/` is touched, and the round
under review is not edited.
