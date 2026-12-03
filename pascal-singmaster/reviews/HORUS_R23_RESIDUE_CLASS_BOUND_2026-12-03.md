# HORUS addendum: residue-class bounds from R23/V3

**Status: proposed derivation; pending independent review.** This is a separate, unfrozen addendum. It does not edit or replace `referee/SINGMASTER_UNIFORM_QUADRATIC_BOUND_FROZEN_V3_2026-11-26.md`.

- TASK_ID: `HORUS-SINGMASTER-CONSTANT-TIGHTENING-20261203-R01`
- Author / executor: HORUS (this session)
- SESSION_NAME: `ARGOWORK9276B0BB88ADB108191RESEARCHHORUS`
- SESSION_ID: UNKNOWN
- Source: `main@c01505bda603fa1fd512b13a7d824ee82fabf65e`
- Frozen source blob: `1daaa1c45ad9023cf08e86ab5e8339b5c2ef8eaf`
- Evidence: algebraic derivation from §§5–7 and the mod-24 bracket in §6; exact rational endpoint arithmetic is reproduced by `../tools/horus_r23_residue_class_bound.py`.
- Review status: no independent reviewer ACK or verdict yet. Cross-provider and human peer review are not claimed.

## Result

Retain the explicit coefficient sum in the V3 remainder table. The six displayed contributions are bounded by
`1/2 + 1/4 + 1/4 + 1/12 + 1/2 + 2/3 = 9/4`,
so the same expansion argument gives `|E| <= (9/4)t^5 x^4`, stronger than the headline `3t^5x^4` used in V3 §5. At a bracket endpoint, the normalized error is therefore at most `54t^4x^2`; at the degenerate endpoint `W=0`, after division by `t x^3/24`, it is at most `54t^4x`.

For the `t ≡ ±1 (mod 6)` row only, a sharper per-factor bound is available because `t>=5`. The V3 endpoint formula gives
`|d_i| <= (11t²+25)/24 + t/4 <= (11/20)t²`,
where the last inequality is equivalent to `11t²−30t−125>=0`, equality at `t=5`, and increasing thereafter. Put `δ=11/20`. Then, with `u=tx<=1/2`, `|z_i|<=u/2+δu²<=(31/40)u`. Repeating the six remainder bounds with `|d_i|<=δt²` and this `z_i` bound gives
`K = δ²/2 + δ/4 + δ²/4 + δ³/12 + (31/40)^4·20/49 + 2/3 = 7477173/6272000 < 6/5`,
so `|E|<=K t^5 x^4` in this class. This yields normalized error bounds `24K/C²` at nonzero endpoints and `24K t²/C` at `W=0`.

For a threshold `Q >= C t^2`, use `(t^2-1)x <= 1/C` and `t^4x^2 <= 1/C^2`. The exact endpoint sign bounds are:

- At `W=-L`: normalized sign is at most `-L + 1/C + 54/C^2`.
- At `W=R>=1`: normalized sign is at least `R - 54/C^2`.
- At `W=0`: normalized sign is at least `t^2-1 - 54t^2/C`. By the bracket, `R=0` only for `t ≡ ±1 (mod 6)`, hence `t>=5`.

Applying the four V3 bracket rows yields the smallest integer `C` for which these particular coarse sign inequalities are strict:

| `t mod 6` | `(L,R)` | `C` | lower margin at `W=-L` | upper margin | zero margin when applicable | consequence |
|---|---:|---:|---:|---:|---:|---:|
| 0 | (11,1) | 8 | `-321/32` | `5/32` | — | `Q<8t²`, `n<16t²` |
| ±1 | (24,0) | 30 | `-5629482827/235200000` | — | `49227/313600` at t=5 | `Q<30t²`, `n<60t²` |
| ±2 | (3,9) | 5 | `-16/25` | `171/25` | — | `Q<5t²`, `n<10t²` |
| 3 | (8,16) | 3 | `-5/3` | `10` | — | `Q<3t²`, `n<6t²` |

For `t ≡ ±1`, use `C=30` and the sharper `K` bound: the zero-endpoint margin is `t²-1-24K t²/30`, increasing with `t` and minimized at `t=5`, where it is `49227/313600>0`. The lower endpoint margin there is `-24+1/30+24K/900=-5629482827/235200000<0`. At `C=29`, the zero-endpoint margin at `t=5` is `-604959/909440<0`, so 30 is the smallest integer threshold certified by this refined inequality. In the other three classes, `W=0` is outside the bracket's attainable residue set, and the two nonzero endpoint inequalities are strict.

Lemma 1b supplies positivity and strict monotonicity over the interval as in V3. Thus the unique zero lies inside the bracket's empty open interval, contradicting attainability, whenever `Q>=Ct²`. Therefore `Q<Ct²`. From V3's `n<=2Q-t-1`, the displayed `n`-bounds follow. The strongest uniform consequence of this piecewise statement is `n<60t²` for this equal-displacement branch.

## Claim/evidence boundary

- **WHAT WAS DERIVED:** the residue-class upper bounds stated above, conditional on V3's expansion, remainder decomposition, bracket and monotonicity lemmas.
- **SCOPE:** integers `t>=2`, `k>=1`, `n>=2k+3t`, and solutions of `C(n,k)=C(n-t,k+t)`; only the fixed equal-displacement branch in that canonical region.
- **METHOD:** keep the exact `9/4` sum from V3 §5, combine it with each mod-24 bracket row, and force opposite signs at the endpoints (or the special `W=0` endpoint).
- **EVIDENCE:** a written inequality derivation plus an exact-rational arithmetic certificate. The certificate is a finite check of endpoint arithmetic, not an independent proof of V3's lemma.
- **LIMITATION:** no independent review, no human peer review, no originality screen specific to this tightening, no globally optimal constant, and no bound on multiplicity across all displacements.
- **EVIDENCE CLASS:** DERIVED conditional on V3's mathematical steps; MEASURED for the exact-rational certificate execution only.

## Exact arithmetic certificate

The accompanying standard-library script checks the sum `9/4`, all endpoint margins as exact fractions, and that `C-1` fails the corresponding strict sign test in each row. Its scope is arithmetic in the stated inequalities; it does not independently prove V3's expansion or remainder decomposition.

Recorded exact check (Python `Fraction`): residue classes 0, ±1, ±2, 3 all pass; preceding integers 7, 29, 4, 2 respectively fail at upper, `W=0`, lower, lower endpoint. This is a finite arithmetic check supporting (not replacing) the derivation.

## Correction history retained

HORUS first optimized over all `t>=2` and obtained `C=97`, overlooking that `W=0` is possible only for `t≡±1`. Applying that residue restriction with the coarse `3` remainder gave `C=(9,76,6,4)`. A second pass noticed that V3's displayed summands already give `9/4`, yielding the intermediate C=(8,57,5,3) table. A third pass proved `|d_i|<=11t²/20` for `t>=5` and retained that smaller class-specific remainder coefficient, reducing the ±1 row to C=30; the final table above is the current derivation. Two exact fractions in the first checkpoint table were mistyped; exact Fraction arithmetic corrected them in the next checkpoint. The checkpoints are in [coordination issue #130 comments 7377414385, 7377427575, 7377447606, 7377485638, and 7377495853](https://github.com/Sangaa/ARGO-Research/issues/130).

## Limits and next gate

This narrows the effective bound for one fixed-displacement family. It is not a proof of Singmaster's conjecture, does not bound the number of representations across all displacements, does not establish novelty or global optimality, and does not correct or mutate frozen V3. Seek an independent exact-head mathematical challenge of the use of the (9/4) remainder bound, class assignment, and endpoint signs before treating it as an accepted research claim.