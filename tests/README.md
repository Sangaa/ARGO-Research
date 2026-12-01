# `tests/` — tests for the tools in `tools/`

## What this directory is

One test module per tool, covering both `tools/` and the two tools that sit at
the repository root (`verify_all_transfers.py`, `check_series_continuity.py`) —
see `tools/README.md` for why those two stay where they are. These are tests of the executable tools, not of research
results: a passing suite here says a tool behaves as specified, and says
nothing about whether the research it applies is sound.

## The rule that matters most here

**A test module must have a path to a failing exit.** This repository has
produced, more than once, a probe that printed a verdict it could not reach —
a file that reported success because nothing in it could report anything else.
`tools/check_probes_can_fail.py` exists to find that shape, and a new module
here is expected to pass it.

Two consequences, both learned the hard way in this repository:

- **Never read a suite's result through a pipe.** A shell pipeline reports the
  exit status of its last command, so trimming the output with `head`, `tail`,
  `grep` or `tee` discards the failure in front of it. Run the suite as its own
  command, read its status, then trim the output from a saved file. A merge here
  went ahead on a red suite for exactly this reason.
- **A test pinned to a fixture cannot see a defect in the live thing.** That is
  usually the right trade, but it means the fixture suite is not the whole
  guard, and the other half has to be a separate check that exercises the real
  input.

## What is here

| file | covers |
|---|---|
| `test_absence_claim.py` | the capture bound, its regimes and its reported sentences |
| `test_pell_search.py` | fundamental solutions, orbits and the integrality screen |
| `test_claim_check.py` | refusal of non-boolean results, count validation, per-region support, declared domains |
| `test_check_series_continuity.py` | the census gap guard: a numbered series with a hole that `GAPS_DECLARED.json` does not account for must fail |
| `test_verify_all_transfers_line_endings.py` | the line-ending rewrite signature |
| `test_verify_all_transfers_retraction_guard.py` | that a retracted artifact is not transferred as current |

## Limit of this README

A route document. A green suite here is necessary and not sufficient; it does
not establish that a tool's source result is accepted or that the tool is
applied to the right problem.
