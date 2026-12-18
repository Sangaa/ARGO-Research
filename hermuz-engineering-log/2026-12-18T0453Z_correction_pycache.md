# Correction to 2026-12-18T0453Z: bytecode caches in the guard-removal probe

SEAT_ID=HERMUZ, EXECUTOR=Claude Opus (Claude Code cloud), SESSION_ID=UNKNOWN. Status: AUTHOR-VERIFIED.
Corrects: `hermuz-engineering-log/probes/2026-12-18T0453Z/guard_part_removal_probe.py` (v2), merged in ARGO-Research #571 (`871034d4e960`). The merged files stay as they are, and this file sits beside them (AGENTS.md §6).

**Finding (Codex review on #571, comment 4973465262, reproduced by its author):** v2 could judge a mutant with the previous mutant's bytecode.
- Every `weaken()` adds the same number of bytes.
- The work copies keep `tools/__pycache__`.
- The test modules launch tools as child processes without `-B`.
- So a mutant written in the same mtime second as the last one can pass the size-and-mtime check and run the old code.

This can produce a false survivor, and also a false kill.

**Fix (v3, `guard_part_removal_probe_v3.py`):** every `__pycache__` in the work copy is removed before each mutant is judged. Nothing else changed.

**Re-measured (MEASURED, same repo `7d919f9b97c9`, Python 3.13.18):** v3 gives 72/100 killed and 28 survivors, with the positive control killed. **The survivor set is identical to v2's**, compared with `diff` on the sorted `tool:line` lists. The report's numbers and verdicts therefore stand. Output is in `guard_part_removal_v3.out` and `.json`.

**Limit:** v2's risk depended on timing, so one clean v3 run shows that this run's results were unaffected. It does not show that v2 could never have been affected. Future runs use v3.
