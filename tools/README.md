# `tools/` — executable tools derived from research results

## What this directory is

Research in this repository produces results. Some of those results are
decision rules that the house itself needs when it makes a claim. This
directory holds the ones that have been turned into something runnable, under
the route recorded in `APPLICATIONS.md`.

**It is not the only place tools live.** Two predate this directory and sit at
the repository root, where the records they guard expect to find them:
`verify_all_transfers.py` (transfer verification against published blobs) and
`check_series_continuity.py` (numbered-series holes against
`GAPS_DECLARED.json`). Their tests are in `tests/` with the rest. Anything new
belongs here; those two are not moved, because paths recorded in merged
evidence would stop resolving.

Every file here is a tool, not a study. The study it came from is cited in the
file's own header, and `APPLICATIONS.md` carries the route and the honest limit
of each application. A tool here does not inherit its source study's status: a
result can be sound and its application still be narrower than the result.

## What is here

| file | what it decides | source |
|---|---|---|
| `absence_claim.py` | the upper confidence limit on a count when observation is incomplete, including the regime where no finite limit exists at any observed count | `failure-request-observation` R03 |
| `pell_search.py` | integer solutions of a Pell equation over an orbit, with an integrality screen | Singmaster lane; see the scope correction in `APPLICATIONS.md` |
| `claim_check.py` | whether a verdict is supported by the measurements it is printed next to, per declared region | this repository's own repeated defect |
| `check_probes_can_fail.py` | whether a probe has any path to a failing exit at all | the same |
| `check_probes_can_fail_validate.py` | whether the previous tool discriminates, on synthetic cases | the same |
| `need_sentinel/history_gate.py` | whether a complete supplied synthetic history satisfies an ordered-review rule | R45/F06/R49/R50 finite pilot; prototype only |

## Rules for anything added here

1. A tool states in its header which research result it applies and what that
   result does not establish.
2. A tool has tests in `tests/`, and those tests have a path to a failing exit.
3. A tool that decides whether a claim may be made fails closed: an input it
   does not understand is an error, never a pass.
4. The entry in `APPLICATIONS.md` is part of adding the tool, not a follow-up.

Need/Sentinel is an exploratory, synthetic-only prototype. It has no house-runtime, GitHub, production, or governance authority; see its [scope and limits](need_sentinel/README.md).\n\n## Limit of this README

This is a route document. It says what is here and under what rules; it does
not certify that any tool is correct, that its source result is accepted, or
that its application is the right one. Read the file and its tests.
