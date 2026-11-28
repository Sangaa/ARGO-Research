# R03 — heterogeneous capture with unit-level probability bounds

**Date:** 28 November 2026 (Cairo time)  
**Status:** SESSION-DERIVED / NON-CANONICAL / REQUIRES VALIDATION  
**Relation:** Bounded extension of R02; this round does not add field evidence.

## Question

Does R02's confidence-set argument require one common request-capture probability, or can it tolerate a different probability for each qualifying failure when each individual probability is bounded?

## Model and assumptions

For a fixed cohort of \(N\) qualifying failures, let \(Z_i=1\) if failure \(i\) produces an observed registered request, and \(Z_i=0\) otherwise. Assume the \(Z_i\) are independent Bernoulli variables with possibly different fixed probabilities \(q_i\), and that validated bounds apply to every failure in the target cohort:
\[
0\le q_L\le q_i\le q_U\le1 \quad\text{for every }i.
\]
Then \(X=\sum_{i=1}^{N}Z_i\) has a Poisson-binomial distribution, not generally a binomial distribution. This model still assumes no false-positive or duplicate requests and a common failure definition, cohort, and observation window.

The essential distinction is **unit-level bounds** versus a bound on the average \(\bar q=N^{-1}\sum_i q_i\). R03 derives a result only for unit-level bounds.

## Coupling derivation

Take independent \(U_i\sim\operatorname{Uniform}(0,1)\) and define
\[
L_i=\mathbf 1\{U_i\le q_L\},\quad
Z_i=\mathbf 1\{U_i\le q_i\},\quad
H_i=\mathbf 1\{U_i\le q_U\}.
\]
Since \(q_L\le q_i\le q_U\), \(L_i\le Z_i\le H_i\) for every \(i\), on this shared probability space. Summing gives
\[
B_L=\sum_iL_i\le X\le B_U=\sum_iH_i
\]
almost surely, with \(B_L\sim\operatorname{Binomial}(N,q_L)\) and \(B_U\sim\operatorname{Binomial}(N,q_U)\). Therefore, for every integer \(x\),
\[
P(X\ge x)\le P\{\operatorname{Binomial}(N,q_U)\ge x\},
\quad
P(X\le x)\le P\{\operatorname{Binomial}(N,q_L)\le x\}.
\]

For observed count \(x\) and \(0<\alpha<1\), the R02 set
\[
C_{1-\alpha}(x)=\{n\in\mathbb Z_{\ge0}: n\ge x,\;
P(\operatorname{Bin}(n,q_U)\ge x)\ge\alpha/2,\;
P(\operatorname{Bin}(n,q_L)\le x)\ge\alpha/2\}
\]
thus retains coverage at least \(1-\alpha\), uniformly over all independent vectors \((q_1,\ldots,q_N)\) satisfying the **per-unit** bounds. This follows by the two stochastic inequalities and a union bound. The set may be conservative because the endpoint binomials need not equal the actual Poisson-binomial law.

## Why an average bound is insufficient for this argument

The same average probability does not determine the Poisson-binomial law. The certificate script compares two probability vectors with the same sum and prints their distinct request-count distributions. Consequently, a bound on average capture alone cannot be silently substituted for the unit-level sandwich above. It may support other methods, but R03 does not derive them.

If only the average is bounded, or if capture indicators are dependent, the R03 confidence set is not justified by this proof. A new model or a direct design-based bound is needed.

## Boundary cases

- If \(q_L=0\), the lower endpoint test remains nonrestrictive for arbitrarily large \(n\); no finite upper confidence limit follows.
- If \(q_U=0\) while \(x>0\), the model and observation conflict; the set is empty.
- If \(q_L=q_U=1\), every failure is observed and the set reduces to \(n=x\).
- A finite, nonzero lower **per-unit** bound is sufficient for a finite upper confidence endpoint in this model.
- A validation audit must measure or bound capture by relevant strata if the probability bounds are meant to hold unit-by-unit. A noisy audit or an unmeasured group with near-zero capture does not establish such a lower bound.

## Prior-art boundary and evidence

Link (2003) established nonidentifiability concerns for population size under heterogeneous detection in capture–recapture models. That is relevant neighboring prior art, but the design differs: R03 has one aggregate request count and asks for a conservative confidence set under externally supplied per-unit bounds. The coupling itself is a direct elementary construction, not claimed as a new method. The screen was targeted, not systematic.

- **DERIVED:** stochastic sandwich and coverage argument under independent Bernoulli capture and valid per-unit bounds.
- **COMPUTED:** exact finite example in the attached certificate; it demonstrates that equal average probabilities need not give equal count distributions.
- **READ:** Link (2003) abstract/metadata and the USGS record; no full systematic literature review.
- **UNAVAILABLE:** operational q_i values, audit results, dependence structure, and transportability evidence.
- **No claim:** no field validation, operational conclusion, novel estimator, or human peer review.

## References

- Link, W. A. (2003). “Nonidentifiability of population size from capture–recapture data with heterogeneous detection probabilities.” *Biometrics*, 59(4), 1123–1130. DOI: [10.1111/j.0006-341X.2003.00129.x](https://doi.org/10.1111/j.0006-341X.2003.00129.x). [USGS publication record](https://pubs.usgs.gov/publication/5224356).
- R02, [validation design and finite-sample bounds](R02_VALIDATION_AND_FINITE_SAMPLE_BOUNDS.md).
- Exact finite example certificate: [R03_HETEROGENEOUS_CAPTURE_CERTIFICATE.py](R03_HETEROGENEOUS_CAPTURE_CERTIFICATE.py).
