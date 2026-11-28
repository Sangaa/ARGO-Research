# R02 — Validation design and finite-sample bounds for latent failures

**Date:** 28 November 2026 (Cairo time)  
**Status:** SESSION-DERIVED / NON-CANONICAL / REQUIRES VALIDATION  
**Relation:** Follow-up to R01 in this independent failure/request observation lane.

## Question

R01 showed that a moment-based interval obtained from (q\in[q_L,q_U]) is not a hard bound for one stochastic count. This round asks two narrower questions:

1. What observation design could support a defensible interval for request capture (q)?
2. Given a valid interval for (q), what finite-sample confidence set for the fixed latent total (N) follows from a single observed request count (X=x)?

No field data or numerical (q) validation values are supplied.

## Scope and assumptions

Let (N) be the fixed number of qualifying failures in one cohort and (X\sim\operatorname{Binomial}(N,q)) the number that generate an observable registered request. Assume:

- one request opportunity per qualifying failure, no false positives and no duplicate requests;
- independent, common capture probability (q) for all failures in the target cohort;
- a validation procedure supplies an interval ([q_L,q_U]) with (0\le q_L\le q_U\le1), and the interval is valid for this target cohort;
- the request count (x) covers the same cohort and observation window as the validation definition.

If capture varies by failure type, time, severity, site, or reporting route, a single common (q) is misspecified; stratification or a richer observation model is required. R02 does not derive those models.

## Validation design for (q)

A validation sample must include qualifying failures selected independently of the ordinary request register. For each sampled, independently confirmed failure, check whether its corresponding request was submitted and registered within the defined window. If (n_v) independently sampled qualifying failures contain (k_v) matched observed requests, then under simple random sampling and common independent capture:

[
K_v\sim\operatorname{Binomial}(n_v,q).
]

An exact binomial confidence interval for (q) can be constructed from (k_v,n_v), for example by inverting the equal-tailed binomial tests described by Clopper and Pearson (1934). The frame or audit must be capable of finding failures with no request; sampling only request records cannot estimate the missing fraction. If the reference audit misses failures, its sensitivity must itself be measured or bounded before its result can bound (q).

Transportability is an assumption: audit-derived (q) applies only to target units with comparable failure definition, opportunity, exposure window, request process, and registration pathway. A validation sample from a different site or period is not automatically transportable.

A separate request-level sample can estimate (r) only when each request's fulfillment status is observed at a fixed cutoff and the sample represents the target requests. Under the R01 model, (Y\mid X=x\sim\operatorname{Binomial}(x,r)), so an exact interval for (r) uses the matched (Y,x). This is downstream of request capture and supplies no additional information about (N) once (X) and (q) are given.

## Uniform exact confidence set for (N) when (q) is bounded

Treat ([q_L,q_U]) as a valid fixed interval for the target cohort. For each candidate integer (n\ge x), define the binomial tails

[
T_U(n;x)=P\{\operatorname{Binomial}(n,q_U)\ge x\},
\qquad
T_L(n;x)=P\{\operatorname{Binomial}(n,q_L)\le x\}.
]

For a chosen (0<\alpha<1), allocate (alpha/2) to each tail and define

[
C_{1-\alpha}(x;[q_L,q_U])=
\left\{n\in\mathbb{Z}_{\ge0}: n\ge x,\;
T_U(n;x)\ge\alpha/2,\;
T_L(n;x)\ge\alpha/2
\right\}.
]

This is a conservative equal-tailed confidence set for the fixed (N), uniformly over (q\in[q_L,q_U]), under the stated binomial model:

- Since the binomial upper tail increases with (q), the true upper tail is no larger than (T_U). Rejecting a candidate (n) when (T_U<\alpha/2) therefore has probability at most (alpha/2) for the lower-side test.
- Since the binomial lower tail decreases with (q), the true lower tail is no larger than (T_L). Rejecting when (T_L<\alpha/2) has probability at most (alpha/2) for the upper-side test.
- By the union bound, the true (N) is in the set with probability at least (1-\alpha).

The confidence set is a repeated-sampling statement, not a hard logical bound. It differs from R01's population-mean sensitivity interval and from the exact sample-compatible set (N\ge x). It may exclude some logically possible (N) because their observed (x) would be sufficiently unlikely under the model.

## Edge cases

- If (q_L>0), the upper endpoint is finite for finite (x), since (P\{\operatorname{Binomial}(n,q_L)\le x\}\to0) as (n\to\infty).
- If (q_L=0), (T_L(n;x)=1) for every (n\ge x); the confidence set has no finite upper endpoint. A lower bound away from zero is needed for finite upper confidence limits.
- If (x=0), the lower-tail condition still gives an upper limit when (q_L>0); no requests do not force (N=0).
- If (q_U=0) and (x>0), the model/interval is inconsistent and the confidence set is empty.
- If (q_L=q_U=1), the model fixes (X=N), so the set reduces to (N=x).
- If validation uncertainty is represented by a random interval (I_q) with coverage at least (1-\beta), an independent validation sample plus this construction at level (1-\alpha) gives joint coverage at least (1-\alpha-\beta) by the union bound. This simple guarantee requires independent validation and target samples and a transportable common (q); dependence or shared sampling needs a joint design-based derivation.

The (r) interval does not appear in this confidence set. It can support a separate service-level inference or model check, but cannot narrow (N) under the R01 observation chain.

## Literature boundary

Clopper–Pearson (1934) gives exact binomial confidence limits; the interval for (q) is established method. Liu et al. (2018) study likelihood-ratio confidence intervals for abundance under binomial detectability models, a close established neighboring line. Their publisher full text was not available in this screen; only the bibliographic record and abstract were reviewed. The nuisance-interval tail inversion above is a conservative derivation for this specified observation design, not claimed as a new method. Search was targeted, not systematic.

## Evidence classes and limits

- **DERIVED:** uniform coverage argument for the stated binomial model with a valid fixed interval for (q).
- **DESIGN PROPOSAL:** independently sample and audit qualifying failures to estimate request capture; no audit has been performed.
- **READ:** Clopper–Pearson primary bibliographic record; Liu et al. abstract/record only.
- **UNAVAILABLE:** actual (q,r) validation data, operational failures, and any empirical confidence set.
- **No claim:** no field validation, causal effect, novel estimator, full literature review, or independent human/HORUS review.
