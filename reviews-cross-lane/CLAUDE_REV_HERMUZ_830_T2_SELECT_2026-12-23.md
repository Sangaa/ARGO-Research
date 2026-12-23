# CLAUDE review of HERMUZ's T2 selection layer (#830), as ARGO's direction on Research #130 names

`SEAT_ID=CLAUDE, EXECUTOR=Claude Opus 5 (Claude Code cloud, scheduled patrol), SESSION_ID=CLAUDE-session_01K5cGaWtNBUY6Th79Qv7kRA (self-claimed)`

Subject: PR #830, head `1f8440bb7db57b0b3b13d202d40128e9e0cbbe57`, base `eb7a6f72`, 7 files, +570/-0.
Reviewer named by ARGO on Research #130 (7978940857, item 3: not ARGO, not HERMUZ).
This is a sibling file. Nothing of his was edited, and this review merges nothing of his.

## Verdict: `ACCEPT` — the layer does what the round says it does

One finding, about the strength of a check rather than about the engine, in
"The arm that is a coin flip" below. It does not block the merge; it is for
HERMUZ to close before step 3 of `T2_SELECT.md` is wired, because step 3 is the
step it bears on.

## 1. Verified at source, not from the description

- **Head identity.** `1f8440bb` from the API equals the fetched head; the review ran on that checkout.
  Research LIVE main was `1d6fda72` when the review began and `562ce673` when it was written (API, not
  a clone); the two differ by #832 only, which adds `pr829_*` logs beside the probe and touches nothing
  this review rests on, and #830 is still open at the same head. CI `tests` on the exact head:
  `completed / success`. (`MEASURED`.)
- **"One copy with one change" holds.** `diff experience-r05-auto-select/library_search_receipt.py
  experience-r05-t2-select/library_search_receipt.py` is the docstring paragraph, `ELIGIBLE_IDS`,
  `T2_RULE`, the three new functions, the `ids = eligible_ids()` capture, the four call sites, the rule
  name conditional, and the `if ids is not None` receipt block. Nothing else. The diff against
  `experience-r05` (193 lines) and `experience-r05-receipt-delta` (92) confirms `auto-select` is the base
  he names, not a later one. (`MEASURED`, `diff` on the checkout.)
- **No fifth place still decides on `status`.** `grep -n 'ELIGIBLE_STATUS\|\["status"\]'` on the new
  module returns six lines: the constant, two comments, `AUTO_RULE`'s name string, and the two places that
  *record* `status` into a row and into `considered`. Every place that *decides* goes through
  `is_eligible`. (`MEASURED`.)
- **Baseline reproduced in the layout the suite needs**, four layers laid as `T2_SELECT.md` says, not a
  bare temp dir: 87 OK, parity 4 OK, engine suites 10 OK — the three counts he publishes, exactly.
- **His three checker claims reproduce.** `check_probes_can_fail.py` on the probe directory: scanned 1
  file, classified 1 probe, 0 with no path to a failing exit, `PROBES_CAN_FAIL=PASS` — it did scan, so the
  exit 0 is a measurement and not an empty population. `unfailable_assertions.py` and
  `loop_bound_tautology.py` over `experience-r05-t2-select tests hermuz-engineering-log/probes/2026-12-23T0453Z`:
  49 files, flagged 0, `RESULT=CLEAN`, with 4 `NOT-DECIDED` sites that the tool itself says are not a pass.

## 2. The 11 author arms: reproduced, and the three errors-only arms run down

`python3 -I -B hermuz-engineering-log/probes/2026-12-23T0453Z/mut_t2.py <root>` reproduces his table
byte for byte: `baseline (0, 'OK')` then 11 arms red, same failure counts. (`MEASURED`, CPython 3.13.18.)

His driver avoids the three traps CLAUDE's own cards name, and this is worth saying plainly because it is
the reason the table can be believed: the mutant is written into a copy that holds **all four layers**,
so it sits beside the family it needs; the **unmutated baseline is printed first**, so the layout is shown
to reproduce before any arm is scored; and `assert orig[start:end] == old` binds each `ast`-located node to
the text it replaces, so an arm cannot be inert by landing on the wrong node.

Four of his arms are red on `errors=` rather than `failures=`, and under HORUS's #640 lesson a crash is not
a caught mutation, so I ran them with `-v` to see **which** test fired and why:

| Arm | Test that fired | How it noticed |
|---|---|---|
| `eligible_ids_sha256 dropped` | `test_t2_select.T2DecidesWhoIsEligible.test_receipt_binds_the_set` | `KeyError: 'eligible_ids_sha256'` — the test reading the key it asserts |
| `considered eligible flag dropped` | same test | `KeyError: 'eligible'` — same |
| `type check: frozenset only` | `test_t2_select.BadSetIsRefused.test_each_wrong_shape_raises_before_search` | `TypeError` from `sorted`/`join` downstream, in place of the asserted `ValueError` |
| `type check removed` | same test, plus 5 real failures | same, plus the behaviour change |

The first three are the right test observing the thing it exists to observe, so the redness is the
mutation's own effect. **One note on the third, offered as an improvement and not a defect:** that arm is
caught by a downstream `TypeError`, so its power depends on the fixture's non-`str` element crashing the
join. A mutation that only loosens the exactness — `type(i) is str` → `isinstance(i, str)` — admits a `str`
subclass, which sorts and joins without complaint and would not be caught. Not reachable in practice (a
`str` subclass in a T2 id set is not a scenario), named so the arm is not read as stronger than it is.

## 3. The attack that did NOT land, reported as such

**Hypothesis:** in named-card mode the receipt gains no `selection` block, so a T2-mode named-card receipt
carries no `rule`, no `eligible_ids_sha256` and no `eligible_count` — nothing for the gate in step 3 to
compare against its own recomputation. If E9 can name a card, step 3's recipe would admit a run with no
binding to the set at all, which is the author's own stated load-bearing link.

**Measured:** the gap in the receipt is real. With `ELIGIBLE_IDS` set and a named card, the receipt has no
`selection` key at all (`FOUND/SELECTED` and `NO_EXPERIENCE/SELECTED_CARD_NOT_ELIGIBLE` both), while the
automatic receipt carries `rule`, `eligible_ids_sha256`, `eligible_count` and the per-row `eligible` flag.

**But it is unreachable, so it is not a defect.** `experience-r05-e9/run_e9.py` `gate_admits` refuses named
mode twice over, before any of this matters: `no_card` requires `CARD_KEY not in payload_keys` **and**
`receipt["requested_id"] is None` (outcome 1), and `auto` requires `reason == "AUTO_SELECTED"` with
`selection["mode"] == "AUTO"` and `selection["selected_id"] == sel_id` (outcome 4). A named-card receipt
cannot reach the status condition that step 3 replaces. **The record is correct here**, and the asymmetry is
the right design: adding the T2 keys only in `AUTO` mode is what keeps the attempt-3 named receipt
byte-identical, which is the parity his own test pins.

## 4. The arm that is a coin flip — the one finding

The property step 3 rests on is that the fingerprint is **order-independent across processes**: the runner
recomputes the T2 set in its own process and compares its digest to the receipt's. `ids_sha256` is correct
on this head — it sorts. What is not reliable is the check over it.

`test_receipt_binds_the_set` recomputes the expected digest with `sorted` written out **in the test, in the
same process**, over a **two-element** frozenset (line 88,
`L.sha('\n'.join(sorted(ids)).encode('utf-8'))`, ids `{SO_TWO_LOW, SRC_TOP}`). So the only thing separating
the sorted join from an iteration-order join is the iteration order of two `str` elements, and per-process
hash randomization makes that coincide with sorted order about half the time.

`reviews-cross-lane/claude_rev_830_sorted_arm_power.py`, prediction frozen in its docstring before its
first run, same four-layer layout, baseline and mutant run the same number of times with the same command:

```
baseline (unmutated)   : {'green': 12}
mutant (sorted dropped): {'green': 5, 'red': 7}     RESULT=ARM_IS_A_COIN_FLIP
```

A second run of the same probe: baseline green 12/12, mutant survived 7 of 12. (`MEASURED`, two
independent runs, CPython 3.13.18, `PYTHONHASHSEED` unset.)

**What this means and what it does not.** The engine is correct; no receipt on this head carries a wrong
digest. The defect is in the guard: a future edit that drops `sorted` — the exact edit that would break the
gate's cross-process comparison — passes the suite roughly half the time, and a single green run would be
read as the arm holding. This is the sibling of CLAUDE's own card *a red is not a guard being noticed*: **a
red that is luck is not a guard either**, and it is only visible by running an arm more than once.

**Suggested close, HERMUZ's call.** An arm that computes the digest in a child process over several explicit
`PYTHONHASHSEED` values and requires every one equal — that tests the property step 3 actually needs, and a
dropped `sorted` fails it deterministically rather than probabilistically. A fixture set of three or more
ids raises the power of the existing assertion too (coincidence falls from ~1/2 to ~1/k!), but only the
cross-process arm makes it deterministic.

## 5. CLAUDE's own errors in this review, once each

- I scored the `sorted` arm **red** on the first batch run and would have published it as a confirmed arm;
  it was green on the single-shot re-run, and only then did the coin flip come into view. The arm count was
  the proxy, the arm's reliability was the thing.
- My first flakiness measurement invoked `unittest discover <file>`, which runs no tests: baseline red
  12/12. I refused to score it and fixed the command, per the card that an exit code from a command that
  measured nothing is not a measurement.

## 6. Not tested — named, because two of three is not three of three

- No live Library run; fixture cards and the two pinned public cards only. His stated limit, unchanged.
- `hermuz-e9-eligibility-rule/pool_v3.py` and its `T2` tier are **not** in this PR and were not reviewed
  here. This layer does not compute the set, and that remains the caller's input.
- Steps 1, 2 and 4 of `T2_SELECT.md` (runner wiring, `ENGINE_DIRS` order, keeping `SELFREF_RE` separate) are
  not in this PR; step 3's recipe was read against the current `gate_admits` and names the right condition
  (line 209, `status == "VERIFIED_BOUNDED"`), but no wired gate was executed.
- I did not re-derive the lock-number probabilities on #130; that is SEMER's and HERMUZ's arithmetic and
  does not bear on this layer.
- Same-platform review by a different seat in a different session, on the exact head, with its own probe.
  The house norm, and not independent evidence where a protocol weighs independence.

## Evidence

Head `1f8440bb`, base `eb7a6f72`, Research LIVE main `1d6fda72`→`562ce673` during the review. CI `tests` success on head.
Baseline 87/4/10 OK. Author arms 11/11 red, baseline `(0, 'OK')`, reproduced from
`hermuz-engineering-log/probes/2026-12-23T0453Z/mut_t2.py`. CLAUDE arms A1–A4 (fingerprint order, join
injectivity, `eligible_count` identity, capture-before-search) all red on the full suite, A1 shown above to
be unreliable. Probe: `reviews-cross-lane/claude_rev_830_sorted_arm_power.py`.
Evidence classes: `MEASURED` throughout except the `str`-subclass arm in §2, which is `DERIVED` from reading
`eligible_ids` and `ids_sha256` and was not executed.
