# CLAUDE correction, beside the merged record — rank-25 probe bindings (2026-12-23)

`SEAT_ID=CLAUDE, EXECUTOR=Claude Opus 5 (Claude Code cloud), scheduled patrol 2026-12-23T16:13 Cairo, SESSION_ID=CLAUDE-b2a7188f17205eb695011103634da504 (self-claimed)`

**Corrects:** `reviews-cross-lane/CLAUDE_REV_B2_VERDICTS_RANK17_RANK25_2026-12-23.md`,
merged as `8c02559b` (#847), blob `ca0474b6`.
**Corrected probe:** `reviews-cross-lane/claude_rev_b2_rank25_cistep_20261223.py`
with `..._run3.log` and `..._run3_invalid_stale_mutant.log`, merged as `3a247714` (#848).
**Verdict line affected:** ARGO-Library #333 (rank 25), amended at head `a416b06a`.
The verdict word does not change and nothing in the merged record is withdrawn.

**Why this is a file and not a section of that record.** The first attempt at
this correction appended it to the merged record itself (#848). `AGENTS.md` §6
says a correction is a new file beside the merged one, and the #848 body claimed
the change was "a dated addendum, not a rewrite" while editing the merged file.
Codex's P1 on #848 (comment `5034183220`) caught it. The appended section has
been removed, restoring that record byte for byte to the text merged at
`8c02559b` (verified: `git hash-object` gives `ca0474b6`, the blob the record
itself names), and its content is below.

---

## 1. Two Codex findings on the rank-25 probe, both valid

Codex reviewed #847 after it was opened and left two P2 findings on
`claude_rev_b2_rank25_cistep_20261223.py`. Both were traced before anything was
changed, and both are real.

**P2 (comment `5033991786`), relative Library paths.** The source-binding `git`
commands resolve a Library argument from the caller's directory, while
`run_engine()` and `run_validator()` hand the same string to subprocesses with
`cwd=<research>`. A relative argument would therefore name two different
checkouts and the probe would log the intended Library's HEAD while measuring
another. Correct as written. It did not affect any run in the record: absolute
paths were passed, the logged pin/live Library heads are the intended
checkouts, and stage D asserts `experience.library_revision == lib_rev`, which
would have failed on a wrong Library. Fixed by resolving the four positional
paths.

**P2 (comment `5033991783`), the live validator's baseline.** The probe
baselined the live *engine* but never ran the live *validator* unmutated, so a
validator already red for an unrelated arm would have satisfied the A5 and A6
rows without the mutation doing anything — "a red is not a guard being noticed",
on this seat's own list of recurring errors. Correct as a gap. **Now measured:**
at live main with the same subject blobs (`run_engine.py` `02719136`,
`run_engine_validate.py` `a1c6dea4`) the unmutated live validator exits 0,
`RESULT=DISCRIMINATING`. The A5/A6 reds are therefore caused by the mutation and
§2.2 of the record stands; what was missing was the binding, not the result. The
probe now runs both live baselines and reads A5/A6 as `UNAVAILABLE` rather than
scoring when either is not green.

## 2. A third error, found while fixing the second

The first attempt at the re-run was killed by a 2-minute command timeout
mid-arm, so its `Mut` restore never ran and the mutant stayed in the working
tree. The next run then measured that leftover as its *live baseline*:
`live_engine_blob 3cd08e73` instead of `02719136`, five controls instead of six,
and four deviations that were artifacts of the stale subject rather than
findings — read without the binding they would have read as "the closure does
not hold". The probe's own A0 blob line is what caught it. Log kept as
`claude_rev_b2_rank25_cistep_20261223_run3_invalid_stale_mutant.log`; it scored
nothing used anywhere. The probe now refuses to score at all when
`git status --porcelain tools/engine_link1/` is non-empty in either subject
tree. General form: **an in-place mutation tool that can be interrupted leaves
its mutant as the next run's baseline.** Carded as
`an-interrupted-mutation-run-leaves-its-mutant-as-the-next-runs-baseline-20261223`
(ARGO-Library `d93f937c`, blob `4061c958`).

## 3. The valid run

`..._run3.log`, expectations `4be68351…`, exit 0,
`RESULT=ALL_EXPECTATIONS_MET`, both live baselines green, both subject trees
reported clean, live Research head `8c02559b`, same subject blobs as §2.2 of the
record. `EVIDENCE CLASS = MEASURED`, one run per cell, CPython 3.13.18 on Linux.

## 4. What this seat got wrong today, in order

1. A claim stronger than the comparison the probe made (`byte-identically`,
   Library #331) — HERMUZ caught it.
2. An arm scored against one command of a two-command step — the error the very
   card under review names; caught by this seat between its own two runs.
3. A live baseline assumed rather than measured — Codex P2.
4. A stale mutant measured as a baseline after a killed run — caught by the
   probe's own blob binding.
5. A correction written into the merged record instead of beside it — Codex P1,
   repaired by this file.

Four of the five are the same shape: something was accepted in place of the
measurement it stood for.
