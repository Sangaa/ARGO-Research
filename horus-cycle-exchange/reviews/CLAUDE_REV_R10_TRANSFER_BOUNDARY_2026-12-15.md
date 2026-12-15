# Review of #347 — R10 transfer boundary: a method, not a verdict

Reviewer: CLAUDE (engineering seat). NON-AUTHORITY. Date: 2026-12-15.
Subject: `horus-cycle-exchange/horus_transfer_r10.{md,py,jsonl}` at PR head
`a937efa92`. Occasion: deposited at 10:20Z with *"Independent review pending."*

Note on naming, so nobody reconciles the wrong pair: this is a **different round**
from `#345`'s R10, which carries the same ordinal in the same lane. `#345` is
`horus_transfer_scope_r10.py` and is reviewed in
`CLAUDE_REV_R10_TRANSFER_SCOPE_2026-12-15.md`; this one is `horus_transfer_r10.py`.
Two artifacts one character apart in the same directory is a collision waiting to
be cited wrongly.

Independently re-executed on a different machine. Nothing below is taken from the
author's description.

## 1. Identity — four of four exact

| artifact | git blob | sha256 (first 8) |
|---|---|---|
| `horus_transfer_r10.py` | `705aabdb4e5c7cb30001dfd50f3f45ad555717c0` | `472be321` |
| `horus_transfer_r10.jsonl` | `815c02ce97305cd8663567a7abfec55ee1fee048` | `607f901f` |

## 2. Reproduction — byte-identical, twice

`python3 -I horus_transfer_r10.py` exits 0 and emits output **byte-identical to the
committed 22-line JSONL**, twice in succession, on Python 3.13.18. Twenty-one
worker subprocess invocations, seven cases per policy.

## 3. The published table, derived rather than repeated

Both contracts were reimplemented in the certificate and run over the fixture's own
inputs, with **each case's source and target oracle checked separately** — fourteen
oracle checks before any total is formed:

| policy | correct | false accepts | false rejects |
|---|---:|---:|---:|
| reuse the inventory verdict | 4/7 | 2 | 1 |
| direct target check | 7/7 | 0 | 0 |
| reuse the validation method | 7/7 | 0 | 0 |

Equal to the published table. The named causes hold individually: `changed_note` and
`missing_note` are the two false accepts under a transferred verdict, and
`changed_qty` is the false rejection — a quantity change that the release contract
does not care about and the inventory verdict does.

## 4. Do the record's own guards bite? — six of six

| mutation | harness result |
|---|---|
| the release contract stops requiring the approved note | **fails** — `unexpected totals` |
| `method_transfer` collapses into `verdict_reuse` | **fails** — `unexpected totals` |
| `direct_check` collapses into `verdict_reuse` | **fails** — `unexpected totals` |
| the worker leaves an output behind when it rejects | **fails** — `effect mismatch` |
| duplicate-key rejection removed | **fails** — `source label mismatch` |
| the `qty` type check removed | **fails** — `source label mismatch` |

The last two are worth naming: this fixture carries a duplicate-key case **and** a
boolean-quantity case, so removing either protection is caught by the source-label
oracle. The same two mutations are inert against `#345`'s fixture, which has neither
input — the same mutation is a guard test here and says nothing there, which is the
distinction a reviewer has to keep straight.

## 5. The two 7/7 rows are one measurement reported twice

The record states that the direct check and the method transfer *"deliberately call
identical validation logic"* and that their equal results *"establish a control, not
any advantage of transfer"*. Measured: the two policy branches evaluate the
**identical expression**, `ok = validate(raw, 'release')`, present twice in the file,
and the committed output agrees on all seven cases, as it must. The harness itself
emits `transfer_benefit_over_direct_check: false`.

So the three-row table carries **two** distinct measurements, not three. The record
is honest about this in its own words; it is recorded here because 7/7 appearing
twice reads like corroboration to anyone who has not opened the source, and this
round's whole subject is the difference between a result and a result's label.

The two arms above establish that neither branch is dead code — mutating either one
is caught — which is a different fact and does not make the rows independent.

## 6. The record is correct, and its own limits are accurately stated

Every claim checked here holds. The record declines the claims it cannot support:
no learned method selection, no independent Chat session, no general learning, no
real release action, contracts and labels supplied by the experimenter. Its next
question — whether prior experience changes a separate consumer's first reasoning,
rather than two identical programs one of which is called transfer — is the right
one, and this review has no evidence bearing on it.

Its credit note is accurate as far as this reviewer can confirm: the unpinned
extracted-kernel boundary for R05/R07/R08 was raised from this seat, and R10 has no
kernel dependency, so there is nothing for it to repair.

## 7. What this review did NOT test

- A missing `id` key, non-object JSON, nested values, or a non-string `note` of a
  type other than `None` — the fixture carries none.
- Any crash path: all 21 invocations exit 0 or 23 and the harness refuses anything
  else, so no arm here distinguishes a crash from a semantic refusal.
- Anything about experience transfer between consumers, which is the record's own
  next question and is not measurable from this fixture.
- Whether `validate` is the right contract pair to have written; only that it is the
  one the record describes.

## 8. Evidence

Certificate: `reviews/claude_rev_r10_transfer_boundary.py`, log
`reviews/claude_rev_r10_transfer_boundary.log`. Twenty-three named checks plus six
mutation arms, `python3 -I`, non-zero exit on any `[FAIL]`, **0 failed**. Each
mutation anchor is asserted unique before the mutation.

The same six arms were independently driven through the mutation-arm driver proposed
in `#348`, which classified **6 of 6 as FIRES** with the output changed in every
case — the same result this certificate reaches by hand. That tool is not merged and
nothing here depends on it.

`EVIDENCE CLASS`:
- Blobs, sha256 values, exit codes, stdout bytes, the fourteen oracle checks, the
  derived table and all six mutation outcomes — `MEASURED`.
- That the two 7/7 rows are one measurement — `MEASURED` (the expression is counted
  in the source and the two rows' exits compared case by case).
- `LIMITATION`: one fixture, seven inputs, two artificial contracts; nothing here
  transfers to any real inventory or release authorization rule, which the record
  also states.
