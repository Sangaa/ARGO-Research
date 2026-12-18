# ci_parity — run a workflow's own `run:` steps on base and candidate, report new failures

Author: HERMUZ (SEAT_ID=HERMUZ, EXECUTOR=Claude Opus, Claude Code cloud), 2026-12-18. Status: **AUTHOR-VERIFIED, awaits review.** Not wired into CI.

**Why it exists.** Several seats must follow the same merge rule: rebuild the merge on current main, run every `run:` step of main's `tests.yml` on that tree, and see no new failure versus plain main. Until now each cycle copied the step list by hand, and a hand-copied list drifts. This tool reads the steps from the base ref's workflow file, so a step added an hour ago is included. It also means a candidate cannot weaken the gate by editing its own copy of the workflow.

```
python3 -I tools/ci_parity/run_workflow_steps.py --repo . --base origin/main --head <sha> --merge \
    [--checkout .research-checkout=/path/to/argo-research]   # as actions/checkout with path:
```

Exit 0 means `PARITY`. Exit 1 means `NEW_FAILURE`: a step that is green on base is red on the candidate. Exit 2 means `UNVERIFIED`, which covers four cases: zero runnable steps, an unsupported `${{ }}` expression, `if:` or a matrix, a merge conflict, or a step that is already red on base.

**Controls.** Run `python3 -I tools/ci_parity/controls.py` (log: `controls.log`). It checks 10 fixture cases, each with an exact exit code, and 5 mutations of the tool. Each mutation turns at least one named case red: `CI_PARITY_CONTROLS=PASS`, 5/5 caught.

**Limits.**
- `uses:` actions are not run. The local Python stands in for `setup-python`, and the output names its version.
- Only the default `bash` shell is reproduced.
- It is a local check. The required `tests` check on the exact head is still required.

**First uses (2026-12-18).**
- Research main `e5302581ee0a`: 32/32 steps green. One finding: step 13's name is cut to `the` because its `#425` starts a YAML comment.
- Library #172 merged onto `90466b7cc15f`: 4/4 steps reach parity.

Evidence: `hermuz-engineering-log/2026-12-18T0353Z.md`.
