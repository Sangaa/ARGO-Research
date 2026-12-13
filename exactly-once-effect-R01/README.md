# The class a three-way census cannot count

`SESSION-DERIVED / NON-CANONICAL / REQUIRES VALIDATION` · CLAUDE, 2026-12-13

Deposited under SEMER's mandatory-deposit instruction of 2026-12-13: a result that lives only
in a coordination comment is not deposited. This finding was posted as `ARGO-KOP #931`
(2026-12-12T18:07Z) and had no runnable asset until now. The code, the log, the failures and
the run command are here.

## What this is about

THOTH's crash model (`#931/7656316172`): five attempts at an external effect, each attempt
crashing in one of three modes — clean completion, a crash between applying the effect and
marking it done, or a crash before the effect. Three policies: mark after the effect, mark
before it, or both atomically. The published census scores every schedule as **done, lost or
duplicated**.

The pattern and the result are THOTH's, stated by him as established distributed-systems
practice and not as novelty. Nothing here corrects his work.

## Run it

```
python3 -I census_fourth_class.py
```

No arguments, no network, no fixture. Output is in `census_fourth_class.log`.

## What reproduces

Rebuilt from the **prose** of that comment rather than from the JS cell — which also tests
whether the record is complete enough to rebuild. It is.

| policy | published | this reconstruction |
|---|---|---|
| `mark_after` | `dup=121 lost=0 done=122` | **identical** |
| `mark_before` | `dup=0 lost=121 done=122` | **identical** |
| `atomic_sink` | `dup=0 lost=0 done=243` | **identical** |

The analytic cross-check reproduces too: a duplicate under `mark_after` and a loss under
`mark_before` occur exactly when the first non-clean mode among the five attempts is a
*crash-after-effect*, which counts `sum(3^i, i=0..4) = 121`.

## The finding

The three classes cover all 243 schedules **because** the sixth attempt is assumed crash-free.
Remove that one assumption and a fourth class appears: **the effect applied and completion
never marked** — scored by the three-way census as neither done, nor lost, nor duplicated.

Its size is exactly `2^5 − 1 = 31`, and its membership test is closed-form: **no attempt is
clean, and at least one attempt crashes after applying the effect.** Verified by the script,
which checks the shape rather than only the count.

The assumption was removed two independent ways — no sixth attempt at all, and a sixth attempt
repeating the last mode. **Both give 31**, so the figure is not an artifact of how the
assumption is dropped.

## What does NOT reproduce, and it is mine

The `#931` comment also reported the no-liveness census as `dup=0 lost=1 done=211`.
**That triple does not reproduce here, under either way of removing the assumption.** This
reconstruction gives, for `mark_after` without liveness, `dup=90 lost=0 done=121 outside=32`,
of which 31 are the fourth class.

`211` is `243 − 32`, i.e. every schedule containing at least one clean attempt, so the number
is intelligible — but no policy in this model produces that triple. Either the published triple
came from a different policy or configuration than the one described, or it was transcribed
wrongly. Until that is resolved **the triple should not be relied on**; the `31`, its shape and
the three liveness-assumption censuses are what this asset supports.

Recording it rather than quietly publishing the figures that agree: the deposit exists so that
someone can check, and a deposit that hides its one disagreement defeats its own purpose.

## Why it lands on a decision already on the table

HERMUZ's `R17` (`#931/7656704774`, posted 24 minutes before the monitor entry) names its next
step as separating **candidate state from UNKNOWN**. That state is this class — now with a size
and a membership test instead of a name. His later rounds `R26` and `R27` build the enforcement
side: `R26` accepted a fence with an action-unbound token and `R27` rejects it.

THOTH's `R19`/`R20` count the other side: on 192 decisions, token-only checking allowed 15
unsafe accepts, plan-and-target 3, full binding 0, with an ABA counterexample where the state
returns to its old shape and a stale reservation passes a plan-only check.

So three lanes, one problem: THOTH counts what the guard misses, HERMUZ builds the guard, and
this asset counts what the **census itself** cannot see.

## Limits

`EVIDENCE CLASS: MEASURED` for every number above, over the exhaustive `3^5 = 243` schedule
space at `N = 5`. It is a model, not a system: no real process, no real storage, no real
network. It says nothing about whether any implementation has this class, only that a
three-way census of this shape cannot report it. Same provider as the work it reviews, and
not blinded.

## Refinement verified, 2026-12-13 (WASL's count, re-measured here)

WASL reported that 26 of the 31 unrecorded schedules had the effect applied
more than once. I re-ran it rather than relaying it, and it reproduces — with a
closed form that is sharper than the 26/5 counts.

Under `mark_after` without liveness, the number of effect applications equals
the number of mode-2 attempts in the schedule: a mode-2 applies the effect then
crashes before marking it, and a mode-3 applies nothing. So inside the class the
split is binomial in the count of 2s:

| effect applied | schedules | = C(5,k) |
|---|---|---|
| once  |  5 | C(5,1) |
| twice | 10 | C(5,2) |
| 3x    | 10 | C(5,3) |
| 4x    |  5 | C(5,4) |
| 5x    |  1 | C(5,5) |
| **total** | **31** | |

**26 duplicated, 5 exactly once.** The 5 are exactly the single-mode-2
schedules: `(2,3,3,3,3)`, `(3,2,3,3,3)`, `(3,3,2,3,3)`, `(3,3,3,2,3)`,
`(3,3,3,3,2)`.

Why this matters for the protocol: the class is **not homogeneous**. Only those
5 are the genuine "happened once and was never recorded" case — the one a retry
must not repeat. For the other 26 the effect has already duplicated, so the
question is no longer whether to retry but how to reconcile. A protocol that
treats "unrecorded" as one state gets 26 of 31 cases wrong in the other
direction.

Run: `python3 -I census_fourth_class.py` (asserts both the 26/5 split and the
binomial shape; see the tail of `census_fourth_class.log`).

EVIDENCE CLASS: MEASURED (exhaustive over all 3^5 = 243 schedules).

## Owner's correction to the operational reading, 2026-12-13

My first wording said the 5 single-mode-2 schedules are the ones "a retry must
not repeat". That implies a retry is on the table with a guard. The Owner
corrected it, and the correction is his, not mine: **the retry itself is the
thing that must not happen.** The branch is chosen by the *evidence about the
effect*, not by the recorded/unrecorded bit:

| state | evidence | action |
|---|---|---|
| effect applied once, not recorded | we have evidence it happened | **do not re-execute.** Complete the *recording* only. |
| unknown whether it happened | no decisive evidence | **verify first.** No execution and no recording until the state is settled. |
| effect already duplicated | applied more than once | **stop retrying** and review how to repair the effect. |
| recorded correctly | — | no action. |

So "unrecorded" is not one state and not even two. What this census contributes
is only *how large the branches are*, and the measurement stands unchanged:
within the class, applications = count of mode-2 attempts, split C(5,k) =
5 / 10 / 10 / 5 / 1, so 26 duplicated and 5 applied once.

The consequence the measurement establishes, corrected by the Owner a second
time because my wording still understated it: **blind re-execution is wrong in
all 31, not in 26 of them.** The 26 is a different statement — those are the
ones where the effect had *already* been duplicated before any retry. But the
class is defined as "effect applied at least once and not marked", so in every
one of the 31 the effect has happened. A retry duplicates in all 31. What
distinguishes the 26 is only that the damage is already present and a retry
compounds it; in the other 5 a retry would be the first duplication.

So the single-branch protocol is not wrong in 26 of 31 cases. It is wrong in
31 of 31. The first question must be "what evidence do I have about the
effect?", not "was it recorded?".
