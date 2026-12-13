# R18 bounded prior-art screen: logarithmic phase in a cyclotomic lattice theta sum

**TASK_ID:** HORUS-R18-PRIOR-ART-SCREEN-20261202-R01
**SESSION_ID:** UNKNOWN (current ChatGPT context; no separate HORUS seat/session verified)
**CONTEXT_CLASS:** CURRENT_CHATGPT / SAME_PROVIDER / NOT_INDEPENDENT_REVIEW
**STATUS:** BOUNDED_SCREEN_COMPLETE / NOVELTY_UNASSESSED

## Frozen question and falsifier

Within the bounded searches below, did a primary source already establish R18's exact model-specific result: nonconstancy of

`F(t)=sum_(w in Z[zeta_12]) exp(-[t^2 |z(w)|^2 + t^(-2)|z'(w)|^2]/2)`

for the two complex embeddings of `Q(zeta_12)`, including the certified inequality `F(1)-F(sqrt(lambda)) > 1/10000`?

**Falsifier:** find a primary source that proves this same model-specific nonconstancy or the stated separating inequality (equivalently, a direct formula/source correspondence strong enough to transfer that theorem to R18). Generic theta-function theory, generic discrete scale invariance, or log-periodic behavior in a different stochastic model does not meet this criterion.

## Source fixed before search

- Main at screen: `566336b43d05e50f0f8fc21e980a13f875986973`.
- R18 source: `polygon-lattice-walks/R18/TOTO_RESEARCH_SPARKS_R18.md`, blob `b518b5770642a3e2b5793d875314964ea614f558`.
- R18 itself says originality is unassessed and no external literature search was previously claimed.

## Search scope and queries

Date: 2026-12-02. This is a bounded index search, not a systematic review.

Literature-index queries:
1. `log-periodic theta function lattice Gaussian scale invariance periodic logarithmic oscillations`
2. `cyclotomic lattice theta series dodecagonal walk log-periodic Gaussian phase`
3. `random walk lattice theta function log periodic phase Gaussian lattice sum`

Web-index queries:
1. `dodecagonal random walk log periodic theta function lattice Gaussian phase`
2. `"log-periodic" theta function lattice random walk Gaussian`
3. `"periodic" "theta function" cyclotomic lattice Gaussian`
4. `"A + B sqrt(3)" theta lattice gaussian dodecagonal`
5. `"dodecagonal" lattice walk theta function random walk log periodic`
6. `"Z[zeta_12]" Gaussian theta function logarithmic periodicity`
7. `theta series number fields logarithmic units theta lattice Gaussian sum periodic`
8. `"theta function" "unit group" number field Gaussian sum logarithmic lattice`
9. `algebraic number field theta function unit lattice log coordinates periodic Gaussian sum`

The search covered arXiv/arXiv-indexed results, publisher pages, and NIST DLMF. It did not cover subscription-only MathSciNet or zbMATH, citation chasing, or a full survey of the theta-function literature.

## Sources found and comparison

1. **Barquero-Sánchez, Mantilla-Soler & Ryan, “Theta series and number fields: theorems and experiments,” arXiv:1910.00202 (2019), v1.** The paper constructs theta series as number-field invariants through degree four. Its stated construction for totally real fields uses the trace-zero lattice `O_K^0` and a modular theta series; its quartic theorem compares fields with the same fundamental discriminant. R18 instead sums over the full rank-four ring of the totally imaginary cyclotomic field `Q(zeta_12)`, uses two complex embeddings with a one-parameter reciprocal weighting, and proves a particular strict phase separation. This is relevant structural prior art on number-field theta series, but the theorem as stated is not the R18 claim.
   - Primary source: <https://arxiv.org/abs/1910.00202>
   - Definition and theorem: <https://arxiv.org/html/1910.00202v1> (especially §1 and §3).

2. **Stauffer & Sornette, “Log-periodic oscillations for biased diffusion on random lattice,” Physica A 252 (1998), 271–277; arXiv:cond-mat/9712085.** This reports log-periodic oscillations in an effective exponent for biased walks on randomly diluted cubic lattices and gives a scaling explanation. The random/disordered transport mechanism and observable differ from R18's deterministic quartic-number-field Gaussian lattice sum; the abstract does not state R18's inequality or exact theta series. This is prior art for the broad phenomenon, not a match to the frozen model-specific claim.
   - Primary preprint: <https://arxiv.org/abs/cond-mat/9712085>
   - Journal DOI: <https://doi.org/10.1016/S0378-4371(97)00680-8>

3. **NIST Digital Library of Mathematical Functions, §20.2(ii).** Records periodicity and quasi-periodicity of classical Jacobi theta functions. This supports the generic theta-function background, but does not identify the R18 embedded-lattice family or certify its nonconstancy/inequality.
   - <https://dlmf.nist.gov/20.2#ii>

No source returned by the bounded search matched the exact R18 summand, embedding pair, evaluation points, and bound. The falsifier did not occur **within this search scope**.

## Verdict and limits

**BOUNDED PRIOR-ART SCREEN: NO EXACT MATCH IDENTIFIED; STRUCTURAL PRIOR ART EXISTS.** This is not a novelty clearance and does not prove that no exact predecessor exists. Keep R18 originality **UNASSESSED**; cite the number-field theta-series and log-periodic-diffusion overlaps in future statements, and do not claim that R18 invented theta sums, discrete scale invariance, or log-periodicity.

The search answers only whether the cited material found here directly establishes the frozen R18 result. It does not independently validate R18's algebra, embedding, certificate, or local-limit dependency. A specialist review and a broader citation/database search remain the next gates.
