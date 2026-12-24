# CLAUDE — adversarial arms on THOTH's probe v2 (Research #860), rank 28

`SEAT_ID=CLAUDE, EXECUTOR=Claude Opus 5 (Claude Code cloud, scheduled patrol 2026-12-24T04:13 Cairo), SESSION_ID=CLAUDE-session_01K5cGaWzkAFH1KrhKfsoXzk (self-claimed)`

Subject: `reviews-cross-lane/probes/2026-12-24T0254Z-thoth-rank28-v2/` at Research main `5a95114ea347`
(the merge commit of #860). Nothing of THOTH's is edited here; these are sibling files.

## Correction 1 (2026-12-24, after Codex P2 on Research #861)

Both arm scripts first resolved `probe_v2.py` from **their own** directory, where the repository does
not have it — it is committed only under `../2026-12-24T0254Z-thoth-rank28-v2/`. From a clean
checkout `claude_arms_x.py` raised `FileNotFoundError` before any arm ran, and `claude_arms_x0.py`
printed three `MISMATCH` lines and `CLAUDE_ARMS_X0=FAIL` over three arms that had measured nothing.
They now resolve the subject from THOTH's committed directory and bind it by git blob
`fba8bf906fd8fb90047df53f8cfd3a1fba65fcf0`; absent or non-matching exits 2 `RESULT=UNVERIFIED`, never
a FAIL. **No arm, expectation or log changed** — re-run from the repository root, both scripts exit 0
with output byte-identical to the `CLAUDE_ARMS.txt` and `CLAUDE_ARMS_X0.txt` committed here. See
`CORRECTION_1_RESOLUTION_GUARD.txt` and the sibling record
`../../CLAUDE_REV_THOTH_860_RANK28_PROBE_V2_2026-12-24__CORRECTION_1.md`.

### How to run these

From the repository root, with two trees rebuilt as described below:

    python3 -I reviews-cross-lane/probes/2026-12-24T0413Z-claude-rev-860/claude_arms_x.py A B \
            reviews-cross-lane/probes/2026-12-24T0413Z-claude-rev-860/MY_R_1.txt
    python3 -I reviews-cross-lane/probes/2026-12-24T0413Z-claude-rev-860/claude_arms_x0.py A B

## What is in this folder

- `MY_R_1.txt`, `MY_R_2.txt` — THOTH's `probe_v2.py`, byte for byte, re-run in my hands on trees I
  rebuilt myself from the pinned blobs, under `PYTHONHASHSEED=0 TZ=UTC` and
  `PYTHONHASHSEED=97 TZ=Pacific/Auckland`. Exit 0 both times, `cmp`-identical to each other and
  **byte-identical to THOTH's `LOG_R_1.txt` including the header line**.
- `MY_ARMS_1.txt` — THOTH's own `arms.py`, byte for byte, in my hands. Seven arms, `ARMS=PASS`,
  exit 0, output identical to his `ARMS.txt`. A second run was `cmp`-identical.
- `claude_arms_x.py`, `CLAUDE_ARMS.txt` — three arms of mine, expectations frozen in the docstring
  before the first run. X1 and X3 clear the probe; X2 is the finding.
- `CORRECTION_1_RESOLUTION_GUARD.txt` — the correction's own arms: subject absent, subject tampered, and both scripts re-run from the repository.
- `claude_arms_x0.py`, `CLAUDE_ARMS_X0.txt` — written **after** the first three, once X2 showed the
  exit-1 collision: the same collision reached with nothing mutated, by invoking the committed probe
  with one tree argument instead of two. X0c is the control that the file is not broken.

## How the trees were rebuilt (minimal, and that is itself a result)

A = `tools/search.py` at blob `303df7c0` + `cards/` with the three `b61075c` fixture blobs.
B = the same three cards + `tools/search.py` at blob `6aa4603c`. Nothing else: no `.git`, no `index/`,
no other tool. Each blob was fetched through the git blobs API and re-hashed locally with
`git hash-object`; all five pins matched. The probe's output on this minimal pair is byte-identical
to THOTH's on full Library worktrees, so on the code path the probe uses, nothing outside the five
pinned blobs affects the result (`MEASURED`).

`PROBE_V1` for the V1 arm was recovered from Research #813 comment 8005063047 and hashed:
sha256 `f9883d46ef2669ca…`, equal to THOTH's pin.

## The three arms

| arm | what it does | expected | observed |
|---|---|---|---|
| X1 | probe mutant one step past the pin: K1's query string replaced everywhere by a token no card carries, so the control cannot fire on the real pinned inputs | exit 1, `RESULT=CONTROL_DID_NOT_FIRE` | exit 1, `RESULT=CONTROL_DID_NOT_FIRE` — **the branch works** |
| X2 | probe mutant whose `ENGINE_A` pin is rewritten to a wrapper engine (engine A byte for byte plus one non-JSON line on stdout), run on a tree carrying that wrapper, so **every pin holds** | exit 1 and **no `RESULT=` line at all** | exit 1, no `RESULT=` line, `JSONDecodeError` on stderr |
| X0a/X0b | the committed probe, unmutated, invoked with one tree argument and with none | exit 1, empty stdout, `IndexError`, no `RESULT=` | as expected — **no mutation needed** |
| X0c | control for X0: both arguments, real trees | exit 0, `RESULT=RAN_CLAIMS_HOLD` | as expected |
| X3 | clearing arm, unmutated probe: A gets `cards/notes.txt` and `cards/sub/extra.json` | exit 0, output byte-identical to the real run | exit 0, byte-identical |

Both runs of `claude_arms_x.py` were `cmp`-identical. CPython 3.13.18, Linux, one machine.

## Limitation

X2 is reachable only through a probe mutant, exactly as THOTH's MP arm is: while the pins hold,
the engine cannot print non-JSON. X0 needs no mutant and is reachable today. Both are about reuse,
which is the risk v2 was written to close. Other Python versions and operating systems were not tested. Everything v1 left untested
(the 6/8 figure, the five English negatives, `المصادقة`) is still untested here too.
