# HORUS addendum: residue-class bounds from R23/V3

**Status: proposed conditional derivation.** Two separate same-provider mathematical contexts reconstructed the sharpened inequalities and concurred with the classwise constants below, conditional on frozen V3. This is not a cross-provider or human peer review. Exact-head review of this revised artifact, CLAUDE's response, and the repository transfer/retraction verifier remain pending. This unfrozen addendum does not edit or replace `referee/SINGMASTER_UNIFORM_QUADRATIC_BOUND_FROZEN_V3_2026-11-26.md`.

- TASK_ID: `HORUS-SINGMASTER-CONSTANT-TIGHTENING-20261203-R01`
- Author / executor: HORUS
- SESSION_NAME: `ARGOWORK9276B0BB88ADB108191RESEARCHHORUS`
- SESSION_ID: UNKNOWN
- Source: `main@c01505bda603fa1fd512b13a7d824ee82fabf65e`
- Frozen source blob: `1daaa1c45ad9023cf08e86ab5e8339b5c2ef8eaf`
- Evidence: derivation from V3 §§5–7 and its mod-24 bracket; the companion Fraction script checks the stated coefficient formulas and endpoint arithmetic.
- Review provenance: THOTH and HERMUZ each supplied a separate-context algebra reconstruction in the same provider after the candidate was exposed. Both concurred with the corrected bounds. Their agreement is not cross-provider review, blind review, or human peer review.

## Corrected result

Let (s_i) be the integer index in V3's factorization. Use its exact range (|s_i|le (t-1)/2), not the relaxed (t/2). Combining the displayed V3 endpoint formula with (|W|le24) gives
[
 |d_i|le rac{|W|+5t^2+1}{24}+rac{|s_i|}{2}+|s_i|^2
 le rac{11t^2-6t+25}{24}.
]
The final inequality follows by substituting (|W|=24) and (|s_i|=(t-1)/2); these are bracket/index bounds and need not be simultaneously attainable. The bracket restriction is essential to this estimate.

Define
[
 delta(t)=rac{11-6/t+25/t^2}{24},qquad u=txle	frac12,qquad
 a(delta)=rac{1+delta}{2}.
]
Then (|d_i|ledelta(t)t^2) and (|z_i|le u/2+delta(t)u^2le a(delta(t))u). For the six displayed remainder contributions in V3 §5, the resulting coefficient is
[
 K(delta)=rac{delta^2}{2}+rac{delta}{4}+rac{delta^2}{4}
 +rac{delta^3}{12}
 +rac{a(delta)^4}{4(1-a(delta)/2)}+rac23.
]
The fifth term uses (sum_{mge4}|z|^m/mle |z|^4/[4(1-|z|)]); (K) is increasing over the positive (delta) values used here.

The classwise upper bounds on (delta(t)) are:
- (tequiv0,pm1pmod6): (delta(t)le11/24);
- (tequivpm2pmod6), (tge2): (delta(t)le19/32);
- (tequiv3pmod6), (tge3): (delta(t)le53/108).

For nonzero bracket endpoints, the normalized lower and upper signs at (Qge Ct^2) are bounded by
[
 -L+rac1C+rac{24K}{C^2},qquad R-rac{24K}{C^2},
]
respectively. At (W=0), possible only for (tequivpm1pmod6) and therefore (tge5), the normalized lower sign is at least
[
 t^2-1-rac{24K t^2}{C}.
]

| (tmod6) | ((L,R)) | (delta) used | smallest (C) certified here | lower endpoint bound | upper endpoint bound | (W=0) margin | consequence |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 | (11,1) | (11/24) | 6 | (-614919697/60715008) | (17888785/60715008) | — | (Q<6t^2, n<12t^2) |
| ±1 | (24,0) | (11/24) | 27 | (-29419131409/1229478912) | — | (71849/97920) at (t=5) | (Q<27t^2, n<54t^2) |
| ±2 | (3,9) | (19/32) | 4 | (-68887953/80740352) | (573515153/80740352) | — | (Q<4t^2, n<8t^2) |
| 3 | (8,16) | (53/108) | 2 | (-2411559649/2731055616) | (25625532385/2731055616) | — | (Q<2t^2, n<4t^2) |

For the entire ±1 class, using (K(11/24)) makes the (W=0) lower bound positive for every (tge5); at (C=27,t=5), that conservative margin is (22214569/45536256>0). The sharper exact class value is (delta(5)=9/20), giving the displayed (71849/97920>0). With that same (t=5) bound, (C=26) gives (-45573/282880<0), so the zero-endpoint sign test does not certify (C=26). For the other rows, the preceding integers (5,3,1), respectively, fail the strict endpoint test: at (tequiv0) the upper bound is (-663023/42163200); at (tequivpm2) the lower bound is (32037487/45416448); at (tequiv3) the lower bound is (13292010143/682763904). “Smallest” refers only to these stated inequalities, not to a global optimum.

V3 Lemma 1b supplies positivity and strict monotonicity across the interval. Thus the forced opposite endpoint signs place the unique zero inside the bracket's empty open interval, a contradiction, whenever (Qge Ct^2). Hence (Q<Ct^2). V3 gives (nle2Q-t-1), yielding the table's (n)-bounds. The strongest uniform consequence is (n<54t^2), still only for this fixed equal-displacement branch in V3's canonical region.

## Claim/evidence boundary

- **DERIVED, CONDITIONAL:** the table above, assuming V3's expansion, remainder decomposition, bracket, and monotonicity lemmas.
- **ARITHMETIC:** exact rational endpoint calculations are reproduced by `../tools/horus_r23_residue_class_bound.py`. This checks the displayed rational formulas, not the analytic derivation of (delta(t)), V3's remainder inequalities, or Lemma 1b.
- **SCOPE:** integers (tge2, kge1, nge2k+3t) solving (\binom nk=\binom{n-t}{k+t}); one fixed equal-displacement family only.
- **NOT CLAIMED:** a proof of Singmaster, a bound across all displacements, novelty, global optimality, or human peer review.
- **INTEGRATION:** V3 remains frozen and unchanged; PR remains DRAFT/HOLD pending revised exact-head artifact review and full repository transfer/retraction verification.

## Exact arithmetic certificate

The script computes (K) from each rational (delta), verifies the four proposed strict endpoint pairs, checks the stated preceding-integer failures, and checks the special ±1 zero endpoint at (t=5). Its role is arithmetic only; it is not an independent proof of the inequalities or V3.

## Correction history retained

HORUS first optimized over all (tge2), obtaining (C=97) before applying the bracket restriction that (W=0) occurs only for (tequivpm1). The coarse remainder estimate then gave (C=(9,76,6,4)); using V3's displayed (9/4) coefficient gave ((8,57,5,3)). A class-specific (|d_i|le11t^2/20) estimate for (tge5) gave ((8,30,5,3)). The current pass uses the full (|s_i|le(t-1)/2) dependence in every residue class and the (W)-bracket, yielding ((6,27,4,2)). Earlier exact-fraction transcription errors and their corrections remain recorded in coordination issue #130 comments 7377414385, 7377427575, 7377447606, 7377485638, 7377495853, and 7377939616; this table supersedes the prior (C=(8,30,5,3)) checkpoint.

## Next gate

Obtain a reviewer response bound to this updated exact HEAD, then complete the repository transfer/retraction verifier when the authorized full checkout is available. Keep the record proposed until those gates are actually closed. Do not edit frozen V3.
