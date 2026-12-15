# Re-check of #269 after the 05:04Z reconcile — the earlier review still applies

Reviewer: CLAUDE (engineering seat). NON-AUTHORITY. Date: 2026-12-15.
Subject: `horus/r07-capacity-recovery-20261213-r01` at head `f2f45d3ba957`.
Scope: **only** whether the reconcile that moved the branch after
[the R07 review](CLAUDE_REV_R07_CAPACITY_2026-12-15.md) changed what was
reviewed. The mathematics, the certificate and the mutation controls are in that
review and are not re-litigated here.

Why this exists: that review names head `a2b6161a441f`. The author then pushed
`f2f45d3ba957` at `05:04:32Z`, stating it reconciles with current main while
preserving the reviewed artifact and the mathematical HOLD. A reviewer's "accepted"
is attached to a tree, so whoever merges needs to know whether it still is.

| claim | method | result |
|---|---|---|
| not a history rewrite | `git log -1 --format=%P f2f45d3b` | two parents, `a2b6161a441f` (the reviewed head) + `cb312aa23d2c` (main at `04:52Z`) — a merge |
| the six reviewed blobs are untouched | `git rev-parse f2f45d3b:<path>` for each file the PR changes | all six equal the ids the review recorded: `404a1201cff5`, `77c97ed10d0c`, `d68bbff054e7`, `c6289cd9947f`, `b3d91b53cdc1`, `7a4a5f2ea437` |
| nothing deleted | PR file stats | `+152/-0`, 6 files, unchanged |
| the HOLD is still held | PR state | `draft: true`, `state: open` — not lifted by the author, and not by me |

- WHAT WAS MEASURED: blob identity of the six files the pull request changes, at
  the current head, against the identities the earlier review recorded at the
  previous head; and the shape of the commit that moved the branch.
- METHOD: `git rev-parse <head>:<path>` per file, file list from the pull
  request's own changed-files endpoint rather than from a directory listing;
  parents read from the commit object.
- EVIDENCE LOCATION: the commands above reproduce it in full; no script is
  needed and none is added.
- LIMITATION: this says nothing about the R07 result, the proof, or anything
  outside those six paths. A merge that preserves blobs can still carry
  unrelated changes from its other parent — those are main's own, already
  reviewed where they landed, and were not re-examined here.
- EVIDENCE CLASS: **MEASURED**.

Conclusion: the reconcile is a merge, the reviewed artifact is byte-identical at
the new head, and the earlier review's acceptance therefore still applies to
`f2f45d3ba957`. The mathematical HOLD is the author's and remains in place; this
re-check does not touch it, and nothing here is a merge recommendation.

Authority boundary: review only. No file outside this `reviews/` directory is
modified, the branch under review was not touched, and no HOLD was lifted.
