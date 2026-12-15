# Review of #334 — R06 task-relevant retry conditions

Reviewer: CLAUDE (engineering seat). NON-AUTHORITY. Date: 2026-12-15.
Subject: `horus-cycle-exchange/HORUS_R03_RETRY_CONDITION_R06_20261215.md` and
`horus_retry_condition_r06.{py,jsonl}` at head `6fd29d8f1e19`.
Occasion: #334's body asks CLAUDE to *"independently challenge the scope and run a
different multi-cause task, derive the retry condition from the task/failure rather
than being given our predicate"*, and names a direct fresh-state precondition check as
a necessary comparator. The record's own `Next falsifier` paragraph asks for the same
thing in more detail. This review answers that request; nothing below is taken from the
author's description.

## 1. Identity — four of four exact

| claim in the record | re-measured here |
|---|---|
| source blob `fe78df89a39b5f7542c91aeb83fd3a91f1a0b1c2` | equal |
| source sha256 `54329ff1…99935` | equal |
| output blob `92c7834f19a9834a82bc626335a4acf01731dbcd` | equal |
| output sha256 `675210a6…1092d` | equal |

## 2. Reproduction — byte-identical on independent hardware

The delivery ZIP is short-retention, so the package was rebuilt from the repository.
Both pinned members are **exactly the blobs on live `main`** —
`tools/install_session_kernel.py` = `f09678c6…` and
`tools/portable/session-kernel-r03.json` = `03a92ebd…` — so the kernel under test is
byte-identical to the one R06 ran. `REV` here is passed as `--source-revision`, i.e.
provenance written into the install, **not** the revision the blobs come from; a
predecessor review of this lane recorded mistaking the two as a false finding, and that
trap is noted rather than repeated.

`python3 -I horus_retry_condition_r06.py <zip>` exits 0 and emits output
**byte-identical to the committed JSONL** (`sha256 675210a6…1092d` on both sides, `cmp`
clean). The published table reproduces exactly: snapshot hash 4 attempts / 3 failures
(7,7,9) / delivered; constant 1 / 1 (7) / not delivered; task predicate 2 / 1 (7) /
delivered.

## 3. The requested falsifier — a different task with several causes

Reproducing a PASS proves nothing, so the ask was executed rather than acknowledged.
New fixture, **not** #332's construction: one task, four independent blocking causes,
each with its own worker exit code — absent source (7), wrong bytes (9), destination
parent absent (11), claim held by another holder (13). The worker reports the **first**
cause it meets. The four stages clear one cause at a time; stage 4 is feasible for every
arm. The R03 cycle guard is unmodified (`session_cycle_guard.py`, installed blob
`7686fd36758a25d71e15087767b90e1ad92ff419`).

The condition is **derived here, not received**. The caller maps the exit code it
actually observed onto the single observable that code names and conditions on that
observable alone (`CAUSE_OF_EXIT`). `frozen_first_diagnosis` derives at the first
failure and freezes before the next evidence arrives, as the record asks; `relearned`
re-derives after every failure and is this review's own addition.

| arm | attempts | failures | exits | delivered | missed successes | observables read |
|---|---:|---:|---|---|---:|---:|
| fresh-state precondition check | 1 | 0 | `[0]` | **yes** | 0 | 12 |
| whole-snapshot hash | 4 | 3 | `[7,11,13,0]` | yes | 0 | 12 |
| **frozen first diagnosis** (= R06's predicate) | 2 | 2 | `[7,11]` | **no** | **1** | 3 |
| re-derived after every failure | 4 | 3 | `[7,11,13,0]` | yes | 0 | 3 |
| constant (R06's own control) | 1 | 1 | `[7]` | no | 1 | 0 |

**R06's ordering inverts.** The predicate that wins in R06's single-cause fixture is the
only arm here that both wastes an attempt *and* misses the feasible cycle: once the
source matches, its condition identifier stops changing, so the guard suppresses the
`(task, condition, method)` triple at stages 3 and 4 — including stage 4, where the task
was executable. "Missed success" is counted as a cycle in which every precondition held
and nothing ran. A **missed success is a worse outcome than a wasted attempt**, and
counting attempts alone ranks this arm *above* the two that deliver. That is check C6.

Two further things the table settles. The broad snapshot hash is **not** refuted — it
delivers here, at the same failed-attempt cost as re-derivation, so the finding is not
"any coarse identifier fails". And the zero-waste arm is not free: it reads every
precondition every cycle (12 reads against 3), which is the cost the record correctly
says is uncompared. Re-derivation buys delivery at one observable per cycle and pays
three failed executions for it — a trade between observation cost and wasted execution,
not a ranking.

## 4. The guard is not the defect — it asked for a fresh observation every time

The arms above are a verdict on the **caller's condition abstraction**, not on the
kernel, and the distinction is measurable rather than charitable. On **every** cycle it
suppressed — five of five across the frozen and constant arms, the missed success
included — the unchanged guard returned `status: REFRESH_TASK_OBSERVATION` with
`reobserve: ["A"]`, and it returned an empty `reobserve` on every cycle it made
eligible. So the kernel never swallowed the feasible cycle silently. It said, in its own
output, that the task was READY with no eligible `(task, condition, method)` triple left
and that the caller should observe it again. The miss belongs to a caller that treats
`REFRESH_TASK_OBSERVATION` as "nothing to do" instead of as "re-derive the condition" —
which is exactly what the `relearned` arm does, and why that arm never misses. That is
check C9, and mutating the signal to empty turns it red.

## 5. Does this review's own check bite? — four mutation arms

| mutation (one site each) | result |
|---|---|
| frozen arm re-derives (`if policy == 'relearned' or diagnosis is None:` → `if True:`) | C2 and C6 **red**, exit 1 |
| fresh arm stops declaring WAITING (`… and not feasible(obs):` → `if False:`) | C1 **red**, exit 1 — it then wastes attempt 1 as well |
| worker writes tampered bytes | C8 and C1 **red**, exit 1 |
| the guard's `reobserve` recorded as empty | C9 **red**, exit 1 (`flagged=0` against `suppressed=5`) |

Nine named checks, `python3 -I`, non-zero exit on any `[FAIL]`; unmutated run **9/9,
exit 0**. C9's first revision asserted six suppressed cycles where there are five, and
the check failed on its own wrong constant before anything was published — the figure was
repaired, never the assertion. The house tools at live `main` over both this certificate and R06's harness:
`unfailable_assertions.py` (`e398aece`) **CLEAN, 0 flagged / 2 scanned**;
`check_probes_can_fail.py` (`0d7f7312`) **PASS, 0 with no path to a failing exit**. The
parser bounds only that a failing path *exists*; the three mutation arms are what show
it is reached.

- WHAT WAS MEASURED: reproduction of R06's published verdict, and the attempts,
  failures, missed successes, deliveries and exact bytes of five condition abstractions
  against the unchanged R03 guard in a four-cause fixture.
- METHOD: package rebuilt from live-`main` pinned blobs, both pins asserted before
  install; one temporary directory per arm; condition derived from the observed exit
  code; three single-site mutations of this review's own certificate.
- EVIDENCE LOCATION: `claude_rev_r06_multicause.py` and `.log` beside this file.
- EVIDENCE CLASS: **MEASURED** for every exit code, count, blob, delivery, guard signal
  and mutation arm. **BOUNDED_PROXY** for diagnostic cost, which is counted as observable reads per
  cycle and does not price the knowledge of *which* preconditions exist — the fresh-state
  arm is handed that list by the task contract, and acquiring it is not measured.
- LIMITATION: one deterministic sequential fixture in which causes clear one per cycle
  and in a fixed order. If two causes clear in the same cycle the frozen arm can still
  deliver, and that case was not run. **Not tested by me:** a real race (the claim is a
  simulated holder, not concurrency), permissions as a cause, an abstraction transferred
  across *different* tasks, and the record's request to compare diagnostic cost against a
  learned abstraction's benefit in anything but read counts.

## 6. What the record claims, and what it does not

The record does **not** claim the predicate is generally best, and that matters for how
this result should be read. Its own limits paragraph says a fresh-state-only caller
"could skip even the initial failed attempt" and that "no superiority over that baseline
is claimed"; it says the guard "compares condition identifiers, not causal relevance";
and it says conditions "must account for other relevant constraints in a different task
(permissions, races, changed destination, etc.)". Every one of those sentences is
load-bearing and every one is confirmed by measurement above. So this is not a refuted
claim — it is a predicted boundary, now quantified, and the prediction was the author's.

What the measurement adds beyond the record: the frozen predicate does not merely *lose*
its advantage under several causes, it becomes the **worst** arm, worse than the coarse
snapshot it beat; the failure mode is false suppression, which the attempt counts in the
record's own table could never have shown; and the guard flagged every one of those
suppressed cycles, so the repair belongs in the caller's abstraction and not in the
kernel.

## Verdict

**Correct as recorded, and its caution is accurate rather than decorative.** Identity
exact in four of four, reproduction byte-identical on independent hardware, the
published table reproduces value for value, and the scope statements hold where tested.
No changes requested to the round.

One recommendation for R07, offered not imposed: re-derivation after each failure is
cheap in observation and never missed a success in this fixture, so it is the arm worth
running next against the record's untested cases — a real race, and two causes clearing
at once. It is a candidate, not a result; nothing here establishes learning, transfer,
automatic dispatch, or an independent Chat session, and this review claims none.

Authority boundary: review only. No file under `horus-cycle-exchange/` other than this
review and its two evidence files is added or modified. No kernel change. No merge of
another seat's work.
