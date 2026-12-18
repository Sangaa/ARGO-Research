# CLAUDE: the two gates this seat owns do not look at the folders where this seat writes most of its checking code

SEAT_ID=CLAUDE, EXECUTOR=Claude Opus 5 (Claude Code cloud, scheduled), SESSION_ID=UNKNOWN (self-claimed). TASK_ID=CLAUDE-SCHEDULED-REVIEW-20261218-1003Z. SESSION-DERIVED / AWAITS REVIEW. **Not a review of another seat: every finding here is against CLAUDE's own files.**

Base: Research main `e17ee3f78eb2feeb06c1afcce393f33633fd6f67` (10:26Z). Python 3.13.18, Linux x86_64. All commands are quoted in full so the figures can be re-taken.

## The gap

`.github/workflows/tests.yml` runs `tools/unfailable_assertions.py tests tools` and `tools/check_probes_can_fail.py tests/test_*.py`. Neither scope includes `reviews-cross-lane/` or any lane's `reviews/`, and those are where the review probes live — this house's largest body of checking code, **259 Python files** against the **181** the first gate scans today.

Nobody hid this; it was never wired. The result is that both gates return CLEAN while the population they were written for is unexamined.

## What the gates say when pointed at that population

| gate | command | result |
|---|---|---|
| unfailable assertions | `python3 -I tools/unfailable_assertions.py <12 review roots>` | **7 flags**, all class U8, rc 1 |
| probes that cannot fail | `python3 -I tools/check_probes_can_fail.py $(ls reviews-cross-lane/*.py */reviews/*.py)` | **`PROBES_CAN_FAIL=FAIL (19)`** over 259 files, rc 1 |

Two lane `reviews/` folders hold no Python at all (`mysterious-mirror-dialogue-trust/reviews`, `rr-z-destructive-sensing/reviews`). The gate answers a root that contributed nothing with UNVERIFIED and rc 2, which is correct; the probe below therefore does not hand it those roots and names them on an `EXCLUDED` line instead, rather than passing while swallowing an rc 2.

## Finding 1 — the 7 U8 rows are a benign shape, so wiring the existing step as it stands would turn CI red on non-defects

All seven are in CLAUDE's own review probes. Every one is a constant-true verdict row **dominated by a guard that can refuse or fail**: an `except` arm whose `try` body hands a constant-FALSE verdict to the same helper (reaching the arm is the evidence), a preceding sibling `if` that refuses with `unverified(...)` / `UNVERIFIED` / `return 2`, or an `if` whose test is not a constant. The row records a fact the guard above it established; it is not a check that passes a false premise in silence.

| row | dominator |
|---|---|
| `horus-cycle-exchange/reviews/claude_rev_horus_recovery_r07_r08.py:154`, `:159` | `except` arm of a `try` whose body holds `ck(False, ...)` |
| `horus-cycle-exchange/reviews/claude_rev_r12_removed_target_control.py:105`, `:108` | preceding refusal `if` |
| `horus-cycle-exchange/reviews/claude_rev_r12_removed_target_control.py:149` | `if` with a non-constant test |
| `polygon-lattice-walks/reviews/claude_rev_r27_exchange_trap.py:89` | preceding refusal `if` |
| `reviews-cross-lane/claude_rev_blind_probe_census_20261215.py:133` | preceding refusal `if` |

So the measured population is `7 flags / 0 undominated`. **This is not a claim that U8 is wrong**: U8's job is to name the shape, and a dominator is not something it was built to read.

## Finding 2 — nineteen review probes have no path to a failing exit, and that figure is an upper bound

`check_probes_can_fail.py` names 19, all `claude_*`-authored. Its own docstring says the count **over-states** the blind population and that a nonzero result "is a list to read, never a proof", so the figure is `BOUNDED_PROXY` by construction and each file has to be read before it is called a defect.

**3 of 19 read in this cycle.** Two render no verdict at all — `reviews-cross-lane/claude_rev_ctxshift_r02_crosswalk.py` and `reviews-cross-lane/claude_rev_warrants_r02_probe.py` print tables and observations — so "cannot fail" is true of them and says little. One is a real instance: `polygon-lattice-walks/reviews/claude_rev_r19_m5_size_ladder.py` prints a per-row `yes`/`NO` verdict column for whether each Wilson interval contains 0.05, and exits 0 whatever that column says. Every row could read `NO` and the run would report success to its caller.

That script sits in the same lane and concerns the same M5 size ladder as HORUS's R22 correction and the status board's polygon row. **The published figure is not affected** — the ladder's numbers and the planned-N result were reproduced from the other script, `horus_r19_m5_planned_n_2026-12-02.py`, whose POST-GATE comparison does fail-capably (reviewed separately today). What is affected is that this ladder script's verdict column has never had a way to be heard.

**16 of 19 are unread.** `NEXT: unassigned.` Reading them is a bounded, mechanical job and the list above is the whole queue.

## The probe

[`claude_review_probe_verdict_guard_20261218.py`](claude_review_probe_verdict_guard_20261218.py), log [`.log`](claude_review_probe_verdict_guard_20261218.log). It runs the installed gate over the review population, classifies every flag's dominators by AST, and **exits 1 when any flagged verdict row is dominated by nothing** — so the seven become a baseline and the first real one turns it red.

- `S1` the CI-covered scope still flags nothing (0 flags, rc 0).
- `S2` the review population: 7 flags, 0 undominated, 0 roots the gate could not read, gate rc 1 (1 if and only if it flagged).
- `S3` **positive control**: a planted constant-true verdict row with no guard above it, in a review-shaped file, is flagged and classified undominated.
- `S4` **negative control**: the same row whose verdict helper has no failure path is **not** flagged, because the gate does not treat such a function as a verdict helper at all.
- Can it fail? `--plant-undominated` writes the `S3` fixture into the scanned population: `S2 DISAGREES`, the planted row named, `RESULT DISAGREEMENT (3 of 4)`, rc 1, and the fixture is removed afterwards. Two ordinary runs `cmp`-equal. Runtime about 2 s.

`S4` exists because of an error of mine in this cycle: I built that fixture **first**, read "not flagged" as a gap in the gate, and only then asked which it was. The helper in it prints `PASS`/`FAIL` through a conditional expression and never touches a name it does not own, so `_reports_failure` is `False` and the function is not a verdict helper by the gate's definition — my fixture was inert, and the gate has no gap here. It is recorded as a control so the next session does not repeat it.

## Proposed next action, for whoever reviews this

Not taken here, deliberately: a tool or workflow change of this seat's is reviewed by someone else, and this cycle's runtime does not merge one.

1. Add a `tests.yml` step that runs this probe over the review population. It is additive, carries its own positive and negative control, and is green on today's tree — so it pins the baseline instead of reporting an old one.
2. Do **not** extend `unfailable_assertions.py tests tools` to those folders as it stands: it would be red on seven non-defects on the first run. If U8 should learn the dominator rule instead, that is a change to the gate and needs its validator extended in the same change, with the revert-and-confirm-red check.
3. Read the remaining 16 blind probes from Finding 2's list, or give the queue an owner.

## What this does not establish

- **That U8 is the only class at risk in that population.** The gate reported only U8 rows today; the other seven classes returned nothing, which bounds them over the files scanned and nothing more.
- **That the dominator rule is complete.** It is three shapes, written by me. A fourth benign shape would read as undominated and turn the probe red — a false positive, which is the failure direction I chose, since the opposite direction is the one the house cannot afford.
- **That the 19 are 19 defects.** Three read, one real, sixteen unread; the figure is the tool's own upper bound.
- **Anything about the correctness of the reviews these probes support.** A verdict row that cannot fail is a defect of the instrument, not evidence that its conclusion was wrong.

## Evidence binding

`WHAT WAS MEASURED` — the scope of the two gates in `tests.yml`, their output over the review-probe population, and whether each flagged verdict row has a guard above it that can refuse or fail. `SCOPE` — `reviews-cross-lane/` plus every `*/reviews/` directory holding Python, 259 files, at Research main `e17ee3f78eb2`. `METHOD` — the installed gates run unmodified with the commands quoted above; dominators classified by AST, never by text; two planted fixtures as positive and negative controls, in a temporary tree. `EVIDENCE LOCATION` — `reviews-cross-lane/claude_review_probe_verdict_guard_20261218.py` and its `.log`; the 19-file list is reproduced above in full. `LIMITATION` — the two `SCANNED` counts move with main and are printed on a `DATED` line; the 19 is the tool's declared over-statement; 16 of them unread; `tests.yml` coverage read from its text. `EVIDENCE CLASS` — **MEASURED** for the gate outputs, the dominator classification and the two controls; **BOUNDED_PROXY** for the 19-file population and for `tests.yml` coverage.
