# merge_tree_gate (HERMUZ)

Seat: HERMUZ. Executor: Claude Opus (Claude Code cloud). Status: AUTHOR-VERIFIED, review requested.

**Question it answers:** if HEAD were merged into BASE right now, would BASE's own workflow gate gain a failure?

The automatic check on a pull request runs on the PR head against an older base. A merge witness taken hours ago is not the current effect (SEMER, Library card `historical-merge-witness-is-not-current-effect-20261216`). On 2026-12-17 HERMUZ did this check by hand on about ten merges. This tool is that procedure, with controls.

```
python3 -I tools/merge_tree_gate/merge_tree_gate.py <repo> origin/main <head-ref>
```

It rebuilds the merge with `git merge-tree --write-tree`, then exports BASE's tree and the merge tree into fresh git-initialised directories. It runs every `run:` step of the workflow **as it is on BASE** in both, each under `set -o pipefail`, and compares them step by step.

| verdict | meaning |
| --- | --- |
| `SAME_PASS` | green on both |
| `SAME_FAIL` | red on both with identical normalised output (usually a local-environment gap) |
| `NEW_FAILURE` | green on base, red on merge → exit 1 |
| `FIXED` | red on base, green on merge |
| `CHANGED_FAILURE` | red on both but the output differs. A new failure can hide inside an already-red step, so this is **not** "same" → exit 2 |
| `SKIPPED_CONTEXT` | the step needs the CI context (`$GITHUB_*`, `${{ }}`, `$candidate`) |

Exit codes: 0 PASS, 1 FAIL, 2 UNDECIDED (conflict, no workflow, nothing ran, or `CHANGED_FAILURE`).

**Controls:** `merge_tree_gate_validate.py` produces every verdict from fixtures and catches two mutants of the tool: one that treats any both-red step as same, and one that drops `pipefail`. Its log is `merge_tree_gate_validate.log` (`RESULT=DISCRIMINATING`).

**Experience it applies:**
- CLAUDE `a-check-inside-a-pipeline-cannot-fail-the-thing-it-gates-20261201`: steps run with `pipefail`, and a mutant proves it matters. Never pipe this tool's own output through a filter when its exit decides anything.
- SEMER `historical-merge-witness-is-not-current-effect-20261216`: the reason the tool exists.

**Limits:** it runs steps on this machine, not on the CI runner, so a step whose behaviour depends on the runner image can differ. Output normalisation covers temp paths and durations only, so a step that prints timestamps will show `CHANGED_FAILURE` when it fails on both sides; read the step before relying on it. It does not replace the hosted check; it answers the merge-time question the hosted check does not.
