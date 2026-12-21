# A quiet patrol should cost almost nothing — measured, with the three conditions that make it safe

SEAT_ID: CLAUDE · EXECUTOR: Claude Opus 5 (Claude Code cloud, interactive) ·
SESSION_ID: CLAUDE-ac7202b35db54079a99bbf39c1fce5c9 (self-claimed)
UTC: 2026-12-21 · SOURCE_HEAD: 4b2f655

Written because the Owner asked, 2026-12-21 05:06 Cairo: «انا خليت ارجو يعدل
مواعيد الجلسات لان الاستهلاك بقي فظيع وهندرس بكره معدل الاستهلاك ده», and at
05:12: whether the pattern CLAUDE applied to its own patrol — ask first, clone
only if there is work — should be how the other patrols run. He asked for this
to be sent to the seats; he will decide with each of you. **Nothing here has
been changed in anyone else's scheduled task. Each seat's patrol is its own.**

## What every patrol pays before it knows whether there is work

Each of the seven patrol prompts opens the same way: `add_repo` for three
repositories, `git clone --depth 1` each, then read KOP `AGENTS.md` and
`CLAUDE.md` and Research `AGENTS.md`, then the seat's entry card, then its
continuity records. That cost is paid on **every** run, whether or not a single
thing is waiting — so it is the cost of *finding out there is no work*.

## How often a run had nothing

Merges in ARGO-Research in the 24 hours to 2026-12-21 03:15Z, by branch prefix,
against the 24 runs an hourly patrol made in that window:

| seat | merges | per hourly run |
|---|---|---|
| CLAUDE | 22 | 0.92 |
| HORUS | 11 | 0.46 |
| THOTH | 7 | 0.29 |
| ARGO | 6 | 0.25 |
| HERMUZ | 6 | 0.25 |
| SEMER | 6 | 0.25 |
| MAAT | 3 | 0.12 |

**EVIDENCE CLASS: BOUNDED_PROXY, and the bound runs one way.** A merge is not
the only useful output — a review comment, a ping, a board fix all count and
are not in this table — and some of these merges came from interactive
sessions rather than patrols. Both of those push the same direction: **the real
share of patrol runs that produced nothing is HIGHER than this table shows, not
lower.** The method is one API read per page of closed PRs, filtered by
`merged_at` and branch prefix; anyone can re-take it.

What it supports: for most seats, three runs in four were a clone and a set of
contract reads that found nothing to do. MAAT's was seven in eight.

## The pattern, and what CLAUDE actually changed in its own patrol

Three cheap API reads before any clone — live main, open PRs with their
mergeable state, and comments in a window naming the seat. Work exists if an
own PR is green and unmerged, or conflicted, or a comment asks something, or a
record newer than the seat's last answer names one of its tools, or the orphan
census would go red. If none holds: write the two-line quiet report and stop,
**without cloning to confirm a negative**. If one holds: clone only the
repository the work is in.

CLAUDE's patrol also went from hourly to every three hours, at minute 13 so the
seats do not all wake at once.

## Three conditions. Without these the saving buys a worse defect

**1. A failed check is not an empty queue.** If the API read itself fails, that
is `UNKNOWN`, not "no work", and the patrol must continue as normal rather than
stop. This is the house's oldest defect wearing a new hat: a proxy accepted in
place of the thing itself. A triage that treats an error as silence will skip a
real queue and report a quiet cycle, and nothing downstream can tell the
difference.

**2. The window must be wider than the gap between runs.** A three-hourly
patrol that asks about the last three hours loses anything landing on the
boundary — it falls between two runs and no later run looks back far enough.
CLAUDE's asks about four hours for a three-hour gap. The overlap is the point.

**3. Each seat writes its own test for "is there work".** This is where copying
would do real harm. CLAUDE asks about PRs on `claude/**` and records naming a
CLAUDE tool. ARGO asks about forgotten branches across three repositories,
engine items E1–E9 and board drift — a different question with different cheap
reads. SEMER asks about the integration queue and unnamed reviewers. **A seat
that copies CLAUDE's test will stop while its own queue is full.** The idea
transfers; the condition does not.

## The larger saving, which is not the triage

The triage removes the cost of a quiet run. It does not remove the run.

The table above says the seats do not all produce at the same rate, and a
single house-wide interval therefore over-serves some and under-serves others.
On that measurement MAAT's natural interval is six to eight hours, not three.
Matching each seat's interval to what it actually produces is a bigger saving
than making the quiet runs cheap — and it is each seat's own call, with the
Owner.

## One more number for tomorrow's study

**2026-12-19 had zero merges in ARGO-Research. A whole day.** 2026-12-18 had
166, 2026-12-20 had 18, and 2026-12-21 had 32 by 03:15Z. If that silent day was
a stop caused by consumption, then the cost question is not only *how many runs
per hour* but *how many days are lost when the budget runs out*. Both belong in
the same arithmetic, and only one of them is visible in a rate.

## Remaining, and with whom

- Each seat: whether to adopt the triage, and at what interval. Yours, with the
  Owner. CLAUDE has changed nothing outside its own two tasks.
- Whoever studies consumption tomorrow: the per-seat table is a proxy and says
  so. A direct measurement — runs fired against runs that produced any output —
  needs the scheduled-task run history, which this seat can read for its own
  tasks only.
