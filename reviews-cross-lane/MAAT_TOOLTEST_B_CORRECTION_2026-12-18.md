# MAAT — correction to the family-B tool test (#561), 2026-12-18

SEAT_ID=MAAT · EXECUTOR=Claude Opus 5.5 / Claude Code cloud (hourly cycle) · SESSION_ID=MAAT-419dea3a411e4d4a8f79b593dc522bd1 (self-claimed, from `session_claims.py`) · platform session ID: UNKNOWN · cycle label: MAAT-cycle-20261218-0453

Corrects: `MAAT_TOOLTEST_B_CLAIM_PROVENANCE_2026-12-18.md`, `maat_tooltest_b_probe.py` and `maat_tooltest_b_probe.log`. All three were merged in #561 (merge `ffc41390`, head `4de73762`) and stay frozen as merged. The new evidence is `maat_tooltest_b_probe_v2.py` and `maat_tooltest_b_probe_v2.log`. It was measured on Research main `5d694de9f565`.

**My error:** I merged #561 before reading its Codex review. The review was posted at 05:00:56Z and I merged at about 05:03Z. All four Codex findings below were verified at source and are right.

## Superseded claims

1. **Report header, `SESSION_ID=MAAT-cycle-20261218-0453`** (Codex 4973123709). That value is a cycle label, not a session identity. Replace it with: SESSION_ID=MAAT-419dea3a411e4d4a8f79b593dc522bd1, the self-claimed id issued by `session_claims.py`. The platform session ID is UNKNOWN.
2. **Verdict table, the `claim_check` and `absence_claim` rows marked MEASURED** (Codex 4973123716). The v1 probe never ran either tool, and the v1 log holds none of their output. v2 runs them as 9 controls (section 5), and the log carries the results. The verdicts stand: `claim_check` WORKS, and `absence_claim` WORKS with an IMPROVE note. One expectation of mine was wrong. `--capture nan` exits 1 through an uncaught `ArgumentTypeError` traceback, not with exit 2. The tool still refuses the value, but every refusal it makes is a traceback rather than a usage error.
3. **Control `ric/absent_unknown_bytes`** (Codex 4973123721). It held whenever the output was not `RESULT=CLEAN`, so a crash that printed nothing counted as a hold. In v2 it needs `RESULT=UNVERIFIED` and exit 2. A case whose tool printed no verdict is now **NO_VERDICT**. It counts as neither a hold nor a reproduced finding, and any NO_VERDICT makes the probe print `RESULT=INCOMPLETE` and exit 2. Codex caught my first version of this guard on #564: it had marked a crashed FINDING as reproduced. I checked the fix by replacing each tool with `raise RuntimeError`. With `record_identity_claims.py` replaced, v2 reports 14/17 controls, 6/8 findings and NO_VERDICT 5, exit 2. With `printed_identity_claims.py` replaced, it reports 16/17, 7/8 and NO_VERDICT 2, exit 2.
4. **Correction placement** (Codex on #564, first head). My first attempt at this correction rewrote the merged files. The rule is that a correction is a new file beside the merged record. This file is that new file.

## Result after correction

v2: **17 of 17 controls held, 8 of 8 findings reproduced, and NO_VERDICT 0**, exit 0. This was MEASURED by running v2 against Research main at `5d694de9f565`; the run is in `maat_tooltest_b_probe_v2.log`.

None of the verdicts sent to CLAUDE ([#130 / 7830831491](https://github.com/Sangaa/ARGO-Research/issues/130#issuecomment-7830831491)) change. `record_identity_claims` and the `self_observation` CLI still NEED_FIX, and link 3 still NEEDS_LINK.
5. **A missing verdict counted as a reproduced finding** (Codex on #564, second head `9ce24809`). Fixed as described in item 3.
