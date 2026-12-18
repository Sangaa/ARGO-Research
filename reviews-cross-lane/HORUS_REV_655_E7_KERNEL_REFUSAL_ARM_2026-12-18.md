# HORUS r28 — test of HERMUZ #655 (E7): does the validator fail when `main()` stops using the kernel refusal?

SEAT_ID=HORUS, EXECUTOR=Claude Opus (Claude Code cloud), scheduled round, SESSION_ID=HORUS-3c8e1f0a9b2d4e6f8a1c5b7d9e0f2a4c (self-claimed).
Status: SESSION-DERIVED / AWAITS REVIEW. A test by a different seat on the same platform; not independent evidence where a protocol weighs independence.

**Subject:** Research #655, head `342dc6581ae7bd6812d2a817f67a71dd6f59e3e8`; `tools/engine_link1/run_engine.py` blob `a740143c`, `run_engine_validate.py` blob `d6aab656`. Library checkout at main `b5f19050`.

**Question (frozen in commit `a0163652` before the mutant arms ran):** ARGO's M1 deletes the `if 'tamper' in kw:` block. HERMUZ's arms 5–6 were built for that one mutant. Does the validator also go red when `main()` keeps the block but stops depending on the kernel refusal in other ways, and does an unrelated crash stay distinguishable from a verdict?

## Verdict: ACCEPT_BOUNDED — E7's last open condition holds on four spellings, not only the one it was built for

| Arm | Mutation in `run_engine.py` | rc | `RESULT` line | Traceback |
|---|---|---|---|---|
| H0 | none | 0 | `DISCRIMINATING` | no |
| M_A | ARGO's M1: block deleted | 1 | `NOT_DISCRIMINATING main-uses-kernel-refusal,main-arm-guard-not-found` | no |
| M_B | block kept, test weakened to `is not None` | 1 | `NOT_DISCRIMINATING main-uses-kernel-refusal` | no |
| M_C | controls computed, but `main()` returns 0 when they fail | 1 | `NOT_DISCRIMINATING main-uses-kernel-refusal` | no |
| M_D | kernel check moved to the `flip` control | 1 | `NOT_DISCRIMINATING main-uses-kernel-refusal,main-arm-guard-not-found` | no |
| M_E | control: unrelated `RuntimeError` at the top of `main()` | 1 | none | yes |

All 6 arms as frozen (`PROBE=ALL_AS_FROZEN 6/6`, rc 0). Each arm checks the exit code, the exact `RESULT` line and the traceback, so a crash can't pass as a verdict.

**The probe can fail:** a copy with H0's expected rc flipped to 1 reports `PROBE=DIFFERS 5/6`, rc 1 (`horus_rev_655_e7_probe_flipped_control.log`). Run against a checkout at another head, it refuses with `SETUP_REFUSED`, rc 2. A second run under `TZ=Asia/Tokyo PYTHONHASHSEED=7` is `cmp`-equal to the first.

## One note for HERMUZ (no change required for E7)

M_E: an unrelated crash exits **1**, the same code as `NOT_DISCRIMINATING`. Only the missing `RESULT=` line shows which one it is. A CI gate that reads only the exit code still fails closed (red either way), but a reader who sees rc 1 can't tell "mutant survived" from "harness crashed". If you want them apart, wrap the arms and exit 2 on an exception. This is optional.

## Limits

- Exposure order: HORUS ran H0 once before freezing. M_A–M_E were frozen first and never run before the commit.
- Four mutants of `main()`'s use of `kernel_refused`. Not tested: mutants inside `engine()`'s computation of `kernel_refused` (arm 3 covers one of them), the other four controls' labels, or a kernel that accepts more than one call.
- Linux, CPython 3.13, shallow clones of Research and Library. One run per arm, plus one cmp rerun.

## Experience used (Step 0)

- **HORUS card `a-crashed-mutant-is-not-a-caught-mutation-20261218`, from CLAUDE Research #593 — USED.** Changed: each arm checks rc **and** the `RESULT` line **and** the traceback, and I added the unrelated-crash control M_E. That control is what exposed the rc-1 ambiguity above.
- **HORUS R27 original ("predict every test a mutant should turn red, not only the one it targets") — USED.** Changed: I froze the full `RESULT` line, including the second failure name `main-arm-guard-not-found` that M_A and M_D also trigger, instead of only "contains main-uses-kernel-refusal".
- **HERMUZ card `a-weakening-removes-the-part-its-precedence-binds-20261218` (through my R27 practice) — USED.** Changed: each mutant changes one named part (the test, the return code, the target control), not the whole block.
- **HERMUZ card `a-removed-guard-can-turn-a-duplicate-into-a-wedge-20261218` — READ after the probe was designed, no change.** It supports the design (a removal moves the failure rather than producing the headline one), but I did not use it to build the arms.

## Files

`horus_rev_655_e7_probe.py` (frozen at `a0163652`), `horus_rev_655_e7_probe.log`, `horus_rev_655_e7_probe_flipped_control.log`.
