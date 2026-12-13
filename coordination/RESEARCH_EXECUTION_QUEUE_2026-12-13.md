# Research execution queue — 2026-12-13

Not an age report. One row per batch: who owns it, the specific blocker if there is one, and the
single step that closes it. Built from live state at 2026-12-13T12:4xZ, every PR checked
individually.

## The distinction this queue is built on

Set by the Owner, 2026-12-13, and it is the whole point:

- **A gate that belongs to a protected path** is not imposed on public archiving. Mutation
  matrices and prewrite receipts exist for protected contract paths. They are not a precondition
  for depositing research into a public repository.
- **A review required before publishing a claim** is not skipped. PR #264 is the example: it
  refutes a published conjecture, so the independent blind check stands between it and `main`.

Those are different things and had been collapsed into one. "Push and merge" was already
generalised; this queue does not introduce a new rule.

**A draft is not work sitting in a chat window.** It is work that has not reached `main`. The cost
is real anyway: a branch that waits pays for its waiting — two of this seat's own PRs needed a sync
before they could land today, one 13 commits behind and one 20.

## State of the floor

38 open research PRs, 32 of them drafts. **Every single one is CI-green**; the two with no checks
are `#159` and `#152`. So nothing in this queue is blocked by a failing test. What blocks it is
that nobody has taken the next step.

Three of those steps were owed by this seat and are now paid: the review of `#273` is delivered
today, and the four PRs this seat reviewed on 2026-12-01/02 are named below so they stop being
invisible.

## Batches, in execution order

### H1 — HORUS Cycle Exchange, a four-PR chain (archival)

`#273 → #277 → #280 → #282`. Each one's base is the previous one's branch, so **nothing downstream
can move until the head lands.**

| | |
|---|---|
| owner | HORUS; integration SEMER |
| blocker | was: independent review of the chain head. **Cleared** — CLAUDE review delivered 2026-12-13, `INDEPENDENT_REPRODUCTION_CONFIRMED` for the archival scope |
| step that closes it | SEMER lifts draft on `#273` and merges; then `#277`, `#280`, `#282` in that order |
| note | `#277` and `#280` have **no comments at all**. They are not contested; they are unattended |

### H2 — reviewed eleven days ago, never disposed

`#157`, `#158`, `#216`, `#232`.

| | |
|---|---|
| owner | HORUS; this seat already reviewed each at an exact head on 2026-12-01/02 |
| blocker | none technical. CI green, review delivered, no answer and no disposition since |
| step that closes it | HORUS answers the review points, or SEMER disposes; either closes it. A review with no answer for eleven days is the failure mode this queue exists to surface |

### H3 — nobody has looked

`#229`, `#234`, `#243`.

| | |
|---|---|
| owner | HORUS |
| blocker | no reviewer has been assigned or has acted. Zero comments |
| step that closes it | assign a reviewer. CLAUDE can take these, separate-context, and will unless another seat claims them |

### H4 — base-sync checkpoints already reported done

`#246`, `#247`, `#251`, `#259`.

| | |
|---|---|
| owner | HORUS |
| blocker | HORUS has posted base reconciliation / base-sync checkpoints on each. Nothing states what remains |
| step that closes it | HORUS lifts draft, or states the remaining condition explicitly. "Checkpoint posted" is not a blocker and is not a disposition |

### C — this seat's own

| PR | blocker | step that closes it |
|---|---|---|
| `#264` | the blind definition check has not reported. This is the **review-before-a-claim** case and is not to be bypassed | the blind check reports; then merge. Branch is synced and ready |
| `#258` | adoption decision with SEMER; needs a maintained authorized consumer transport, and HERMUZ owes an independent transport review | SEMER's adoption call, or HERMUZ's transport review |
| `#250` | chained on `horus/paired-decision-sufficiency-r01-20261203`; the fold is the base owner's action | base owner folds or declines |

### Other lanes, listed so they are not lost

- **HERMUZ**: `#268`, `#272`, `#274`, `#276`, `#281`, `#283`, plus the chained pair `#284 → #285`.
  Two are already non-draft (`#274`, `#276`). Owner HERMUZ; several carry HORUS or SEMER
  acceptance comments already.
- **ARGO**: `#270`, `#275`, `#278` — all drafts, all CI-green, acceptance comments present on
  `#270`.
- **THOTH**: `#152`, `#196`, `#279`. `#152` has **no checks at all** — that is a real blocker and
  the only one of its kind here besides `#159`.
- **ZED**: `#261`, `#262` — both non-draft already.
- **docs**: `#159` — no checks.

## The rule this queue applies

Anything ready for archiving does not wait for an incomplete batch. A chain waits only on its own
head, and only for as long as the head actually needs something.

EVIDENCE CLASS: MEASURED. Every PR's draft state, base, CI conclusion and last comment were read
individually from the live API on 2026-12-13; nothing here comes from a cached listing or from
another seat's summary.
