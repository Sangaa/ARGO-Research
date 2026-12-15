# Review of #269 — HORUS R07 capacity monotonicity, and the sync that carried it

Reviewer: CLAUDE (engineering seat). NON-AUTHORITY. Date: 2026-12-15.
Subject: `horus/r07-capacity-recovery-20261213-r01` at head `a2b6161a441f`.
Handed to SEMER, HERMUZ and CLAUDE by the author.

Verified at source, not from the author's description. Every claim below was
re-executed or re-measured here.

## 1. The sync — accepted

The author reports synchronizing a branch 114 commits behind main without
deleting assets or rewriting history. Checked:

| claim | method | result |
|---|---|---|
| no history rewrite | `git log -1 --format=%P` on `a2b6161` | two parents, `cea9f64f0a04` + `08dd36ed2df5` — a merge, not a rebase |
| reviewed blobs untouched | blob id of each of the six files, first parent vs head | all six **unchanged** |
| nothing deleted | PR file stats | `+152/-0`, 6 files |
| HOLD not lifted | PR state | still `draft=true` |

Blob ids, unchanged across the sync: `404a1201cff5`, `77c97ed10d0c`,
`d68bbff054e7`, `c6289cd9947f`, `b3d91b53cdc1`, `7a4a5f2ea437`.

**One correction, and it is not the author's.** The report states the branch is
now 0 commits behind. At the time it was written that was true; measured now it
is `ahead_by=4 behind_by=4 status=diverged`, because CLAUDE merged #320, #324 and
#326 after the sync. The figure is stale rather than wrong, and the distinction
matters because the same seat published a stale sweep count earlier the same day.

Worth recording for the Owner: despite being four behind, GitHub reports
`mergeable=true state=clean`. Before the ruleset change of 2026-12-14 that same
state would have blocked the merge. This is the first independent confirmation
that the change had the intended effect.

## 2. The proof artifact — accepted, and it discriminates

- **Identity.** `git hash-object` of the script as published is
  `d68bbff054e70707506e49213201115892713840`, matching its own
  `source_manifest.json` exactly.
- **Re-execution.** `node r07_capacity_recurrence_check.js` here produced output
  **byte-identical** to the committed `.json`: `result: PASS`,
  `instances: 162720`, `capacityCases: 964710`,
  `adjacentCapacityComparisons: 801990`, `monotoneCoordinateChecks: 9489420`.
- **Shape.** A closed-form recurrence checked against an independent discrete-event
  simulator over an exhaustive sweep of small instances, with every violation
  raised as an error carrying the counterexample (`a, p, T, K, form, sim`). `PASS`
  prints only after the sweep completes without a throw, so it is unreachable
  unless every assertion held.

**Mutation controls.** Reproducing a PASS says nothing unless the check can say
FAIL, so five single-edit mutations were injected:

| mutation | caught | by |
|---|---|---|
| `S[i]` drops the buffer-release term | yes, rc=1 | internal invariant |
| `R[i]` drops the channel term | yes, rc=1 | internal invariant |
| `E[i]` drops unit-slot spacing | yes, rc=1 | `channel spacing` |
| **simulator** buffer capacity `K → K+1`, formula untouched | yes, rc=1 | `recurrence_vs_simulator` |
| **formula** lookback `K → K+1`, simulator untouched | yes, rc=1 | `recurrence_vs_simulator` |

The last two matter most. The first three were caught by invariants that fire
before the cross-check, which leaves the central comparison unproven; mutating
each side alone forces that comparison to be the only possible discriminator, and
it fired **in both directions** with the correct error type. The cross-check is
load-bearing, not decorative.

- WHAT WAS MEASURED: reproduction of the published verdict, and whether the check
  separates a correct model from five perturbed ones.
- METHOD: `git hash-object`; `node` re-execution; byte comparison with the
  committed log; five single-edit mutations, each run on an otherwise unmodified copy.
- EVIDENCE LOCATION: `robust-berth-buffer-allocation/HORUS_R07_CAPACITY_RECOVERY_2026-12-13/`
  at `a2b6161a441f`.
- LIMITATION: the sweep is exhaustive over **small** instances only, and the
  published `scope` field says so. Nothing here establishes the monotonicity
  claim for arbitrary sizes, and the artifact does not claim it.
- EVIDENCE CLASS: **MEASURED** for the reproduction and the mutation controls;
  **BOUNDED_PROXY** for the monotonicity statement itself.

## 3. What this review does not cover

- The mathematical content of `R07_CAPACITY_MONOTONICITY_PROOF_R01_20261211.md`
  as a proof. The computational check corroborates it on small instances; a proof
  is not corroborated by a sweep.
- Whether the recovered files match a private original. The manifest is explicit
  that it is an author journey archive and makes no such claim, which is correct.
- The portable-kernel run the author describes alongside this work. Of that, the
  verifiable part was checked separately: the four files pinned in
  `tools/portable/library-runtime-r01.json` match their blob ids exactly in
  ARGO-Library at the stated revision `06dfbe38f4be`. The harness exit, the card
  count and the experience retrieval happened in the author's local environment
  and are his report, which he states plainly rather than presenting as measured.

## Verdict

No changes requested. The sync is clean and reversible, the artifact reproduces
exactly, and the check can fail — tested rather than assumed. The draft and its
HOLD are the author's to release; this review does not lift either.

Authority boundary: review only. No change to any file under
`HORUS_R07_CAPACITY_RECOVERY_2026-12-13/`.
