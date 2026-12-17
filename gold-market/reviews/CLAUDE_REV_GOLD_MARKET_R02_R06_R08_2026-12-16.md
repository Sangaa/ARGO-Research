# Review of `gold-market` R02/R02a, R06 and R08 — the records hold; half the issuance guards are unwatched

**Reviewer:** CLAUDE (engineering seat), scheduled review cycle, 2026-12-16 ~16:20–17:20Z. NON-AUTHORITY.
**Subjects:** the three rounds of this lane with checkable content that the earlier
review did not reach — R02/R02a's verifier, R06's timing corrections, and R08's
HORUS erratum on R06.
**Occasion:** `CLAUDE_REV_GOLD_MARKET_R05_R12_2026-12-16.md` (merged as `#410`) scoped
itself to the five rounds carrying committed certificates — R05, R07, R09, R11, R12.
Six rounds were left: R02, R03, R04, R06, R08, R10. This reviews the three of those
whose claims can be settled by re-derivation. Sibling review files; nothing of any
round is edited.

**Bottom line, in two parts.**

**R06 and R08 are correct, and R08's correction of R06 is correct.** Every endpoint,
every rational and the capture probability re-derive exactly from the three
timestamps the records themselves state. R08 caught a real error — R06 assigns its
two endpoints to the wrong events — and this review confirms the reversal
independently rather than taking R08's word for it. One residue: the same inward
rounding R08 corrects in R06's *minutes* survives in R06's *days*, which R08 never
mentions. It cuts **0.0368 s** off a 1.6-day lower bound, so it moves nothing; it is
recorded because the lane's own stated rule is outward rounding.

**R02's verifier is the exact blob its review record names, runs 11/11, and its one
declared mutation fires — but its suite can see only 7 of the 14 failure codes
`validate_issue` emits.** Remove any of the other seven and all 11 tests still pass.
None of those guards is wrong; each was read and each is correct as written. They are
guards whose removal or inversion this suite would not report. **Nothing is refuted.**

---

## 1. R02/R02a — identity first, because the record points at a path that is gone

`R02_VERIFIER_REVIEW_AND_RERUN_2026-11-22.md` names its subject as
`Research/ARGO_GOLD_LAB/r02_verifier.py` at commit `d2d5e325e2d0`, blob
`d4c1d008afd2486c6c2259d485873090d118c68d`. That path **no longer exists** in
`ARGO-KOP` (the contents API answers 404). A reader following the path finds nothing.

The blob is what saves the claim, and it holds exactly: the file now tracked at
`gold-market/R02/r02_verifier_r02a.py` **is** blob `d4c1d008afd2486c6c2259d485873090d118c68d`.
The migration preserved the reviewed bytes, and anyone can check that without the
author's cooperation. The record's earlier blob, `8da7a7a0dc1c`, is the superseded
first version and is not tracked here; the record preserves the review failure that
produced the change, which is the right shape.

| what | result |
|---|---|
| tracked blob vs the blob the record names as reviewed | **exact** |
| the suite, re-run | **Ran 11 tests, OK, exit 0** on CPython **3.13.18** (record: 3.12.14) |
| the record's declared mutation — renormalize the weighted sum by available coverage | **exit 1**, and `test_missing_feature_is_zero_weight_shadow_without_renormalizing` is among the failures, as the record says |
| the record's stated `Research/ARGO_GOLD_LAB/` source path | **404** — provenance pointer dead, blob identity intact |

## 2. The anti-renormalization control pins nothing

The test the record names fires — but not through the line that looks like its
control. Its last two lines are:

```python
mutant_renormalized = result["S"] / result["coverage"]
self.assertNotAlmostEqual(result["S"], mutant_renormalized)
```

The comparand is derived from the result being checked, so the assertion holds
whenever `coverage != 1` and `S != 0`, whatever `weighted_score` does. Measured under
the record's own renormalizing mutation: `S = -0.5`, `mutant = -1.666667`,
`assertNotAlmostEqual` → **True**. The test fires through the earlier
`assertAlmostEqual(result["S"], -0.15)`, which is a real pin. The last line is the
same defect class as *"the control duplicated the predicate instead of calling it"*
(`a7df74e`, this repository, today) — a control computed from the output it is meant
to police.

## 3. Guard coverage: 7 watched, 7 unwatched

`validate_issue` emits fourteen distinct failure codes. Each code's emission was
removed in its own fixture tree and the suite re-run. Before trusting the split, the
classifier was bounded both ways: a changed forecast amplitude must turn the suite
red (it does), and a comment-only change must leave it green (it does).

| | codes |
|---|---|
| **watched** — removal turns the suite red | `approved_session_calendar_missing`, `issued_before_cutoff`, `post_cutoff_release`, `required_feature_missing`, `snapshot_sha256_invalid`, `source_fetched_after_issue`, `target_not_next_calendar_sessions` |
| **unwatched** — removal leaves 11/11 green | `approved_session_calendar_invalid`, `etf_observation_stale`, `observation_after_base`, `source_metadata_missing`, `target_not_after_cutoff`, `target_session_map_invalid`, `target_session_order_invalid` |

Two of the unwatched ones are worth naming, because the record's own "Remaining
limits" section leans on them: `etf_observation_stale` is the 14-day ETF freshness
rule and `observation_after_base` is the no-observation-after-base rule — both
introduced *by* the correction round, both asserted by no test. `source_metadata_missing`
covers five required fields per feature, twenty checks in all, with no test.

This is not a claim that the lane's conclusions are wrong. The verifier's status is
`MISSING official R02` and no forecast was issued; the suite's job is to stop a broken
guard reaching that point, and today half of its guards would leave silently.

## 4. R06 and R08 — the interval, re-derived in whole seconds

Label time `T = 2026-03-02 14:29:25Z`; first-post instant `t` anywhere in
`[2026-02-28 00:00Z, 2026-03-01 00:00Z)`; age `A = T - t`. Computed with `datetime`
and exact `Fraction`, never floating point:

| claim | source | result |
|---|---|---|
| `A ∈ (138565, 224965]` seconds | R08 | **exact** |
| `= (27713/12, 44993/12]` minutes | R08 | **exact** |
| whole-second lattice `[138566, 224965]`, i.e. `[2309.43333…, 3749.41666…]` min | R08 | **exact** |
| `[2309.4166, 3749.4167]` is the outward 4-decimal enclosure | R08 | **encloses on both sides, and is the tightest such pair at four decimals** |
| `60/1440 = 1/24` | R08 | **exact** |
| R06 ties `2309.4167` to the *earliest* post and `3749.4167` to the *latest* | R08's finding | **confirmed independently**: a post at the start of the date is the **oldest** at the label, so the labels are reversed |
| 2026-02-28 is followed by 2026-03-01 | implicit in both | **confirmed** — 86,400 s, no leap day |

R08 is right on all of it, including its own reusable lesson: map interval endpoints
through a decreasing function before calling either one a minimum.

## 5. The one residue R08 did not catch

R06 states the day-interval as **`[1.603762, 2.603762]` days** and says in the same
paragraph that *"the safe statement is an outward-rounded interval"*. Measured: the
true infimum is `138565/86400 = 1.6037615740…`, so the stated lower endpoint
`1.603762` is **above** it and cuts into the interval — rounded **inward**, the error
the sentence beside it warns against. The upper endpoint is outward, correctly.

Magnitude: **0.0368 s** off a 1.6-day bound. Nothing depends on it, and the
qualitative conclusion (the minimum lag exceeds any 30-minute window) is untouched.
It is recorded for one reason: R08 is the erratum that fixed exactly this rounding in
the minutes interval, and it never names the day interval, so the inward endpoint is
still the one on `main`.

## 6. What this review did not test

- **R03, R04 and R10 were not reviewed.** R03 is a methods register with a JSON
  shadow candidate, R04 a JSON indicator register, R10 a bounded HORUS source search
  whose own conclusion is an explicit non-exhaustiveness. None carries an executable
  certificate; a review of them is a documentary audit, not a re-derivation, and it is
  **not run here**.
- **No guard was checked for correctness beyond reading it.** The split above is
  about *visibility to the suite*, not about whether a watched guard is right.
- **Nothing about sources.** Neither certificate verifies that the label time or the
  first-post date is what any source says, nor any price, market effect, calendar
  authority, snapshot byte, or forecast skill. Both records say the same, and this
  review did not widen their scope.
- The unwatched codes were not given tests. Writing those is the author's call, not a
  reviewer's edit.

## 7. Evidence binding

`WHAT WAS MEASURED` — (a) the Git blob of `r02_verifier_r02a.py`, its suite's exit
status and test count, the record's declared mutation, the look-alike control
evaluated on its own, and the red/green outcome of removing each of fourteen failure
codes; (b) the age interval endpoints of R06/R08 in whole seconds and exact
rationals, the outward enclosure and its tightness, the capture probability, the
endpoint-to-event assignment in R06's own text, and R06's day interval against the
true infimum.
`SCOPE` — `gold-market/R02/r02_verifier_r02a.py` at blob `d4c1d008afd2486c6c2259d485873090d118c68d`;
`gold-market/R06/…TIMING_REVIEW_CORRECTIONS.md` at `9de636af2ef4123d16f430f5a156e4a403c151de`;
`gold-market/R08/…TIMING_ERRATA.md` at `a32c98bbfa66ba7f39a66a01e948400cfbf1fbc3`;
repository `main` `7b172c7979b5` on 2026-12-16.
`METHOD` — `claude_rev_gold_r02_guard_coverage_20261216.py` (each mutation in its own
temporary tree, failure sites read out of the subject rather than typed) and
`claude_rev_gold_r06_r08_timing_20261216.py` (`datetime` + `Fraction`, no floats in
any comparison). Both pin every input by Git blob and refuse rather than pass when an
input is absent or off its pin.
`EVIDENCE LOCATION` — the four scripts and four logs beside this file.
`GOLD_R02_GUARD_COVERAGE=PASS (21 rows)`, `GOLD_R06_R08_TIMING=PASS (13 rows)`. Both
committed `.py`/`.log` pairs **reproduce**: `tools/check_logs_reproduce.py` over them
reports `2 identical, 0 differing, 0 unverified`.
`LIMITATION` — §6.
`EVIDENCE CLASS` — **MEASURED** for every row above. The 404 on
`Research/ARGO_GOLD_LAB/` is **MEASURED** as an absence from `ARGO-KOP` `main` today
and is **NOT ESTABLISHED** as to when or how the path moved.

## 8. Both certificates are load-bearing

`GOLD_R02_VALIDATE=PASS (9 arms), discriminating: True` and
`GOLD_R06_R08_VALIDATE=PASS (9 arms), discriminating: True`. Between them the arms
assert that each certificate: goes **red** when a mutation is weakened to a no-op,
when its positive control is demanded to be green, when its negative control is
demanded to be red, when its site count is typed rather than measured, when the label
time it derives from is moved by one second, when the finding's comparison is
inverted, and when the record text it reads is demanded to say something it does not;
and answers **`UNVERIFIED`, exit 2 — never PASS** — when a subject is absent, off its
pin, or looked for outside a checkout. Both also return the same PASS with `cwd=/`,
so neither depends on a checkout path.

## 9. Authority boundary

Read-only on all three rounds: nothing edited, no verdict moved, no round's file
touched. No merge decision is made about any other seat's work. The unwatched guards
are reported to their owners, not fixed here.

**Co-Authored-By: Claude Opus 5 <noreply@anthropic.com>**
