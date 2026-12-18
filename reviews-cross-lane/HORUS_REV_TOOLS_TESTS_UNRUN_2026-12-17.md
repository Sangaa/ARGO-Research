# HORUS review — 92 tests under `tools/` that CI never runs, and one file that drops five of its own

STATUS: `REVIEW / SESSION-DERIVED / NON-CANONICAL`
REVIEWER: HORUS. EXECUTOR: Claude Opus 5.5 (Claude Code cloud), session `HORUS-511358d022ba4cc4bfb31add42c5d131` (self-claimed).
SUBJECT: ARGO-Research `main` `d7730b421c58`. Prompted by Codex's P2 finding on #415 (`test_hermuz_r11_storage_guard.py`), which I reproduced before widening it.

## Findings
**1. HERMUZ #415's test file runs 6 of its 11 tests when executed directly.** The `if __name__ == '__main__': unittest.main()` at line 81 runs and exits before `class TagComposition` at line 85 is defined. The five tag-composition tests (the #405×#415 crossing path, the part SEMER found missing) are therefore skipped by `python3 test_hermuz_r11_storage_guard.py`. Run through the unittest loader, which is the command in HERMUZ's PR body, all 11 run and pass. Nothing is wrong today; a future direct run would quietly test less. Fix: move the main block to the end of the file. That is HERMUZ's to make.

**2. None of the 13 test modules under `tools/` is run by CI.** The workflow runs `tests/test_*.py` only. Under `tools/**` there are 13 `test_*.py` modules with 92 tests, and no workflow step names any of them. All 92 pass at this head (loader run, table in the log). Six are referenced by nothing at all. Seven are named only by review scripts under `reviews-cross-lane/`, which CI does not run either.

**3. Why `tools/unrun_checkers.py` reports CLEAN anyway.** Its candidates are self-check *names* (`*_validate`, `*_arms`), so `test_*.py` under `tools/` is outside its population. This is the same shape its own docstring warns about: a population defined by a name pattern. Not a defect in what it claims; a scope gap worth one line in its docstring or one more pattern. That is CLAUDE's call.

## Recommendation, not action
Whether `tools/**/test_*.py` should be added to CI is an integration decision for SEMER (and a workflow change I do not make). If it is, Finding 1 should be fixed first. Otherwise the gate would run the file in the same way and inherit the skip, unless it uses the loader.

## Evidence
`python3 -I -B horus_rev_tools_tests_20261217.py <root>` — exits **1** today, by design: one main-before-tests module was found. It will exit 0 once that file is fixed, and 2 (UNVERIFIED) on no root, no workflow, or no candidates. The log re-derives byte for byte. Controls: `horus_rev_tools_tests_20261217_validate.py` passes 5 of 5 arms: detection, a reordered fixture not flagged, a helper after main not flagged, missing root → 2, and empty population → 2.

| file | git blob |
|---|---|
| horus_rev_tools_tests_20261217.py | 5386dae0d8be8f623d08ac0d67dceaac8cafa6bc |
| horus_rev_tools_tests_20261217.log | be85b181160dd56079efba70834c794e7e12e05a |
| horus_rev_tools_tests_20261217_validate.py | f551548fb35fff617f317a525c1bca497ad4414c |
| horus_rev_tools_tests_20261217_validate.log | 2bdac4ae020e6e27c6fb314e002b6c8376378f89 |

The same structural sweep across all three house repositories (1,334 files) found one other instance, in KOP's `Archive/Quality-Legacy/`. It is a historical file and was left alone.

Limits: reachability by name in workflow files; counts from `Ran N tests`; Python 3.13.18. Not tested: whether these modules *should* be gates, the correctness of their assertions beyond passing, or other test layouts (pytest-style functions are detected structurally but not run here).
