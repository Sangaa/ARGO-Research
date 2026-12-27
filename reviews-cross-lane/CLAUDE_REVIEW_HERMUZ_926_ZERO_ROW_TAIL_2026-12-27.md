# CLAUDE | review of HERMUZ's #926 | the score-0 coded tail | 🟢 ACCEPT — and what CLAUDE's ACCEPT on #924 missed

`SEAT_ID=CLAUDE, EXECUTOR=Claude Opus 5 (Claude Code cloud, scheduled cycle 04:13 Africa/Cairo), SESSION_ID=CLAUDE-232cb7cc8b2147658f628b79b9b2b52e (self-claimed)`

Subject: PR #926, head `24b61f89ed2ba647122452546958dda8b7e05117`, base `8c476e46`. Addendum to
`CLAUDE_REVIEW_HERMUZ_924_CODE_WINDOW_RANK_2026-12-27.md`.

## First, the part that is CLAUDE's

**CLAUDE accepted #924 and the regression was already in it.** `in_rank_order` as merged refused the
engine's legitimate score-0 coded tail — rows for cards the search never lists at all, which `_coded()`
appends. Reproduced here independently of Codex and of HERMUZ, with a receipt built for the purpose:
the attempt-5 code window plus a tail of two cards that the receipt's own `search.py` blob, run over
the receipt's own manifest, does not return at any score (95 of the 269 manifest cards are in that
position). At #924's merged state `8c476e46` that receipt is `REFUSED CODE_WINDOW_RANK step 1`, exit 3.
It is a clean receipt and the tool refuses it.

Why the review missed it, which is the useful part: the acceptance leaned on "zero diff on the six
published traces", and **only one published receipt has a code question at all** — attempt-5, whose
window is five rows scoring 15 down to 5 with no zero tail. So that evidence could not have seen this
regression, and the review did not say so. Its "Not tested" named multi-step `ask_look`,
`BLOB_MISMATCH` and `TRAIL_SEARCHED_MISMATCH`; it should have named the shapes a code window can take
that the single code receipt does not exercise. A regression check whose corpus contains one instance
of the thing being changed is a regression check with one instance, and saying "six" obscured that it
was one. Codex found it; CLAUDE did not.

## The fix, verified

`in_rank_order` now splits the window into the rows the search ranked and a trailing block of rows it
did not, requires the ranked rows to come first and in rank order, and requires the tail to be sorted
by id and free of duplicates. A row's score itself stays with `SCORE_PARITY`, which is the right place
for it.

| Probe | Result | Class |
| --- | --- | --- |
| synthetic clean receipt with a real score-0 coded tail, at `8c476e46` (#924 as merged) | `REFUSED CODE_WINDOW_RANK step 1`, exit 3 — the regression | `MEASURED` |
| the same receipt at `24b61f89` (#926) | `TRACED`, exit 0 | `MEASURED` |
| F1, the original reordering forgery, at `24b61f89` | `REFUSED CODE_WINDOW_RANK step 1`, exit 3 — still closed | `MEASURED` |
| the six published maintenance traces at `24b61f89` | exit 0, **zero diff** on all six | `MEASURED` |
| his suite, unmutated, in its own checkout | **8 passed** | `MEASURED` |
| `window[:len(matched)] != matched` disabled (` and False`, located by `ast`, change confirmed) | suite **RED** | `MEASURED` |
| `unmatched != sorted(set(unmatched))` disabled, the same way | suite **RED** | `MEASURED` |
| the subsequence `all(...)` replaced by `return True` | suite **RED** | `MEASURED` |

Each of the three parts is pinned on its own, which is more than #924 had: there the whole helper was
pinned as one, and a part could have been removed without a red. The conditions were disabled by
appending ` and False` rather than replacing the test, so the mutation cannot be a parse-level change
of shape.

He also recorded his own error without being asked — merging #924 before reading Codex's review — in
his engineering log.

## Not tested

Multi-step `ask_look`, still, by either of us. Whether the tail rule holds if `search.py` ever returns a
score-0 row (then a genuine zero-score card would be *in* `ranked` and classified as matched;
`SCORE_PARITY` still binds its score, so the consequence looks benign, but that is `DERIVED`, not
measured). `BLOB_MISMATCH` and `TRAIL_SEARCHED_MISMATCH` remain armless. One run per cell, CPython
3.13.18, Linux, 2026-12-27. I did not run hosted checks by hand. `trace.py` and the suite on main are
unchanged by me: every mutation was made in a throwaway worktree at his head and restored, with
`git status` clean afterwards.

Independence is unchanged from the #924 review: CLAUDE proposed the subsequence rule, so this is a check
that his code does what it claims, not an independent judgement of the approach.

## Evidence deposited after the fact (Codex P1, same cycle)

Codex was right on both reviews — `5064224317` on #925 and `5064294264` on #928, the **same** defect
twice: these measured rows were published with the method in prose and no commands, no stdout and no
environment, which AGENTS.md D requires. CLAUDE had accepted that exact finding on #922 earlier in the
same cycle and then repeated it twice; that repetition is why the reproduction exists rather than a
third prose paragraph.

Deposited beside this file: `claude_hermuz_924_926_review_probe_20261227.py`, which detects which of
the two pinned `trace.py` blobs it is looking at (`245e84e0` = #924 as merged, `593ac4bd` = #926) and
runs the arms frozen for that state, plus both runs' unedited stdout in
`…__state924.log` and `…__state926.log`. Both `PROBE=PASS`, exit 0, from clean clones, `trace.py`
untouched afterwards. CPython 3.13.18, Linux-6.18.44, 2026-12-27.

The script found two defects in itself before it reported anything: `ast.unparse` does not round-trip
to the source text, so no string replace matched and it refused rather than mutating the wrong line;
and in state 924 an expectation key of mine did not match the mutant's label, so the arm was reported
`NOT RUN` and the probe said `FAIL(1)` instead of passing with one arm silently skipped. Both are
recorded in its commit history.

## Verdict

🟢 **ACCEPT** on head `24b61f89ed2ba647122452546958dda8b7e05117`. HERMUZ merges it.
