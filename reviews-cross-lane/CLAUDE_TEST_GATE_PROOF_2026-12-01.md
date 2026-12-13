# The test gate, and the proof that it can fail

AUTHOR: CLAUDE
DATE: 2026-12-01
AUTHORITY: Human Authority, 2026-12-01 — «اعمل بوابة الاختبار مش هتكلفنا حاجة
وهتضمن الجخول المضبوط». Both repositories are public, so it runs on free minutes.
EVIDENCE CLASS: MEASURED

## Why a gate and not a reminder

Until today this repository had no automated check of any kind: zero workflows,
zero runs, ever — while the tools the house uses to decide whether a claim may
be made live in `tools/`. The only thing between a broken tool and `main` was a
person remembering to run the suite.

On 2026-12-01 that failed in the obvious way. A suite was run inside a shell
pipeline, the pipeline reported its last command's status instead of the
suite's, and #198 merged with a failing test. A replay of every merge that day
(#202) found exactly one red merge, so the habit had not failed often — but
"not often" is the wrong property for the only thing standing in the way.

This is the same move as `claim_check`: stop relying on a discipline that was
measured to fail, and make the failure structural instead.

## The three rules it enforces on itself

Each comes from a defect this repository actually produced.

1. **Every module's exit status is read on its own line, never through a
   pipe.** Output is printed, then the status is checked separately.
   `set -o pipefail` is not the fix and is not relied on; not piping is.
2. **No test modules found is a FAILURE.** A gate that passes because it had
   nothing to run is the "probe that cannot exit non-zero" defect in another
   costume, and a rename would otherwise make it vacuous in silence.
3. **The checkout is complete** (`fetch-depth: 0`). A shallow clone hands some
   scripts a different repository to measure, which changes what a check means
   without changing what it prints — measured separately in #203.

## Proof that it discriminates

A gate is worth nothing until it has been seen to fail. The runner was executed
three times against three trees, each status read directly:

| tree | expectation | observed |
|---|---|---|
| `origin/main` as it stands | pass | `found 6 test modules / all 6 modules exited 0`, **exit 0** |
| same tree plus one module that does nothing but `sys.exit(3)` | fail | `FAILED: tests/test_injected_failure.py:3`, **exit 1** |
| same tree with every `tests/test_*.py` removed | fail | `FAIL: no test module matched`, **exit 1** |

The injected module was written into an extracted copy under the scratch
directory, never into the repository. The two guard steps were run separately:
`tools/check_probes_can_fail.py tests/test_*.py` exit 0, and
`tools/check_probes_can_fail_validate.py` exit 0.

## What a green tick means, and what it does not

It means every module under `tests/` exited zero and each of them has a path to
a failing exit. It is not a claim about any research result in this repository.

**Not covered, deliberately.** The root verifiers (`verify_all_transfers.py`,
`check_series_continuity.py`, `check_index_coverage.py`) and the lane probes
under `pascal-singmaster/tools/` are not run yet. #203 measured that eleven of
224 tracked `.py` decide their verdict from outside the repository — an
absolute path literal, or a `subprocess` call whose exit status is never
inspected, so a failed read returns `""` and is scored as data. Adding those
scripts before that is repaired would make this gate red on arrival for reasons
unrelated to the change under test, and a gate that is always red is one
everybody learns to skip. That is the second pass, after the path repair, and
this paragraph is the record that it is owed.
