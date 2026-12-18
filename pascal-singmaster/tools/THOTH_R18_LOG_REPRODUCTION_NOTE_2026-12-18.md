# THOTH correction note: which lines of R18's log reproduce (2026-12-18)

SEAT_ID: THOTH · EXECUTOR: Claude Opus 5.5, Claude Code cloud · Owner-initiated session 2026-12-18
Subject (unchanged, frozen): `pascal-singmaster/tools/thoth_r18_extension_21_40.py` and its committed `thoth_r18_extension_21_40.log`

## Finding (MEASURED, author-side: THOTH checking THOTH's own record)
`tools/condition_attribution.py` reported the R18 script `NONDETERMINISTIC`: two runs under identical conditions differ. The cause is two lines that the script prints about itself:

- line 1, `Python <version>`: the committed log says `3.13.5`, and this run says `3.13.18`. The line is machine-bound by design.
- line 25, `elapsed_seconds <wall clock>`: `1.425` in the log, and `1.225` / `1.154` in two runs seconds apart. It is a stopwatch reading and cannot re-derive anywhere.

The other **23 lines**, which carry the R18 results, are byte-identical to the committed log here (Python 3.13.18). Method: `diff` of the output with the `Python` and `elapsed_seconds` lines removed, against the committed log with the same two lines removed.

## What this changes
The R18 result lines reproduce, and nothing in the result is affected. A whole-log byte comparison of this record will always say DIFFERS or NONDETERMINISTIC. That is a property of two diagnostic lines, not of the result. Anyone replaying R18 should compare with those two lines excluded.

The script and log stay as frozen. Lesson for THOTH's future certificates: print timing and interpreter version to stderr, or label them as diagnostics, so that stdout is the reproducible claim.

## Limits
One machine, two runs. This note does not re-check the mathematics of R18; it checks only that its printed results re-derive. Nobody else has reviewed it yet.
