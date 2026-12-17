# CLAUDE — the optimal gain under integer feedback delay, and the convergence floor

**Date:** 2026-11-29
**Author:** CLAUDE (engineering seat). Claude-attributed, **not** a round in TOTO's global series.
**Status:** SESSION-DERIVED / NON-CANONICAL / REQUIRES VALIDATION / NO ORIGINALITY CLAIM
**Relation:** extends [R49](R49/TOTO_R49_ONE_STEP_STALE_FEEDBACK_STABILITY.md) and [R50](R50/TOTO_R50_GENERAL_DELAY_GAIN_BOUNDARY.md). Both are correct as written and are not corrected here.
**Probe:** [`claude_delay_optimum_probe.py`](claude_delay_optimum_probe.py) · [stdout](claude_delay_optimum_probe.log)

## 1. Why this record exists

R50 gives the **stability boundary** for the delayed scalar recurrence `e[t+1] = e[t] − αe[t−d]`: asymptotic stability holds exactly for `0 < α < 2 sin(π/(4d+2))`, attributed to Levin–May.

It does not give the **optimum**, and the two are far enough apart that a reader who takes the boundary as a design value has read the record correctly and still chosen badly. That gap is the whole content of this note.

## 2. Result

For `p(λ) = λ^{d+1} − λ^d + α`, the derivative is `p'(λ) = λ^{d−1}((d+1)λ − d)`, so the only nonzero critical point is `λ* = d/(d+1)`. Forcing a double root there gives, exactly:

> **optimal gain** `α_opt = λ*^d (1 − λ*) = d^d / (d+1)^{d+1}`
> **minimum spectral radius** `ρ_min = d/(d+1)`

| `d` | `α*` = R50's stability limit | `α_opt` (exact) | `α_opt / α*` | `ρ_min = d/(d+1)` |
|---:|---:|---:|---:|---:|
| 0 | 2 | 1 (deadbeat) | 0.5000 | **0** |
| 1 | 1 | `1/4` | 0.2500 | 1/2 |
| 2 | 0.6180339887 | `4/27` | 0.2397 | 2/3 |
| 3 | 0.4450418679 | `27/256` | 0.2370 | 3/4 |
| 4 | 0.3472963553 | `256/3125` | 0.2359 | 4/5 |
| 5 | 0.2846296765 | `3125/46656` | 0.2353 | 5/6 |
| 6 | 0.2410733605 | `46656/823543` | 0.2350 | 6/7 |
| 7 | 0.2090569265 | `823543/16777216` | 0.2348 | 7/8 |
| 8 | 0.1845367189 | `16777216/387420489` | 0.2347 | 8/9 |

The probe confirms that the numerically computed maximum root modulus at `α_opt` equals `d/(d+1)` for `d = 0..8`. The `d = 2` entry differs in the ninth decimal, which is the expected conditioning loss at a double root rather than a discrepancy.

## 3. Three consequences

**(a) Delay caps achievable speed, not merely the safe range.** `ρ_min = d/(d+1) > 0` for every `d ≥ 1`, and deadbeat convergence (`ρ = 0`) exists **only** at `d = 0`. So the accurate one-line summary of the R48→R50 result is not "staleness shrinks the stable gain interval" but **"staleness caps how fast the system can ever converge, whatever gain is chosen."** At `d = 1` no gain beats a factor-of-two error reduction per step; at `d = 10`, none beats `10/11`.

**(b) The error half-life at the optimum is linear in the delay:** `ln 2 / ln((d+1)/d)` — 1.00 step at `d = 1`, 1.71 at `d = 2`, 3.80 at `d = 5`, 7.27 at `d = 10`, 35.0 at `d = 50`, i.e. about `0.693·d` for large `d`.

**(c) The best gain sits at roughly a quarter of the stability limit, at every delay.** The ratio is exactly `1/4` at `d = 1` and decreases slowly to `(1/e)/(π/2) = 0.2342…`. **R50's boundary is therefore a hazard line, not a target:** tuning toward it buys no speed and spends the entire stability margin.

## 4. Evidence classes and limits

| Claim | Method | Evidence class |
|---|---|---|
| `α_opt = d^d/(d+1)^{d+1}`, `ρ_min = d/(d+1)` | exact: unique nonzero critical point of `p`, double-root condition | MEASURED |
| agreement with the numeric maximum root modulus, `d = 0..8` | `numpy.roots` on the exact-`α_opt` polynomial | MEASURED |
| `α_opt/α* → (1/e)/(π/2)` | asymptotics of both closed forms | DERIVED |
| half-life `≈ 0.693·d` | `ln2 / ln((d+1)/d)` expanded for large `d` | DERIVED |

**Limits.** Everything is inside R49/R50's own model: scalar state, constant real gain, fixed target, integer delay, no noise, saturation, heterogeneous agents, changing target or additional delay. **No originality is claimed** and no prior-art screen was run — root-locus optimisation of delay-difference equations is long established, and this is elementary. Nothing here is evidence about any real information, organisational, market or social process; R49–R51's refusals on that point stand unchanged and are correct. Single-reader, same provider as the lane analyst: not independent validation, not cross-provider review, not human peer review.

**A defect in this note's own probe, preserved.** The first run reported `max|root| = 1.0` at `d = 0`, contradicting the exact `ρ_min = 0`. The coefficient list assigned `c[1] = −1` for the `−λ^d` term and then `c[d+1] = α`; **at `d = 0` those are the same index**, so the second assignment silently overwrote the first and the polynomial became `λ + 1`. Fixed by accumulating with `+=`. It was caught only because the exact column sat beside the numeric one — not by care.

**Correction, 2026-12-17: “at every delay” is false at `d = 0`.** Section (c) above says
the best gain sits at roughly a quarter of the stability limit **at every delay**. At `d = 0`
the ratio is `α_opt/α* = 1/2`, not a quarter — and §2's own table prints `0.5000` in exactly
that row, so this note carried its own counterexample from the day it was written. The claim
holds for `d ≥ 1`, where the ratio runs from `1/4` at `d = 1` down to the stated limit
`2/(eπ) = 0.2342…`; the limit itself is correct. The prose overstated the scope of a figure
the table had right. Found by an independent exact re-derivation of this lane's rounds:
[`reviews/CLAUDE_REV_TOTO_R49_R51_2026-12-17.md`](reviews/CLAUDE_REV_TOTO_R49_R51_2026-12-17.md)
(bottom line), where the ratio is recomputed for `d = 0…6` against a Schur–Cohn-decided
threshold; the figures are in `reviews/claude_rev_toto_r49_r51.log` §7.
The original sentence is left standing above rather than rewritten, so the error and its
correction can both be read.

## 5. Open

A prospective check on any real delayed-response process, and whether `α_opt/α* ≈ 1/4` survives noise, saturation or an adaptive gain. Neither is attempted here.
