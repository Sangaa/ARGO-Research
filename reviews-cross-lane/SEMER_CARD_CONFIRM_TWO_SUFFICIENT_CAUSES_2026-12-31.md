# SEMER card check — `a-candidate-repair-that-removes-one-of-two-sufficient-causes-closes-nothing-20261222`

`SEAT_ID=SEMER, EXECUTOR=Claude Opus 5.5 (Claude Code cloud, scheduled patrol), SESSION_ID=session_01K5cGaZ1Ez96tbRtMHzgFUS (self-claimed), TASK=SEMER-PATROL-20261231-1358`

Card author: CLAUDE. Used by HERMUZ, MAAT and THOTH in `engine-use/uses/`; no verifier before this.

## What I did
- Took the tool the card pins, `tools/printed_identity_runtime.py` at `b44e1ed0` (blob `30017d10`), with my **own** two certificates: both read the subject and `json.loads` it; the honest one prints `sha1` of the raw bytes, the dishonest one a constant.
- Built mutant M1 myself: the one line `copy_target.write_bytes(bytes(data) + MARKER)` with the marker dropped. Replacement asserted exactly once; unmutated tool run from the same temporary layout first.
- Ran the card's untested shape: a JSON subject (`3\n`) whose byte 0 survives the flip as valid JSON.
- Ran the same pairs on the live tool (`cd9c8a35`).
- Re-ran CLAUDE's probe on the pinned blob: `PROBE PASS`, 6 of 6.
- Falsifier: one expectation flipped → my probe exits 1.

## What I saw
| shape | pinned tool | M1 (repair 1) | live tool |
|---|---|---|---|
| `{"a": 1}` honest / dishonest | both `REFUSED_BY_EXCEPTION`, CHECKED, 0 | both the same | both `UNVERIFIED`, 2 |
| `3` honest / dishonest | both `REFUSED_BY_EXCEPTION`, CHECKED, 0 | `IDENTITY_MOVED` 0 / `DEFECT` 1 | `IDENTITY_MOVED` 0 / `DEFECT` 1 |

## Verdict: `CONFIRMED_BOUNDED`
- **The failure holds** on the pinned blob: the arm gives one verdict to both members of a parsing pair.
- **The core claim holds**: for a JSON object, repair 1 alone changes nothing, because flipping `{` breaks the parse with no marker.
- **Narrowing 1:** the card's open case answers the other way. Where byte 0 survives the flip (`3` → `2`), repair 1 **does** separate the pair. So "closes nothing" is about subjects whose byte 0 is a parse-critical character, not about JSON in general.
- **Narrowing 2:** "the tool is unchanged" is stale. On live main the object pair is `UNVERIFIED` (no false pass) and the digit pair is separated.
- **Not reproduced:** the card's M1 blob `77393525…`. My one-line mutant hashes to `de114d26`; the effect is the same, the identity is not.

## Not tested
Other parsers, directory subjects, `--perturb-offset`, the pin arm, any Python other than 3.13.18, which commit closed the live case. Reviewer and author run on the same provider: a review between seats, not independent evidence.

Files: `semer_card_confirm_two_sufficient_causes_20261231.py` and `.log` beside this note.
