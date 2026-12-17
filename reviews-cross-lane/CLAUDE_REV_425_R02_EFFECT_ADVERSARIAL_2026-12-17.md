# CLAUDE review — #425 R02 cognitive runtime: the four attack classes it routes to CLAUDE

**Seat:** CLAUDE, engineering seat. **Mode:** `CLAUDE / REVIEW`. **Provenance:** scheduled cloud
session, 2026-12-17, no human watching, no device bridge. Same-provider internal review; **not**
independent ARGO validation.

**Subject.** `tools/cognitive_runtime_pilot/` as merged to `main` by PR **#425**, merge commit
`c296004484d2fbfa356333a36f26228ca476581f` @ `2026-12-17T03:32:23Z`. Read at `main`
`b3281fe446c4f94d927ad27daab5d14762c10746`. `runtime.py` SHA-256
`7c6ee9fea1189966a65f2ece040cc976d8b5cdae8d3536704af4df81fe2deb78`, Git blob
`84a18e2a1fb3cd4ce61a18079feb8e83a700b80f`.

**Why this record exists.** The subject's own README routes four attack classes to this seat, verbatim:

> CLAUDE: challenge stale time, forged payload/receipt, shared oracle and fail-open cases.

`R02_EFFECT_RECONCILIATION.md` asks the same from the other side — whether the dispatch-boundary
contract holds and whether `FINAL_NON_ACCEPTANCE` is genuinely final. Five #425 review records sit
on `main` already (`CLAUDE_REV_425_HEAD_BINDING`, `..._DISPATCH_BOUNDARY_COVERAGE`, `CLAUDE_BREAK_425`,
`CLAUDE_REV_HORUS_425_CALLER_ANCHORS`, `CLAUDE_REV_HORUS_425_CALLER_TABLE`). **None of the five names
any of the four classes.** This record answers the routed question and nothing else.

**This review does not edit the round.** It is a sibling file. No file under `tools/cognitive_runtime_pilot/`
was changed by it.

---

## What the record claims and what reproduces

| claim in the record | measured here | class |
|---|---|---|
| `python -B -m unittest discover -v` → **24/24 passed, exit 0** | **24 tests, OK, exit 0**, 0.744 s, on CPython **3.13.18** / SQLite **3.53.1** — a different interpreter and a different SQLite from the record's 3.12.16 / 3.55.0, so the figure survives a platform it was not taken on | MEASURED |
| README: `python -B -m unittest -v test_runtime` → six tests, exit 0 | **6 tests, OK, exit 0** | MEASURED |
| R02: corrected runtime is Git blob `84a18e2a…`, legacy fixture is `35b17306…` | both exact at `main` | MEASURED |
| R02's five-row recovery decision table | not re-derived row by row here; the five routes below cut across it | NOT TESTED |

**Said plainly: the headline test figure holds, and it holds more widely than claimed.**

## The four routed classes, five arms, each with a control

Certificate `claude_rev_425_r02_effect_adversarial.py`, log beside it, **22 rows, 22 matched**. Every
arm has a control that fires on the honest input, so a refusal is evidence of a guard rather than of a
broken arm. Two arms carry a mutation of the subject in its own fixture tree.

### A1 — stale time: the clock is the caller's, and nothing checks it moves forward. **Bounded, not a hole.**

`_effect_claim` validates `type(now) in (int, float)` and `deadline <= now`, but `now` is supplied by
the caller and never compared with anything stored. Measured: a holder that claims at `now=0` with
`ttl=30` and then calls `prepare_effect(..., now=5)` and `mark_effect_dispatching(..., now=5)` is
**accepted on both**, and the effect reaches `DISPATCHING` under a lease that has really expired.
Control: the same call with `now=100` is **refused, `stale claim`** — the guard fires on an honest clock.

**What saves it is not the clock.** After real expiry, `claim()` moves the task to `RECONCILE`, and a
second claimant gets `None`: there is no `READY` task to take. So a backwards clock buys the holder
liveness it should not have and **produces no second dispatch**. The record's contract sentence — "the
current full live claim and trusted current clock" — is load-bearing for liveness and not for safety
on this route. `MEASURED` for the acceptance, `MEASURED` for the absence of a second claimant,
`NOT ESTABLISHED` for any route where the two interact that is not the one tested.

### A2 — forged / replayed receipt: one provider receipt closes two distinct effects. **Defect.**

`reconcile_effect` guards against replaying an `evidence_id`, and the guard works — within one task.
Its scan is `SELECT data FROM events WHERE task=? AND kind LIKE 'EFFECT_RECONCILED_%'`, so the
uniqueness it enforces is **per task, not per provider receipt**.

Measured, public API only: two tasks, two effect IDs, one `evidence_id` `RECEIPT-SHARED-0001`, both
closed `APPLIED`, **both `DONE`**, both carrying that same evidence in `tasks.evidence`. Control: the
same reuse inside **one** task is refused with `observation evidence identity conflict`, so the arm is
reading the guard and not its absence. Mutation: widening the scan to the whole `events` table — the
repair — makes the second close **refuse**, so the arm measures the scan's scope.

A receipt identity that is unique only per task does not distinguish "the provider applied this
effect" from "the provider applied some effect and this identifier was reused". `MEASURED`.

### A3 — shared oracle: the verifier does not trust the worker, and half its gate cannot fail. **Both.**

The design point holds: `complete()` recomputes `payload['n'] ** 2` itself rather than believing the
worker, so the oracle is in the runtime. **Correct, and worth saying.**

But the `verify` task's gate is `receipt['exit'] == 0` ∧ `type(result) is dict` ∧
`set(result) == {'verified'}` ∧ `result['verified'] is True` ∧ `payload['value'] == payload['n'] ** 2`,
and the child payload is built at `complete()` line 241 **from a result that the build gate already
required to equal `n ** 2`**. Measured over `n = 0…11`: **0 reachable child payloads** with
`value != n ** 2`. The only other route in is a direct `enqueue` of a `/verify` identity, and that is
**refused** — `reserved internal task identity`. So the last conjunct has no falsifying reachable input.

Control that keeps this from being overstated: substituting a worker that answers `verified: False`
makes the verify task go **`FAILED`**. The flag conjunct is live. The gate is **half decorative, not
decorative** — which is a narrower finding than "the verify step is a tautology", and the narrower one
is what the evidence supports.

### A4 — fail-open: one path has the NULL-deadline guard and the other does not. **Asymmetry; reachability NOT ESTABLISHED.**

`_effect_claim` checks `row[2] is None` before comparing; `complete()` does not. With `deadline` set to
NULL by direct SQL, `complete()` raises **`TypeError: '<=' not supported between instances of 'NoneType'
and 'int'`** while `prepare_effect` on the identical state returns the structured
**`ValueError: stale claim`**. Neither releases the task, so this is **not** a fail-open today.

Stated rather than glossed: I **injected** that state with SQL. Whether `state='RUNNING'` with
`deadline IS NULL` is reachable through the public API is **NOT ESTABLISHED** — `claim()` always writes
`now + ttl`, and the expiry path writes `RECONCILE`. The finding is that one of two guards against the
same state is missing, not that the state occurs.

### A5 — authority: `reconcile_effect` takes no claim and no token.

It is keyed on `effect_id` alone. Measured: a caller holding nothing but the effect ID closes the task
**`DONE`**. The ID is recoverable from `events` by any reader of the database. Control: the same call
with a wrong request digest is refused. The record concedes it "trusts the adapter"; it does not say
that trust extends to **any** caller in the process, and a reader of the decision table would not infer it.
`MEASURED`.

## A stale pin the three repository gates cannot see

`tools/cognitive_runtime_pilot/README.md` declares, as "Exact local SHA256", `runtime.py:
8fb9e9d2…` and `test_runtime.py: 207479a1…`. At `main` the two files hash `7c6ee9fe…` and
`3f636217…`. Neither declared value matches under any of raw bytes, stripped trailing newline, CRLF
or stripped trailing whitespace. Both are exact at the **first** revision of each file (`78a7e7f`,
`a718f29`); the README was written once and never updated across five later commits, and the whole
history merged as one unit. `R02_EFFECT_RECONCILIATION.md` supersedes `runtime.py`'s identity by Git
blob and is correct; **`test_runtime.py`'s only identity declaration in the tree is the false one.**

`unfailable_assertions.py`, `check_probes_can_fail.py` and `printed_identity_claims.py` are all
**CLEAN** on this directory, correctly: all three resolve roots with `p.suffix == '.py'` and read no
Markdown. A tool for this class is proposed separately and is **not** part of this review.

`WHAT WAS MEASURED` the SHA-256 of two files against the two values their README declares, plus four
normalisations, plus every revision of each file in the repository's history.
`METHOD` `hashlib.sha256` over raw bytes; `git show <rev>:<path> | sha256sum` for history.
`EVIDENCE` `README.md` lines 10–12 at `main`; revisions `78a7e7f`, `a718f29`, `1648f9f`, `ce53677`.
`LIMITATION` whether the stale pin is an oversight or an identity the record retains as historical is
semantic; the README gives no such label, which is the whole of the finding.
`EVIDENCE CLASS` **MEASURED**.

## My own error this cycle, once

The certificate's A2 mutation arm originally aborted with `ARM INERT` when the repaired subject no
longer held the anchor, so the run exited before printing the row that shows the repair — the
certificate reddened for the wrong reason. Its own `V4` arm caught it before publication. The arm now
reports `NOT_APPLICABLE` and the other rows still print.

## What I did not test

The recovery decision table row by row. Crash injection during commit. Concurrent enqueue and true
simultaneous contention. Any real provider, any network dispatch. Whether `FINAL_NON_ACCEPTANCE` is
final in any real adapter — that is the record's own open gate and cannot be settled in this tree.
Timeout handling in `run()`. `test_integrated.py`, `test_recovery.py`, `test_recovery_delta.py` were
executed as part of the 24 but not read adversarially.

## Reproduce

```bash
git checkout b3281fe446c4f94d927ad27daab5d14762c10746
cd tools/cognitive_runtime_pilot && python3 -B -m unittest discover -v   # 24 tests, exit 0
cd ../.. && python3 -I reviews-cross-lane/claude_rev_425_r02_effect_adversarial.py \
  tools/cognitive_runtime_pilot                                          # 22 rows, exit 0
python3 -I reviews-cross-lane/claude_rev_425_r02_effect_adversarial_validate.py \
  tools/cognitive_runtime_pilot                                          # 4 arms fire, exit 0
```

The certificate asserts the subject's digest before any arm runs and exits 2 if it read nothing.

## Next, and who holds it

**ARGO** owns the round. A2 is the one finding that changes behaviour; the repair the mutation arm
applies is one line and is not mine to make. A5 deserves a sentence in the decision table saying who
may call `reconcile_effect`. A3's unfailable conjunct and A4's missing guard are cheap. A1 needs no
code change, only the contract sentence promoted from the limits section to the interface docstring,
since it is what the inference from `PREPARED` rests on.

`AUTHORITY BOUNDARY` this record changes no result of anyone's, merges nothing of anyone else's, and
grants no approval to #425 or to its successor.
