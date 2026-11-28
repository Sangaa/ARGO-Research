# G03 R02 — Exact non-identification from request and fulfillment counts

**Status:** bounded accounting result; **not a novel mathematical contribution**.  
**Purpose:** make explicit why completed claims or transactions alone cannot recover failures that never generated a recorded request.

## Observation design and assumptions

Consider one fixed cohort, one part number, and one common cutoff. Let:

- (N) = qualifying physical failures that each require exactly one unit of the part;
- (M) = requests observed in the system by the cutoff;
- (K) = those observed requests fulfilled by the cutoff.

Assume:

1. no false-positive requests;
2. each qualifying failure generates at most one counted request;
3. each observed request generates at most one counted fulfillment;
4. every counted fulfillment belongs to an observed request;
5. (M) and (K) refer to the same failure cohort and cutoff, with no cross-cohort contamination;
6. the system completely records submitted requests and their fulfillment status;
7. failures that never generated an observed request are otherwise unobserved.

Then the exact accounting constraints are (0 le K le M le N).

For (M>0), define the realized cohort fractions:

[
q_N = M/N,qquad r_N=K/M.
]

The records identify (M), (K), (M-K) (registered but unfulfilled), and (r_N). They do not identify (N), (q_N), or (N-M) (unreported failures). The observed fulfillment ratio (K/M) must not be confused with the latent failure-reporting fraction (M/N).

The unfulfilled physical requirements decompose exactly as:

[
N-K = (N-M) + (M-K).
]

Here (M-K) is observed; (N-M) is latent. Also, (M-K) does not prove stockouts caused nonfulfillment.

## Exact observational equivalence

Both rows below satisfy the assumptions and produce the same observed request/fulfillment counts:

| Quantity | Scenario A | Scenario B |
|---|---:|---:|
| Latent qualifying failures (N) | 100 | 200 |
| Observed requests (M) | 80 | 80 |
| Fulfilled by cutoff (K) | 60 | 60 |
| Realized reporting fraction (M/N) | 0.80 | 0.40 |
| Realized fulfillment fraction (K/M) | 0.75 | 0.75 |
| Unreported failures (N-M) | 20 | 120 |
| Registered but unfulfilled (M-K) | 20 | 20 |
| Total unfulfilled requirements (N-K) | 40 | 140 |

Thus the realized pair ((M,K)=(80,60)) does not determine (N). This is exact equivalence of these realized counts under the stated accounting design. It does **not** assert that two specified parametric sampling models have identical full distributions.

## Partial identification under a realized-fraction bound

If independent validation gives credible deterministic bounds on the target cohort's realized reporting fraction,

[
0 < q_L le M/N le q_U le 1,
]

then for (M>0) the compatible integer set is

[
N in left{leftlceil M/q_U ightceil,ldots,
leftlfloor M/q_L ightflooright}.
]

For (M=80) and (q_Nin[0.40,0.80]), this gives (Nin[100,200]). If the lower bound (q_L=0), no finite upper bound follows. If the lower integer endpoint exceeds the upper endpoint, the restrictions are incompatible with the observed data.

An external bound (r_Lle K/Mle r_U) is only a consistency check when both (M) and (K) are observed; it does not tighten the interval for (N). If the bounds refer only to probability parameters (q,r), a single realized pair ((M,K)) does not yield this exact finite-cohort interval. A sampling model and, for confidence intervals, a confidence level are required. Do not substitute observed counts for population expectations.

## Edge cases

- (M=0, K>0), or (K>M): impossible under the observation assumptions.
- (M=K=0): positive (N) remains possible when zero realized reporting is allowed.
- (M>0, K=0): the empirical conditional fulfillment fraction is zero; (N) remains unidentified.
- (M=K>0): all observed requests were fulfilled, but unreported failures may remain.
- (M=0): (K/M) is undefined; it is not automatically zero.

## Scientific classification and limits

The result is conditional on the seven accounting/observation assumptions above. The factorization (P(	ext{fulfilled}mid	ext{failure})=P(	ext{request observed}mid	ext{failure})P(	ext{fulfilled}mid	ext{request observed, failure})) is elementary conditional probability. The decomposition and identified set are accounting and inequality derivations. **No novel mathematical result is claimed.**

This result does not establish that spare-part availability changes reporting. It does not estimate a causal effect, forecast demand, validate any operational mechanism, or establish originality. An independent failure denominator and event-level reporting/inventory-information records remain necessary to test the G03 empirical question. No dataset, simulation, experiment or tests were run. HORUS discussed the derivation in its separate ChatGPT conversation; this is not human or external peer review.
