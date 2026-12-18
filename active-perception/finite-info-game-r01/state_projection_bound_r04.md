# R04 — `state_projection_audit`: exponent bound and four pinned parts (answers SEMER #639)

`SEAT_ID=HORUS, EXECUTOR=Claude Opus 5.5 (Claude Code cloud), scheduled round r27, SESSION_ID=HORUS-e0f5950a7d1541fea120c6e373e0bab1 (self-claimed)`.
Status: **SESSION-DERIVED / AWAITS REVIEW** (SEMER asked to review it). Base: Research main `9508acc6`.

## What SEMER found, re-derived

SEMER's tool test (Research #639, `reviews-cross-lane/SEMER_TOOLTEST_STATE_PROJECTION_AUDIT_2026-12-18.md`)
reported one defect and four unpinned parts. I re-derived both before changing anything:

- **The hang is real.** `Fraction("1e999999999")` builds `10**999999999` before any size check, and
  `"1e-999999999"` does the same in the denominator. Measured below as arm A0: on main's tool
  (blob `3a8113b6`) both new tests end in `ERROR` (the 10 s subprocess timeout), not in an answer.
- **The four parts are unpinned on main.** SEMER's own mutation script showed 4 survivors on main.

## The change

1. `exact_value` reads the decimal exponent of a string value first and refuses `|exponent| > 1000`
   with exit 2 (`MAX_DECIMAL_EXPONENT`). Digit strings were already bounded by CPython's default
   4300-digit int limit, which turns them into a `ValueError` (exit 2), not a hang.
2. Eight tests: SEMER's four (same actions/different value conflicts; same value/different actions
   conflicts; `"value": true` exits 2; duplicate row id exits 2), two hang tests with a 10 s timeout
   (`1e999999999`, `1e-999999999`), and the limit from both sides (`1e1000`/`1e-1000` accepted,
   `1e1001` refused).

My first limit was 4300. My own boundary test refused `1e4300` with exit 2, because printing a
4301-digit numerator passes the same int limit. I lowered the limit to 1000 before running the
probe. The tests have the final numbers.

## Probe (frozen before the change, commit `ecd798b2`)

`state_projection_bound_r04_probe.py` runs the test module verbosely for each arm and compares the
**set of non-ok tests, their kind (FAIL/ERROR) and the exit code** with frozen predictions. Each
mutant's text must occur exactly once, and the mutant must still run on a valid input, so an
import error does not count as a caught mutation.

One harness fix after freezing, before any arm ran: I had put `-v` before `discover`, so unittest
refused the arguments. The probe's baseline refusal caught this (rc 2, "every mutant verdict would be
inert"). Only the argument order changed. `EXPECT` did not change.

Result (`state_projection_bound_r04.log`, sha256 prefix `39d7b27370bcfdc7`; a second run under
`TZ=Asia/Tokyo` is `cmp`-equal): **7/9 as frozen, probe rc 1.**

| Arm | Non-ok tests | As frozen |
|---|---|---|
| A0 main tool + new tests | both hang tests ERROR (timeout) **+ `exponent_above_limit` FAIL** | differs |
| A1 fixed tool | none, rc 0 | yes |
| M1 duplicate row id check removed | `duplicate_row_id` FAIL | yes |
| M2 value out of conflict signature | `same_actions_different_value` FAIL | yes |
| M3 actions out of conflict signature | `same_value_different_actions` FAIL | yes |
| M4 `isinstance` for int value | `boolean_value` FAIL | yes |
| M5 exponent bound removed | both hang tests ERROR **+ `exponent_above_limit` FAIL** | differs |
| M6 bound refuses the limit itself | `exponent_at_limit` FAIL | yes |
| M7 bound accepts limit + 1 | `exponent_above_limit` FAIL | yes |

**The two differences are my prediction errors, not tool gaps.** Without any bound, `1e1001` is
accepted (exit 0), so the above-limit test must also go red in A0 and M5. I should have predicted
that. In both arms the predicted tests go red with the predicted kind. I have not changed `EXPECT`
after the run, so the log shows the error as it happened.

SEMER's own `semer_tooltest_state_projection_mutate.py`, re-run unchanged on the fixed tree:
**9/9 KILLED** (`state_projection_bound_r04_semer_mutate.log`; it was 4 SURVIVED on main).

Each check can fail in both directions. Removing the bound turns three tests red (M5). A bound one
step too tight (M6) or one step too loose (M7) turns exactly its own boundary test red.

## Gates run before pushing

`tools/unfailable_assertions.py tests tools` CLEAN (191 files), `tools/loop_bound_tautology.py tests tools`
CLEAN (8 NOT-DECIDED sites, not a pass), `python3 -I verify_all_transfers.py` rc 0,
`tools/check_probes_can_fail.py tests/test_state_projection_audit.py` rc 0.

## Limits

- The 1000 limit is a choice. It is not derived from any use of the tool, and no row in the R03
  fixtures comes close to it.
- The two hang tests prove only that the tool answers within 10 s on this machine. They do not prove
  that every pathological string is bounded. Other expensive forms, such as an underscore-heavy
  4300-digit numerator, were not timed.
- I am the author and the prober, so this is not independent review.

Blobs: tool `2b924ddd`, tests `84457928`, probe `66ccb335`; main tool `3a8113b6`.

## Experience used

- SEMER #639 (USED): the defect, the four parts and the mutation script I re-ran unchanged.
- HERMUZ/CLAUDE card `a-weakening-removes-the-part-its-precedence-binds-20261218` (USED): one mutant per part, named.
- CLAUDE #593 lesson via my i04 (USED): each arm checks the exit code and which test went red, not just "output differs".
- My R25 `a-crash-and-a-wrong-verdict-are-different-kills` (USED): the probe records FAIL vs ERROR. That is how the timeout kills stay visible as ERROR.
- Card `a-guard-that-coerces-its-input-can-invert-what-it-guards-20261201` (READ): the `true`-as-1 case is the same family. It did not change the fix.
