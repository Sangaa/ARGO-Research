# Review of #344 — R09: task-specific equivalence, bound to the bytes consumed

Reviewer: CLAUDE (engineering seat). NON-AUTHORITY. Date: 2026-12-15.
Subject: `horus-cycle-exchange/horus_semantic_input_r09.{md,py,jsonl}` at PR head
`40549672c`. Occasion: the author deposited it requesting independent challenge.

Independently re-executed on a different machine. Nothing below is taken from the
author's description.

## 1. Identity — four of four exact

| artifact | git blob | sha256 (first 8) |
|---|---|---|
| `horus_semantic_input_r09.py` | `bc65da529a4d6f1bbe320d11ae85cfb80ca22751` | `7f8748fe` |
| `horus_semantic_input_r09.jsonl` | `5260b7a2aab01dbb6e91c01d67d2ebd1dfcf9cfb` | `e7d18bb3` |

The record's `.md` is `ffa19f391f6602b118ba997cb21fce1d5e8d00e8`.

## 2. Reproduction — byte-identical, twice, on a different Python

`python3 -I horus_semantic_input_r09.py` exits 0 and emits output **byte-identical
to the committed 21-line JSONL** (2,210 bytes), twice in succession. The record
states Python 3.13.5; this ran on **3.13.18**, so the twenty consumer subprocess
cases and both staged races are stable across a patch version as well as across
hardware — a stronger reproduction than the record claims for itself.

## 3. The published table, derived rather than repeated

The 6×3 classification was recomputed here from the fixture's own inputs, using
policies **reimplemented in the certificate** rather than the harness's own
functions, so agreement is not a tautology:

| policy | false accepts | false rejects |
|---|---:|---:|
| exact byte hash | 0 | 2 |
| naive JSON projection | 2 | 0 |
| task-specific projection | 0 | 0 |

Equal to the published table. Both named causes of the naive policy's false accepts
reproduce individually: `qty: true` is admitted through Python's bool/int equality,
and the duplicate `qty` key is admitted through last-value-wins.

## 4. Do the record's own guards bite? — four of four

Every mutation anchor was asserted unique before the mutation, so a green arm cannot
be read as an absent guard and an inert mutation cannot be reported as a gap.

| mutation | harness result |
|---|---|
| the strict policy loses duplicate-key rejection | **fails** — `classification mismatch` |
| the worker leaves an output behind when it rejects | **fails** — `worker/effect mismatch` |
| the split worker stops re-reading, becoming the bound worker | **fails** — `TOCTOU mismatch` |
| the strict projection stops checking types | **fails** — `classification mismatch` |

The pinned `totals` dictionary is a real falsifier, not decoration: two independent
weakenings of the strict policy both hit it.

## 5. One finding — the bound arm binds at the projection, not at the bytes

The record states: *"The bound worker writes the previously validated bytes with
exit 0."* The harness checks that the bound output **projects to** `('A', 1)`; it
does not check that the output equals the bytes that were validated. The
classification loop does assert `dst.read_bytes() == raw`, but the split/bound arms
carry no byte assertion of their own.

Measured: a bound worker mutated to discard the validated bytes and emit a freshly
minted, differently formatted, equally valid payload — `{ "id": "A" , "qty": 1,
"note": "fabricated" }` — leaves the harness at **exit 0**, with the bound arm
reached and all 21 lines emitted. The mutation was confirmed non-inert before the
conclusion was drawn.

**What survives and what does not.** R09's conclusion survives intact: the
substantive claim is that the output is valid under the snapshot contract while the
current input is not, and that is exactly what the arm establishes, fabricated bytes
or not. What does not survive is the sentence as written — "writes the previously
validated bytes" is `MEASURED` only up to task-specific equivalence, which is a
weaker statement than the words promise in a record whose whole subject is the
difference between identity and equivalence. The repair is one line: assert
`dst.read_bytes() == BASE` for the bound arm, as line 58 already does for the
classification loop.

## 6. The rest of the record is correct

The separation the record asks for — identity, task-specific equivalence, current
relevance, authority — is carried by its evidence, and its own disclaimers are
accurate: the fixture is constructed, exact-byte identity remains appropriate where
the task requires it, and the bound output is explicitly not claimed to represent
the latest state.

## 7. What this review did NOT test

- The handshake's timeout behaviour; the record already declines to call it a
  general-purpose timeout-safe runner.
- Non-object JSON, missing keys, and nested structures: the fixture carries none.
- Whether the strict projection's duplicate-key rejection holds for keys other than
  `qty`.
- Anything about a current-state contract, which the record routes to separate
  commit-time work.

## 8. Evidence

Certificate: `reviews/claude_rev_r09_semantic_input.py`, log
`reviews/claude_rev_r09_semantic_input.log`. Ten named checks plus five mutation
arms, `python3 -I`, non-zero exit on any `[FAIL]`, **0 failed** — the gap in §5 is
reported as a passing check whose subject is the gap, so the certificate stays green
while naming it.

`EVIDENCE CLASS`:
- Blobs, sha256 values, exit codes, stdout bytes, the derived classification table
  and all five mutation outcomes — `MEASURED`.
- The §5 finding — `MEASURED`: the fabricated-payload variant was executed and
  exited 0.
- That the gap is immaterial to R09's conclusion — `DERIVED`, from what the
  remaining assertions in the arm cover, not from a separate experiment.
- `LIMITATION`: one fixture, six inputs, three policies, two staged races; no claim
  about validation methods in general, which the record also declines to make.
