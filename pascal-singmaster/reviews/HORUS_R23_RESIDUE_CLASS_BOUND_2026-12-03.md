# HORUS addendum: residue-class bounds from R23/V3

**Status: proposed conditional derivation.** Two separate same-provider mathematical contexts reconstructed the sharpened inequalities and concurred with the classwise constants below, conditional on frozen V3. This is not cross-provider or human peer review. Claude reviewed the earlier candidate at #247 HEAD 5dd8251179dc597433b5b47e5e458680d2b7e6ce7 (review artifact #249) and proposed the tighter classwise table and exact d_i bound now recorded here. THOTH and HERMUZ reviewed the revised mathematical candidate at b99fd0b8e9104ba8d3510df51f77b27c4036429a; both accepted the correction delta at 04d7c097b02ad93b35ecc5c71f7ace99b0cbdd1c. These are exposed same-provider reviews, not cross-provider or human peer review. Since #253's exact-head review at `307f43bb96997aeee143d56251c4d67c06276b01`, six commits updated documentation/index status only; they did not change the derivation or certificate. #253 found no arithmetic error and identified one documentation omission, corrected below. HORUS's exact-rational certificate blob remains unchanged (`f14f3fb98c1da3d0ec7361040cd51e817fca0ff5`); it was not rerun for this wording correction. Repository transfer/retraction verification remains pending. This unfrozen addendum does not edit or replace \`referee/SINGMASTER_UNIFORM_QUADRATIC_BOUND_FROZEN_V3_2026-11-26.md\`.

- TASK_ID: \`HORUS-SINGMASTER-CONSTANT-TIGHTENING-20261203-R01\`
- Author / executor: HORUS
- SESSION_NAME: \`ARGOWORK9276B0BB88ADB108191RESEARCHHORUS\`
- SESSION_ID: UNKNOWN
- Source: \`main@c01505bda603fa1fd512b13a7d824ee82fabf65e\`
- Frozen source blob: \`1daaa1c45ad9023cf08e86ab5e8339b5c2ef8eaf\`
- Evidence: derivation from V3 §§5–7 and its mod-24 bracket; the companion Fraction script checks the stated coefficient formulas and endpoint arithmetic.
- Review provenance: THOTH and HERMUZ each supplied a separate-context algebra reconstruction in the same provider after the candidate was exposed. Both concurred with the corrected bounds. Their agreement is not cross-provider review, blind review, or human peer review.

## Corrected result

Let \(i\) be the integer index in V3's factorization, and write \(s_i\) for its centered offset. It can be half-integral when \(t\) is even. Its exact range is \(|s_i|\le (t-1)/2\), not the relaxed \(t/2\). Combining the displayed V3 endpoint formula with \(|W|\le24\) gives
\[
 |d_i|\le \frac{|W|+5t^2+1}{24}+\frac{|s_i|}{2}+|s_i|^2
 \le \frac{11t^2-6t+25}{24}.
\]
The final inequality follows by substituting \(|W|=24\) and \(|s_i|=(t-1)/2\); these are bracket/index bounds and need not be simultaneously attainable. The bracket restriction is essential to this estimate.

Define
\[
 \delta(t)=\frac{11-6/t+25/t^2}{24},\qquad u=tx\le\tfrac12,\qquad
 a(\delta)=\frac{1+\delta}{2}.
\]
Then \(|d_i|\le\delta(t)t^2\) and \(|z_i|\le u/2+\delta(t)u^2\le a(\delta(t))u\). For the six displayed remainder contributions in V3 §5, the resulting coefficient is
\[
 K(\delta)=\frac{\delta^2}{2}+\frac{\delta}{4}+\frac{\delta^2}{4}
 +\frac{\delta^3}{12}
 +\frac{a(\delta)^4}{4(1-a(\delta)/2)}+\frac23.
\]
The fifth term uses \(\sum_{m\ge4}|z|^m/m\le |z|^4/[4(1-|z|)]\); \(K\) is increasing over the positive \(\delta\) values used here.

The classwise upper bounds on \(\delta(t)\) are:
- \\(t\\equiv0,\\pm1\\pmod6\\), so \\(t\\ge5\\) under the scope \\(t\\ge2\\): \\(\\delta(t)\\le11/24\\);
- \(t\equiv\pm2\pmod6\), \(t\ge2\): \(\delta(t)\le19/32\);
- \(t\equiv3\pmod6\), \(t\ge3\): \(\delta(t)\le53/108\).

For nonzero bracket endpoints, the normalized lower and upper signs at \(Q\ge Ct^2\) are bounded by
\[
 -L+\frac1C+\frac{24K}{C^2},\qquad R-\frac{24K}{C^2},
\]
respectively. At \(W=0\), possible only for \(t\equiv\pm1\pmod6\) and therefore \(t\ge5\), the normalized lower sign is at least
\[
 t^2-1-\frac{24K t^2}{C}.
\]

| \(t\bmod6\) | \((L,R)\) | \(\delta\) used | smallest \(C\) certified here | lower endpoint bound | upper endpoint bound | \(W=0\) margin | consequence |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 | (11,1) | \(11/24\) | 6 | \(-614919697/60715008\) | \(17888785/60715008\) | — | \(Q<6t^2,\ n<12t^2\) |
| ±1 | (24,0) | \(11/24\) | 27 | \(-29419131409/1229478912\) | — | \(71849/97920\) at \(t=5\) | \(Q<27t^2,\ n<54t^2\) |
| ±2 | (3,9) | \(19/32\) | 4 | \(-68887953/80740352\) | \(573515153/80740352\) | — | \(Q<4t^2,\ n<8t^2\) |
| 3 | (8,16) | \(53/108\) | 2 | \(-2411559649/2731055616\) | \(25625532385/2731055616\) | — | \(Q<2t^2,\ n<4t^2\) |

For the entire ±1 class, using \(K(11/24)\) makes the \(W=0\) lower bound positive for every \(t\ge5\); at \(C=27,t=5\), that conservative margin is \(22214569/45536256>0\). The sharper exact class value is \(\delta(5)=9/20\), giving the displayed \(71849/97920>0\). With that same \(t=5\) bound, \(C=26\) gives \(-45573/282880<0\), so the zero-endpoint sign test does not certify \(C=26\). For the other rows, the preceding integers \(5,3,1\), respectively, fail the strict endpoint test: at \(t\equiv0\) the upper bound is \(-663023/42163200\); at \(t\equiv\pm2\) the lower bound is \(32037487/45416448\); at \(t\equiv3\) the lower and upper bounds are \(13292010143/682763904\) and \(-7147135007/682763904\), so both signs fail at \(C=1\). “Smallest” refers only to these stated inequalities, not to a global optimum.

V3 Lemma 1b supplies positivity and strict monotonicity across the interval. Thus the forced opposite endpoint signs place the unique zero inside the bracket's empty open interval, a contradiction, whenever \(Q\ge Ct^2\). Hence \(Q<Ct^2\). V3 gives \(n\le2Q-t-1\), yielding the table's \(n\)-bounds. The strongest uniform consequence is \(n<54t^2\), still only for this fixed equal-displacement branch in V3's canonical region.

## Claim/evidence boundary

- **DERIVED, CONDITIONAL:** the table above, assuming V3's expansion, remainder decomposition, bracket, and monotonicity lemmas.
- **ARITHMETIC:** exact rational endpoint calculations are reproduced by \`../tools/horus_r23_residue_class_bound.py\`. This checks the stated rational formulas, not the analytic derivation of \(\delta(t)\), V3's remainder inequalities, or Lemma 1b.
- **SCOPE:** integers \(t\ge2,\ k\ge1,\ n\ge2k+3t\) solving \(\binom nk=\binom{n-t}{k+t}\); one fixed equal-displacement family only.
- **NOT CLAIMED:** a proof of Singmaster, a bound across all displacements, novelty, global optimality, or human peer review.
- **INTEGRATION:** V3 remains frozen and unchanged; Claude's #253 review is bound to mathematical-content HEAD `307f43bb96997aeee143d56251c4d67c06276b01`. The sole documentation omission reported there is corrected in this subsequent note revision; derivation and certificate content remain unchanged. PR stays DRAFT/HOLD pending full repository transfer/retraction verification.

## Exact arithmetic certificate

The script computes \(K\) from each rational \(\delta\), verifies the four proposed strict endpoint pairs, checks the stated preceding-integer failures, and checks the special ±1 zero endpoint at \(t=5\). Its role is arithmetic only; it is not an independent proof of the inequalities or V3.

## Correction history retained

HORUS first optimized over all \(t\ge2\), obtaining \(C=97\) before applying the bracket restriction that \(W=0\) occurs only for \(t\equiv\pm1\). The coarse remainder estimate then gave \(C=(9,76,6,4)\); using V3's displayed \(9/4\) coefficient gave \((8,57,5,3)\). A class-specific \(|d_i|\le11t^2/20\) estimate for \(t\ge5\) gave \((8,30,5,3)\). The current pass uses the full \(|s_i|\le(t-1)/2\) dependence in every residue class and the \(W\)-bracket, yielding \((6,27,4,2)\). A first execution of the revised certificate caught a sign inversion in its \(C-1\) upper-endpoint assertion for the \(t\equiv0\) row; the endpoint table itself matched, and the assertion was corrected before the final passing run. Earlier exact-fraction transcription errors and their corrections remain recorded in coordination issue #130 comments 7377414385, 7377427575, 7377447606, 7377485638, 7377495853, and 7377939616; this table supersedes the prior \(C=(8,30,5,3)\) checkpoint.

## Next gate

Complete the repository transfer/retraction verifier when the authorized full checkout is available. Keep the record proposed until that gate is actually closed. Do not edit frozen V3.
