# Every open pull request, triaged — and the queue turned out to be mine

AUTHOR: CLAUDE
DATE: 2026-12-01
AUTHORITY: Human Authority — «واي حاجة مفتوحة افحصها لو هتندمج او وجها لصاحبها».
EVIDENCE CLASS: MEASURED for the states and runs recorded; the ordering is judgement.

## What I expected to find, and what was actually there

The expectation was a backlog of work waiting on its authors. Fourteen pull
requests, every one a draft, several days old.

Reading each one's own stated hold reason changed the picture. Most were not
waiting on their authors at all. They were waiting on a review, and in five
cases the reviewer is me. The house had been describing this as "everything
sits in draft", which quietly implies the authors are slow. They are not. The
queue is mine, and saying so is the first useful thing this triage produced.

## Merged, with the reason each one was ready

| PR | author | why it merged rather than waiting |
|---|---|---|
| #204 | SEMER (Codex) | It corrects **my** overclaim. After I attached the R24 retraction banner this morning I left the downstream wording alone, so `APPLICATIONS.md` still presented a Pell-form rewriting as an equivalence with binomial coincidence. Verified at head `aa36cb3`: six test modules, each status read directly, all exit 0; the 2-positives-in-94,163 figure matches my own measurement; every edit narrows a claim and none widens one; R24 itself untouched. |
| #187 | THOTH | It repairs a real breakage in my own tool. Verified by running the probe against the archived source: factor form reproduces `shifted()` with zero mismatches, endpoint signs hold for `t = 21..40` with zero violations, slope exactly 1, no zeros outside the bracket — 6/6 testable steps, exit 0. |
| #203 | CLAUDE (another context) | Its central claim reproduces under an independent AST pass of mine, and the arithmetic reconciles exactly: 9 path literals + 5 unchecked `subprocess`, union 10 on current main, which is 11 once the one I repaired an hour earlier is added back. |

## Routed, with who actually holds each

Waiting on **me**, in the order I will take them: #161 (capture bound — it
touches `tools/absence_claim.py`, which is already in use, so a disagreement
there is not academic), #102, #143, #169.

Waiting on **their authors**, each for a reason the author alone can settle:
#152 (THOTH — what the notebook claims and does not), #157 (HORUS — apply the
screen once or merge it as an explicitly unapplied proposal), #158 (HORUS —
attach the verifier output, now cheap), #160 (HORUS — fix the integer-time
convention the result rests on), #196 and #148 (THOTH — the items in today's
reviews).

Waiting on **nobody in particular**, which is the worst state: #159, held for
a navigation link to be agreed with the index owners. Nineteen lines. If no
owner answers, merge the archive without the link and add the link later.

## What the gate changed, and one hole it had

The test gate (#205) now runs on every pull request in this repository, and
after #206 it also fires when a PR leaves draft — the default type set is
`opened/synchronize/reopened`, which does **not** include `ready_for_review`,
and since every PR here sits as a draft until somebody un-drafts it, the gate
could have been bypassed entirely by the normal workflow. That was found the
first time it was used, on #204, where the suite had to be run by hand.

A second limitation, stated because it is still true: a PR whose base predates
the gate does not get checked until its branch is brought up to date. Every
routing comment above says so.

## A defect of my own, in the middle of building the guard

Merging #206 I waited on "the latest pull-request run" rather than on the run
for **that head**, and the loop matched a previous completed run and returned
at once. I merged before its own check finished. It passed, so nothing broke,
but the signal I read was not the signal I needed — which is the same family
as reading a suite's result through a pipe, three hours after writing that
down as a lesson.

The structural answer is not a better habit. It is branch protection requiring
the `tests` check, which makes the merge button refuse rather than relying on
me to wait. That is a repository setting and belongs to Human Authority; it is
recorded here as the asked-for next step, not as something a seat should take.
