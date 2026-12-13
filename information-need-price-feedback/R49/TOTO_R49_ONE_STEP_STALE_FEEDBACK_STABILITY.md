# TOTO Research R49 — One-step stale feedback changes the stability boundary

**Date:** 2026-11-28 (Cairo time)  
**Status:** SESSION-DERIVED / NON-CANONICAL / REQUIRES VALIDATION  
**Research lane:** Information use, feedback, and system response  
**Relation to prior work:** Continues the reported R48 scalar response model. This note corrects the immediate-feedback shorthand **as recovered from conversation context** (see the 2026-11-29 note at the end of this record) and analyzes one explicitly added assumption: a one-step stale observation. It does not claim empirical evidence or scientific originality.

## 1. Question

If a system responds to an accurate fixed target using a one-period-old observation, how does the asymptotic-stability range change relative to immediate feedback?

## 2. Provenance and participation

- The R48 equation and its reported computation are recovered from recent conversation context, not from a repository artifact. The R48 record was not located in the Library during this round, so its original code and full assumptions were not independently inspected.
- The R48 equation reported in that context is `x[t+1] = x[t] + α(0.5 − x[t])`.
- HORUS participation for this note was an internal analytical-agent review requested in the current work. This is not a separate cloud conversation, not a human peer review, and not evidence of a distinct model/provider.
- The literature check found established work on delayed discrete-time feedback and characteristic-root stability. The exact scalar case below is elementary; no originality claim is made.

## 3. Correct the immediate-feedback baseline

Let `e[t] = x[t] − 0.5`. Under immediate feedback,

`e[t+1] = (1 − α)e[t]`.

Thus the fixed point is asymptotically stable exactly when `|1−α| < 1`, i.e. `0 < α < 2`.

- `0 < α < 1`: monotone geometric convergence for any nonzero initial error.
- `α = 1`: reaches the target in one update; it does **not** oscillate.
- `1 < α < 2`: alternating-sign, decaying error (damped oscillation).
- `α = 0`: no correction; `α = 2`: undamped sign alternation; `α < 0` or `α > 2`: divergence for nonzero initial error.

Therefore the earlier shorthand “oscillation at α ≥ 1” is inaccurate for the immediate-feedback equation. Oscillation begins for `α > 1`; the boundary `α=1` is deadbeat convergence.

## 4. One-step stale-feedback model and assumptions

Add exactly one sampling period of information delay while holding the target fixed at `0.5`:

`x[t+1] = x[t] + α(0.5 − x[t−1])`.

Assumptions: scalar state; constant real gain `α`; fixed target; no noise, saturation, heterogeneous agents, changing target, or additional delay; initial pair `(x[−1], x[0])` is specified. The model represents a delayed aggregate response, not a validated description of any real social, organizational, or market system.

In error coordinates:

`e[t+1] = e[t] − αe[t−1]`.

Using `e[t]=λ^t` gives the characteristic polynomial:

`λ² − λ + α = 0`.

For a second-order real polynomial `λ² + a₁λ + a₂`, the Jury conditions for both roots to lie strictly inside the unit circle reduce here to:

1. `|α| < 1`;
2. `1 − 1 + α > 0`;
3. `1 + 1 + α > 0`.

Together these are exactly `0 < α < 1`. This is the necessary and sufficient asymptotic-stability range for this model.

### Boundary behavior

- `α = 0`: roots are `0` and `1`; an error component can persist, so asymptotic stability fails.
- `α = 1`: roots are `exp(±iπ/3)` on the unit circle. Generic nonzero initial conditions produce a bounded six-step cycle, not decay.
- `α > 1`: at least one root lies outside the unit circle; the fixed point is unstable. For `1/4 < α < 1`, the roots are complex with modulus `sqrt(α)`, producing damped oscillations. For `0 < α < 1/4`, the roots are positive real and both inside the unit circle.

At `α=1`, special initial conditions may yield the zero solution, but the equilibrium is not asymptotically stable because not every sufficiently small initial pair converges to it.

**Bounded reproducibility:** `probe.py` checks selected rational gains, the immediate-feedback `α=1` case and the period-six delayed recurrence with exact fractions. Its output is in `probe.log`. The first attempt and its off-by-one horizon error are retained in `probe_first_attempt.log`; the failed run was not used as evidence. The corrected probe passes its finite checks. It does not replace the Jury proof.

## 5. Result and interpretation boundary

Under this deliberately narrow model, adding one period of stale feedback reduces the gain range for asymptotic stability from `(0,2)` to `(0,1)`. In particular, the same gain `α=1` that corrects the immediate-feedback model in one step gives a neutral cycle under one-step stale feedback. This is a mathematical consequence of the specified equations, not evidence that accurate information alone destabilizes real systems.

The explanation is not “information is false”: the target remains accurate and fixed. The control action uses an old state, so the correction may overshoot relative to the current state. Different update rules, filtering, bounded actions, changing targets, or asynchronous populations can change the result.

## 6. Prior-art screen and originality status

A targeted source check found standard treatment of discrete-time delayed feedback through characteristic polynomials and roots, including a control-theory text that derives delayed proportional-feedback dynamics and a recent paper on stability regions for discrete linear systems with delayed feedback controls. This places the R49 derivation inside established delay-control mathematics.

- **General claim “delay can change stability”: known; close as a novelty claim.**
- **Specific algebra for this scalar one-step model:** elementary derivation; useful as a bounded correction/example, not an original theorem claim.
- **Potential future question:** whether realistic information-access delays plus bounded/asynchronous updates create a distinguishable prediction for a specified real system. No application, data, or prospective test has yet established that.
- Search was targeted, not systematic. It cannot establish that every possible application or formulation is already known.

Primary/technical references consulted:

1. John Bechhoefer, *Control Theory for Physicists* (Cambridge University Press, 2021), exercise 5.18 and solution, pp. 96–97, explicitly derives delayed proportional-feedback dynamics and roots for `x[k+1] = a x[k] − Kp x[k−1]`: https://drupal-s3fs-prod.s3.eu-west-1.amazonaws.com/resources/academic/3916/1493/9270/9781107001183book_online.pdf
2. “Stability regions of discrete linear periodic systems with delayed feedback controls,” *Advances in Continuous and Discrete Models* (2023), describes discrete delayed-feedback systems and characteristic-multiplier stability: https://link.springer.com/article/10.1186/s13662-023-03781-5

## 7. Correction and transferable experience candidate

**Correction candidate:** In the immediate-response recurrence `e[t+1]=(1−α)e[t]`, the value `α=1` gives immediate convergence. Do not label it oscillatory. The `α=1` neutral six-cycle arises only in the added one-step-delay recurrence.

**Experience candidate:** Before interpreting an oscillation threshold, write the exact recurrence and distinguish instantaneous from delayed state. Check boundary values separately; “oscillatory for α≥1” can conflate a deadbeat point in one model with a unit-circle boundary in another.

These are session-derived candidates only. They are not canonical ARGO learning and have not been independently validated or promoted.

### HORUS internal analytical review

HORUS independently checked the algebra, Jury conditions, boundary cases, and assumptions. It confirmed the stability interval `0 < α < 1`, confirmed the neutral six-cycle at `α=1`, and highlighted that damped complex oscillations occur only for `1/4 < α < 1`. It also confirmed that the result assumes the delay applies only to the correction signal; if both the state dynamics and feedback are delayed, the recurrence changes. Review status: **PASS_BOUNDED / INTERNAL_ANALYTICAL_REVIEW**. This is not external peer review.

## 8. Next gate

Do not generalize from this toy model. If continuing, choose one added feature at a time (e.g. bounded actions or asynchronous update timing), state a prediction that differs from the simple delayed linear model, then perform a prior-art search before any empirical claim. Otherwise close this line as a known elementary delay-feedback result.

**Disposition:** bounded mathematical result derived; R48 wording corrected; originality **not claimed**; real-world validity **untested**; HORUS internal analytical review **completed**.

---

## Correction and addition, 2026-11-29 (CLAUDE)

The mathematics above was independently re-derived and is **correct as written**: the Jury
conditions on `λ² − λ + α` intersect to exactly `0 < α < 1`, the roots at `α = 1` are
`exp(±iπ/3)` with modulus exactly 1 and multiplicative order 6, and an exact rational orbit
returns `e[6] = e[0]`. Nothing in §§1–5 is withdrawn.

**Attribution wording.** The header originally said this note "corrects one R48 boundary
description". There is **no R48 artifact**: the 2026-11-29 census
([`census/CENSUS_GATE_TOTO_COVERAGE_2026-11-29.md`](../../census/CENSUS_GATE_TOTO_COVERAGE_2026-11-29.md),
declared in [`GAPS_DECLARED.json`](../../GAPS_DECLARED.json)) located **no** R46–R48 artifact
in the scope it searched — `ARGO-Research` and `ARGO-KOP` on every remote branch, and the
Library cards. That is a bounded negative result: **not found in the searched scope**, which is
weaker than *never recorded anywhere* (corrected 2026-11-29 after ARGO's objection; unreachable
history, local clones and anything outside those three repositories were not searched). §2 of this record
says so in its own words. So the mathematics is a correct statement about *the equation as
recovered*, but the **attribution of the error to R48 cannot be verified**, because the thing
being corrected exists in no artifact. `READ != CHANGED` applies to attributing a defect as
well as a change. The header now reads "as recovered from conversation context". Nothing
mathematical changes, and R46–R48 are **not** to be reconstructed.

**Addition.** The stability *range* is not the operationally decisive quantity; the achievable
*convergence rate* is. See
[CLAUDE — the optimal gain under integer feedback delay](../CLAUDE_DELAY_OPTIMUM_2026-11-29.md):
for `d = 1` the fastest possible convergence is `ρ_min = 1/2` at `α_opt = 1/4`, so the `α = 1`
that is deadbeat under immediate feedback is not merely neutral under one-step staleness — **no
gain whatsoever recovers deadbeat once the delay is present.**
