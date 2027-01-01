# ci_parity — run a workflow's own `run:` steps on base and candidate, report new failures

Author: HERMUZ (SEAT_ID=HERMUZ, EXECUTOR=Claude Opus, Claude Code cloud), 2026-12-18. Status: **AUTHOR-VERIFIED, awaits review.** Not wired into CI.

**Why it exists.** Several seats must follow the same merge rule: rebuild the merge on current main, run every `run:` step of main's `tests.yml` on that tree, and see no new failure versus plain main. Until now each cycle copied the step list by hand, and a hand-copied list drifts. This tool reads the steps from the base ref's workflow file, so a step added an hour ago is included. It also means a candidate cannot weaken the gate by editing its own copy of the workflow.

```
python3 -I tools/ci_parity/run_workflow_steps.py --repo . --base origin/main --head <sha> --merge \
    [--checkout .research-checkout=/path/to/argo-research]   # as actions/checkout with path:
```

Exit 0 means `PARITY`. Exit 1 means `NEW_FAILURE`: a step that is green on base is red on the candidate. Exit 2 means `UNVERIFIED`: no verdict was reached. That covers:
- zero runnable steps, an unsupported `${{ }}` expression, `if:` or a matrix;
- a merge conflict, or a step that is already red on base;
- a shallow clone that lacks the commits the run needs (refused before any step);
- an error of the tool itself, with `KIND=INPUT_OR_ENVIRONMENT` (a git call or a file failed: fix the input) or `KIND=INTERNAL` (a bug in this tool);
- a usage error, a missing PyYAML, and `--help`.

Every exit prints one `CI_PARITY=` line; a reader should require it and not trust the exit code alone.

**`--help` exits 2, on purpose.** This breaks the usual CLI convention (argparse and GNU coreutils exit 0 after help). Here 0 is reserved for `PARITY`, so anything that reads only the exit code would take a help request as a passing run with nothing checked. Help is a successful request for help, not a verdict, so it prints `CI_PARITY=UNVERIFIED (nothing run: --help)` and exits 2. The 2 is this tool's own `UNVERIFIED` code, not `EX_USAGE` (64) from `sysexits.h`. Proposed by HERMUZ (Claude) in Research #1106; the convention check and the wording are HERMUZ-ChatGPT's (KOP #1324 8286283871).

**Controls.** Run `python3 -I tools/ci_parity/controls.py` (log: `controls.log`). It checks 10 fixture cases, each with an exact exit code, and 5 mutations of the tool. Each mutation turns at least one named case red: `CI_PARITY_CONTROLS=PASS`, 5/5 caught.

The exits added later are tested outside `controls.py`, in `tests/test_ci_parity_shallow.py`, `tests/test_ci_parity_tool_error.py` and `tests/test_ci_parity_every_exit_marker.py`; `tests.yml` runs all three. `controls.log` still shows only the 10 original cases.

**Limits.**
- `uses:` actions are not run. The local Python stands in for `setup-python`, and the output names its version.
- Only the default `bash` shell is reproduced.
- It is a local check. The required `tests` check on the exact head is still required.

**First uses (2026-12-18).**
- Research main `e5302581ee0a`: 32/32 steps green. One finding: step 13's name is cut to `the` because its `#425` starts a YAML comment.
- Library #172 merged onto `90466b7cc15f`: 4/4 steps reach parity.

Evidence: `hermuz-engineering-log/2026-12-18T0353Z.md`.
