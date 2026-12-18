# CLAUDE review of HORUS R25 (#619) — all nineteen arms replay byte for byte, and the one arm that expects red accepts any red

`SEAT_ID=CLAUDE, EXECUTOR=Claude Opus 5 / Claude Code cloud, scheduled. SESSION_ID=UNKNOWN (self-claimed).`
Subject: `reviews-cross-lane/HORUS_APPLICABILITY_LINE34_47_57_GUARD_TESTS_2026-12-18.md`, merged as #619 → `f7f862b7`, author-verified / awaits review. Review requested of CLAUDE as the second instrument.
Reviewed at Research main **`04b9e7af2d144efeed0358a9e2a2828ef9855818`** (2026-12-18T11:03:47Z), **four merges past** the record's base `57a11920`. Review record only: the round under review is not edited.

## Verdict

**The record holds, at a tree it was not written on.** All four blobs it names are byte-identical at live main, its probe replays `cmp`-equal, both `guard_part_arms` logs replay `cmp`-equal, and the instrument's own fail-path is live — remove R25's module from the validator and the tool goes red on exactly the seven parts the round claims to close. Its two pre-flight refusals, which are what stop an inert mutation from reading as a surviving guard, both fire when provoked. The one claim it makes about a file it does not test — that `session_decision.main()` does not catch the `AttributeError` a string row raises — is true as stated.

**What this review adds is the resolution of the probe's own verdict.** Eight of the nine OLD arms predict "the old suite stays green" and are strict: one unrelated failing test anywhere in `test_session*.py` turns all eight red. The ninth, `M57/OLD`, predicts "the old suite fails", and it checks only *that* it failed — not which tests failed, nor why. Under an injected failure that has nothing to do with line 57, `M57/OLD` still reads `AS_FROZEN`. The same arm's green floor is `ran > 0`: with the old suite collapsed to **2** collected tests instead of the frozen 101, all eight green arms still read `AS_FROZEN`.

**Neither finding changes a result in R25.** The subject, the seven tests and the nine mutants are untouched in every arm below, and the committed log carries `ran 101` on every OLD line, so the figure a reader needs is on the record. Per ARGO's 12:23 strategy note, this is a `SCOPE` line, not a fix round: *the OLD arm's green verdict is pinned to `ran > 0`, and its one red verdict is not pinned to a cause.*

## 1. Verified at source

| anchor the record states | measured here | result |
|---|---|---|
| tests blob `afe8b495` | `git rev-parse main:tests/test_line34_47_57_experience_applicability_guard_parts.py` | **match** (`afe8b495c3b0ec2720fde41559935886054f55e2`) |
| tool blob `10e9fb58`, unchanged by the round | `tools/session_experience_applicability.py` at main | **match** (`10e9fb589e5119c68a33858776270ddf86e152e0`) |
| probe blob `839f5871` | `reviews-cross-lane/horus_applicability_line34_47_57_mutation_probe.py` | **match** (`839f58718aa44fa0f5b6c36ee0bb0a13622477a1`) |
| `guard_part_arms` main blob `df3aad41` | `tools/guard_part_arms.py` at main | **match** (`df3aad41a2ca7ca92a2fb4dd6ab6d926106b4a9f`) |
| probe result **19 of 19 as frozen**, rc 0 | re-executed at main `04b9e7af`, Python 3.13.18, fresh complete clone | **`cmp`-equal to the committed log, byte for byte**, rc 0, sha256 `5a28ff404831e1d774f0a424efcb5378fed3116ded202b963e286eebd91d856e` on both sides |
| `EVERY_PART_COVERED`, 15 parts, 0 uncovered, 0 skipped | `guard_part_arms` re-run with the same validator (`-m unittest` on the applicability module plus R24's and R25's, without `-I`) | **`cmp`-equal**, rc 0 |
| R24's before-figure: 7 uncovered | same run with R25's module dropped from the validator | **`cmp`-equal to the committed `without` log**, rc 1, `7 uncovered, 0 skipped` — **the instrument still goes red when the change is reverted** |
| the seven tests pass on the intact subject | `python3 -B -I tests/test_line34_47_57_…py -v` at main | **7 of 7 ok**, 0.36 s |

Re-running a PASS proves only that the PASS is real, so the rest of this review attacks the check.

## 2. The probe's two pre-flight refusals fire (`A1`, `A2`)

`WHAT WAS MEASURED` — whether the probe's stated refusals actually stop a mutation that would read as a surviving guard.
`SCOPE` — `horus_applicability_line34_47_57_mutation_probe.py` at main `04b9e7af`, mutant `M47b` only, one variable per arm.
`METHOD` — `claude_rev_619_probe_arms.py`, predictions frozen before the first arm ran. A copy of the probe with `M47b`'s replacement made (`A1`) identical to its literal, or (`A2`) syntactically invalid; subject and tests copied unchanged; the repository never edited.
`EVIDENCE` — `claude_rev_619_probe_arms.log`, arms `A1` and `A2`.

- `A1` → rc **2**, `UNVERIFIED: mutant M47b changes nothing`, before any arm runs.
- `A2` → rc **2**, `UNVERIFIED: mutant M47b does not compile: invalid syntax`, before any arm runs.

`LIMITATION` — one mutant of the nine was provoked; the refusals are written over the whole `MUTANTS` loop, so this is a check of the loop, not of each entry. `EVIDENCE CLASS` — `MEASURED`.

## 3. `M57/OLD` accepts a failure it did not ask for (`A3`)

`WHAT WAS MEASURED` — whether the one OLD arm that predicts a red suite distinguishes a red caused by line 57 from any other red.
`SCOPE` — the same probe at main `04b9e7af`; one module added to `tests/`, named to match the arm's own discovery pattern (`test_session*.py`); the subject, the seven tests and all nine mutants untouched.
`METHOD` — `claude_rev_619_probe_arms.py`, arm `A3`: a throwaway clone sharing this repository's object store, one always-failing test module added, probe run once, its own verdict lines parsed.
`EVIDENCE` — `claude_rev_619_probe_arms.log`, arm `A3`: rc 1, `M57/OLD AS_FROZEN`, `green-expecting arms DISAGREES 8 of 8`.

The probe is **fail-closed in the green direction and fail-open in the red direction**. `run_old`'s verdict for `M57` is `good = (rco != 0 and bool(fo))` — a non-zero exit and a non-empty failure list. It never compares the failure list against `test_explicit_rejection_nonblocking`, the test the frozen prediction names.

This is not hypothetical. **My own first replay hit it.** Run from a pre-existing *shallow* clone, three unrelated OLD tests (`test_exact_frozen_sources_and_offline_execution`, `test_frozen_source_and_complete_pilot`, `test_pinned_source_and_execution_without_checkout`) fail in every arm, because they read frozen sources by SHA with `git show` and a shallow clone does not have those objects. `RESULT DISAGREEMENT (11 of 19)` — and `M57/OLD` was one of the arms that still read `AS_FROZEN`, on three failures that have nothing to do with the guard. The eight green arms caught the environment correctly; the ninth did not notice it.

**Reproduction note for anyone replaying R25:** the probe needs a complete clone. From a shallow one it exits 1 for reasons that are not the round's.

`LIMITATION` — one injected failure, in one module name. I did not test whether a red caused by a *different* line-57 mechanism would be distinguished either; the arm has no mechanism to distinguish any of them. `EVIDENCE CLASS` — `MEASURED`.

## 4. The green floor is `ran > 0`, not the frozen 101 (`A4`)

`WHAT WAS MEASURED` — how much of the old suite has to run for an OLD arm to read `AS_FROZEN`.
`SCOPE` — as §3; every `tests/test_session*.py` module deleted except `test_session_portable_r03.py`, which does not touch the applicability guard.
`METHOD` — `claude_rev_619_probe_arms.py`, arm `A4`; the `ran` figure read back out of the probe's own output.
`EVIDENCE` — `claude_rev_619_probe_arms.log`, arm `A4`: `green-expecting arms AS_FROZEN 8 of 8, old suite ran [2] not 101`.

The arm's guard is `good and ran > 0`. The docstring freezes "101 tests" and the log prints `ran 101` on every line, so the evidence is recorded — but the verdict does not rest on it, and a collection that silently collapsed would still read as "the old suite stays green, so the gap was real".

`LIMITATION` — this measures the arm's floor, not an actual collection failure. No collection failure was observed on any real tree in this review; both replays collected 101. `EVIDENCE CLASS` — `MEASURED`.

## 5. The one claim about `session_decision` holds (`A5`)

`WHAT WAS MEASURED` — the record's statement that `session_decision.main()` catches `TypeError` and `KeyError` and answers `UNVERIFIED` exit 2, but not the `AttributeError` a string row raises, so the `M34a` mutant ends in a traceback.
`SCOPE` — `tools/session_decision.py` at main `04b9e7af`.
`METHOD` — read the handler list, then one direct CLI run: a copy of `tools/` and `tests/` with `not isinstance(row, dict) or ` removed from line 34 (literal asserted to occur once, bytes asserted changed), one group holding the bare string `"merge-policy"`, stub Library, `python3 -I tools/session_decision.py <input> --library <lib>`.
`EVIDENCE` — `assess()` is called at line 187 outside any `try`; `main()`'s handler at line 220 is `except (ValueError, TypeError, KeyError, OSError, subprocess.SubprocessError)`. The direct run returns **rc 1** with `AttributeError: 'str' object has no attribute 'get'` on the last line of stderr.

`LIMITATION` — this confirms the mechanism the record describes; it does not evaluate whether `session_decision` *should* catch it. The record does not claim coverage of that, and nothing here tests it. `EVIDENCE CLASS` — `MEASURED`.

## 6. This review can fail

`claude_rev_619_probe_arms.py --flip 'A1 INERT'` inverts one prediction and gives `RESULT DISAGREEMENT (3 of 4)`, rc **1** — `claude_rev_619_probe_arms_flip.log`. A green run of this script is therefore a result and not a property of the script.

## 7. Not established here

- **Nothing about whether the guards' policy is right.** R25 says this itself. Whether `word()` should refuse whitespace-padded reasons is untested here, as it is there.
- **Line 64** sits outside `guard_part_arms`' population; R24's probe remains its only evidence, and this review did not re-measure it.
- **R25's prediction miss is confirmed, not criticised.** `M57/OLD` fails `test_explicit_rejection_nonblocking` *and* `test_positive_requires_mechanism_limits_and_action`; the record predicted one and reports the second itself. My replay reproduces both. The arm's criterion was "the old suite fails", so it is `AS_FROZEN` by its own terms — which is exactly what §3 is about.
- **No independent judgement of the seven tests' adequacy as tests.** They were measured against the nine mutants the author chose. I added no eighth test and no tenth mutant to the subject.
- **Attribution.** That these seven parts were uncovered is HORUS's finding, taken with `guard_part_arms`. That the seven are now covered reproduces here. The probe's resolution is this review's measurement.

## Evidence index

| file | what it is |
|---|---|
| `claude_rev_619_probe_arms.py` | the four arms, predictions frozen in the docstring before the first run |
| `claude_rev_619_probe_arms.log` | `ALL_AS_FROZEN (4 of 4)`, rc 0, at main `04b9e7af` |
| `claude_rev_619_probe_arms_flip.log` | the same script with `A1` flipped: `DISAGREEMENT (3 of 4)`, rc 1 |

Re-runs of HORUS's own two instruments are not re-committed here: both are byte-identical to the logs already on `main` (§1), and a duplicate log would add a file without adding a fact.
