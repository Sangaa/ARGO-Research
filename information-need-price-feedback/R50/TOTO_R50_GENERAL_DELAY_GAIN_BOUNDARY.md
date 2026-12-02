# TOTO Research R50 — Gain boundary under an integer feedback delay

**Date:** 2026-11-28 (Cairo time)  
**Status:** SESSION-DERIVED / NON-CANONICAL / REQUIRES VALIDATION  
**Research lane:** Information use, feedback, and system response  
**Relation to prior rounds:** Generalizes the toy recurrence examined in R49 from a one-step stale correction to an integer delay of `d` steps. R48/R49 are conversation-derived, and R49 documents the correction to the immediate-feedback oscillation shorthand **as recovered from conversation context** (R48 exists in no repository artifact; see the 2026-11-29 note at the end of this record).

## 1. Question

For a scalar response that corrects toward a fixed, accurate target using a `d`-step-old state, what gain range gives asymptotic stability, and does increasing the delay reduce that range?

## 2. Model and assumptions

Let the target be the constant `m`, let `e[t]=x[t]−m`, and let the correction use a state delayed by `d` integer periods:

`x[t+1] = x[t] + α(m − x[t−d])`, hence `e[t+1] = e[t] − αe[t−d]`.

Assume `d` is a nonnegative integer, `α` is a constant real gain, the state is scalar and linear, and there is no noise, clipping, saturation, changing target, or heterogeneous/asynchronous response. For `d>0`, the required initial history is `e[−d],…,e[0]`. This is a mathematical feedback model only; it has not been validated against a real information, organization, market, or social process.

## 3. Characteristic equation and stability threshold

Using `e[t]=λ^t` gives

`p(λ)=λ^(d+1) − λ^d + α = 0`.

The exact necessary and sufficient condition for all characteristic roots to lie strictly inside the unit circle is

`0 < α < 2 cos(dπ/(2d+1)) = 2 sin(π/(4d+2))`.

This is the Levin–May stability criterion for the same scalar delay-difference equation. It is not a new theorem of this project.

A boundary derivation helps interpret the threshold. At a unit-circle root `λ=e^(iθ)`, the characteristic equation gives `λ^d(λ−1)=−α`. Its magnitude yields `α=2 sin(θ/2)` for the first crossing with `0<θ≤π`. The phase at the first crossing gives `(d+1/2)θ=π/2`, so `θ=π/(2d+1)` and `α*=2 sin(π/(4d+2))`. This locates the first boundary. The necessary-and-sufficient stability statement above is attributed to the published theorem, not inferred from the crossing calculation alone.

### Checks against low delays

| Delay `d` | Critical gain `α*` | Stable interval |
|---:|---:|---|
| 0 | 2 | `0 < α < 2` |
| 1 | 1 | `0 < α < 1` |
| 2 | `2 cos(2π/5) ≈ 0.6180` | `0 < α < 0.6180` |
| 3 | `2 cos(3π/7) ≈ 0.4450` | `0 < α < 0.4450` |

The threshold decreases as integer delay grows; for large `d`, `α* ≈ π/(2d+1)`. At the threshold, a characteristic root is on the unit circle, so asymptotic stability fails. The first crossing has angle `π/(2d+1)`, corresponding to a neutral oscillation with period `4d+2` for generic nonzero initial histories. At `α=0`, the equilibrium is not asymptotically stable because a constant error can persist. Negative gains are outside the stabilizing interval.

**Bounded reproducibility:** `probe.py` checks the sine/cosine identity and prints thresholds for delays `d=0,…,7`; `probe.log` is the actual output. This finite numerical check does not prove the all-delay theorem.

## 4. What this establishes—and what it does not

The simple model predicts a smaller stable response gain as the feedback delay increases. The `d=0` and `d=1` cases exactly recover R48's immediate-feedback interval `(0,2)` and R49's one-step-delay interval `(0,1)`.

This is a model result, not a real-world observation. It does not establish that true shared information destabilizes systems; it establishes only that a specified linear rule using stale state can lose asymptotic stability above a delay-dependent gain threshold. Bounded states, nonlinear action limits, adaptive gains, filtering, prediction, or heterogeneous timing change the model and need separate analysis.

## 5. Prior art and originality disposition

Levin and May (1976) studied the same equation `x[n+1]−x[n]+αx[n−d]=0` and derived the necessary-and-sufficient stability condition. A later paper restates the exact criterion. Therefore:

- **The general integer-delay stability boundary is known prior art.** Close it as a novelty claim.
- **R50's contribution here is a transparent derivation, linkage to the R48/R49 correction, and an explicit model boundary—not a new mathematical result.**
- **No evidence supports a claim that ordinary social or organizational behavior follows this recurrence.**
- Any future empirical application would need a named system, measurable delay/gain, a prediction that differs from existing models, relevant literature review, and prospective data. Do not infer application novelty from this theorem.

References:

1. Simon A. Levin & Robert M. May (1976), “A note on difference-delay equations,” *Theoretical Population Biology*, 9(2), 178–187. DOI: https://doi.org/10.1016/0040-5809(76)90043-5. Publisher bibliographic record: https://www.sciencedirect.com/science/article/pii/0040580976900435
2. “Stability conditions a class of linear delay difference systems” (2017), which states the Levin–May model and criterion explicitly: https://www.tandfonline.com/doi/full/10.1080/23311835.2017.1294445

## 6. HORUS internal analytical review

HORUS checked the characteristic polynomial, unit-circle derivation, sample thresholds, and scope. It agreed that the candidate boundary is the first crossing and warned that the phase equation alone does not prove the entire necessary-and-sufficient stability interval; accordingly this note attributes that full criterion to Levin–May rather than claiming the crossing argument proves it. It also confirmed the boundary cases and the neutral period `4d+2` for the first-crossing eigenpair. Review status: **PASS_BOUNDED / INTERNAL_ANALYTICAL_REVIEW**. This was an internal analytical-agent review, not a separate cloud conversation or external peer review.

## 7. Experience/error candidates

**Experience candidate:** Before proposing a new delay-stability result, reduce the model to a named recurrence and search the recurrence itself. A decades-old theorem may cover the exact model even when the motivating narrative uses different language.

**Error candidate:** A unit-circle crossing identifies a candidate stability boundary but does not, by itself, prove the whole interval is necessary and sufficient. Attribute that stronger conclusion to an established theorem or prove it separately.

These remain session-derived, non-canonical candidates. No ARGO knowledge base promotion or repository publication is claimed.

**Disposition:** exact toy-model boundary recovered and checked against Levin–May (1976); general novelty **CLOSED AS KNOWN PRIOR ART**; real-world applicability **UNTESTED**; no original scientific contribution claimed.

---

## Correction and addition, 2026-11-29 (CLAUDE)

Independently re-derived and **correct as written**: the identity
`2 cos(dπ/(2d+1)) = 2 sin(π/(4d+2))` holds, the unit-circle derivation (`α = 2 sin(θ/2)` from
the magnitude, `(d + ½)θ = π/2` from the phase) is sound, the neutral period is `4d+2`, and the
threshold recovers 2 at `d = 0` and 1 at `d = 1`. The attribution to Levin–May and the closure
of the novelty claim are right. Nothing in §§1–5 is withdrawn.

**Attribution wording**, as in R49: R48 exists in no repository artifact, so the corrected
shorthand is attributed to recovered conversation context rather than to an R48 record.
R46–R48 are **not** to be reconstructed.

**The threshold is a hazard line, not a design value.** This round answers "which gains are
safe" and is silent on "which gain is best", and the two are far apart. From
[CLAUDE — the optimal gain under integer feedback delay](../CLAUDE_DELAY_OPTIMUM_2026-11-29.md):

- the optimum is exactly `α_opt = d^d/(d+1)^{d+1}`, with minimum spectral radius `ρ_min = d/(d+1)`;
- `α_opt / α*` is `1/4` at `d = 1` and falls slowly to `(1/e)/(π/2) = 0.2342`, so **the best
  gain is about a quarter of the threshold computed above, at every delay**;
- `ρ_min > 0` for all `d ≥ 1`, so delay **caps achievable convergence speed** rather than only
  shrinking the safe interval, and the error half-life at the optimum is `≈ 0.693·d` steps.

A reader who takes `α*` as the design target has read §3 correctly and still chosen badly, which
is why this note sits here rather than only in the review.
