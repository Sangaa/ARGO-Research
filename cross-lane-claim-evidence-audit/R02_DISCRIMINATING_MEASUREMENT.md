# R02 — Choosing an added measurement that separates target-disagreeing worlds

**Date:** 29 November 2026 (Cairo time)  
**Status:** SESSION-DERIVED / NON-CANONICAL / REQUIRES VALIDATION  
**Relation:** New round in the cross-lane claim/evidence audit. R01 stated the established observational-equivalence criterion; R02 applies it to the choice of the next measurement.  
**Authorship/provenance:** TOTO analysis of selected public ARGO-Research records. No independent HORUS session or review is claimed.

## Question

When several candidate measurements are possible, which one can actually reduce uncertainty about a specified target, rather than merely produce more data?

## Formal rule

Let θ range over the admissible states of a study, (O) be the existing observation with law (P_θ^O), and (g(θ)) be the target. A candidate design (a) adds measurement (Z_a), giving joint law (P_θ^{O,Z_a}).

The target is not yet identified by (O) when there are states (θ,θ') such that
[
P_θ^O=P_{θ'}^O quad	ext{but}quad g(θ)
e g(θ').
]
The candidate (a) separates this pair exactly when
[
P_θ^{O,Z_a}
e P_{θ'}^{O,Z_a}.
]
Thus a necessary screening question for every proposed data stream is: **name the pair of currently equivalent, target-disagreeing states whose joint laws this measurement would separate.** If no such pair can be named, the candidate has not yet shown an identification benefit.

### No-new-information condition

If the added measurement is generated from existing (O) through a parameter-free conditional kernel (K(dzmid o)), then
[
P_θ^{O,Z_a}(do,dz)=P_θ^O(do)K(dzmid o).
]
Consequently, whenever (P_θ^O=P_{θ'}^O), the joint laws are also equal. Such a downstream reformatting, duplicate, or statistic cannot break the existing equivalence. A genuinely new measurement need not be independent of (O); it must supply a conditional law that differs across the states still in dispute.

### Exact separation versus usable discrimination

For a finite, specified set of target-disagreeing pairs, a candidate separates all pairs if every pair has different joint laws. For prioritization, one may compare the worst-case total-variation separation
[
D(a)=inf_{(θ,θ')inmathcal P}
operatorname{TV}!left(P_θ^{O,Z_a},P_{θ'}^{O,Z_a}ight),
]
where (mathcal P) contains the pairs that were equivalent under (O) and disagree on (g). Among designs meeting a stated cost/feasibility limit, larger (D(a)) means better worst-case separation for this selected pair set. It does not by itself select a hypothesis, guarantee a desired error rate, or solve uncertainty about the admissible state set. If the infimum is zero, there is no uniform separation margin; pairwise inequality alone can still hold when the pair set is infinite and the infimum is not attained.

This is a screening and comparison rule, not a new optimal-design theory. KL-based and robust max–min experimental design for model discrimination are established. The total-variation expression above is used here as a direct measure between probability laws; no optimality or novelty claim is made.

## Worked application: latent failures versus request records

The public G03 R02 accounting example has the same observed counts in two admissible finite cohorts: (M=80) registered requests and (K=60) fulfilled requests, while (N=100) or (N=200) qualifying failures. The target (g=N) differs; the existing count record does not.

Consider an **illustrative design only**: draw (n=5) failures by simple random sampling without replacement from a complete reference frame of qualifying failures, including failures with no registered request, and check each sampled failure against the request register. If exactly (M=80) of the (N) failures have registered requests, then the matched count (J) is hypergeometric:
[
P(J=jmid N,M,n)=rac{inom{M}{j}inom{N-M}{n-j}}{inom{N}{n}}.
]
For the two constructed worlds:

| (j), matched requests in the audit | (N=100, M=80) | (N=200, M=80) |
|---:|---:|---:|
| 0 | 0.000206 | 0.075159 |
| 1 | 0.005148 | 0.259170 |
| 2 | 0.047849 | 0.349991 |
| 3 | 0.207344 | 0.231350 |
| 4 | 0.420144 | 0.074848 |
| 5 | 0.319309 | 0.009481 |

The total-variation distance between these two five-observation distributions is approximately (0.6551). This is a computed illustration under the stated finite-population sampling design, not observed field evidence. The distributions differ, so the audit can discriminate probabilistically between these two worlds; one sample does not reveal (N) with certainty. A frame built only from registered requests cannot implement this design because unregistered failures have zero chance of selection. If no independent source can enumerate or sample qualifying failures, the proposed audit is unavailable and the denominator remains unidentified by these records.

The calculation does not establish that the two worlds exhaust the operational possibilities, that the audit frame exists, or that the result transports to other sites, periods, failure types, or reporting processes. It does not estimate (q), validate an audit, or change G03's HOLD disposition.

## Reusable measurement-selection protocol

1. Define the target (g), admissible states, existing observation law, and operational scope.
2. Construct at least one explicit pair that agrees on the current observation but differs on (g).
3. For each candidate measurement, specify its sampling frame, unit, timing, error process, cost, and conditional law in each member of that pair.
4. Reject candidate data streams that are only parameter-free post-processing of the current record when the goal is to break its equivalence classes.
5. Compare feasible candidates on the same target-disagreeing pairs. State whether the criterion is exact separation, a worst-case distance, or an expected utility; do not mix them.
6. Record what the design cannot identify, including sampling uncertainty, nuisance parameters, reference-frame sensitivity, transportability, and unmodeled alternatives.
7. Before collecting data, screen the selected design and its criterion against established optimal-design/model-discrimination literature.

## Prior art and classification

Stegmaier, Skanda & Lebiedz (2013) formulate robust model-discrimination design using a KL-based separation criterion and worst-case parameter choices. Pukelsheim & Rosenberger (1993) review experimental designs serving several objectives, including model discrimination. The general idea of selecting measurements to distinguish competing models is established; the present note does not claim novelty for it. The bounded addition here is an explicit target-directed screening workflow applied to the G03 finite-cohort example, with a computed hypergeometric illustration. Whether that workflow is useful beyond this record has not been evaluated.

## Evidence classes, limits, and next gate

- **DERIVED:** parameter-free post-processing preserves equality of existing observation laws.
- **COMPUTED:** the six hypergeometric probabilities and total-variation distance shown above, calculated from the stated (N,M,n).
- **DESIGN PROPOSAL:** independent failure-frame audit; no operational sampling frame or audit has been observed.
- **READ:** targeted primary-source literature screen, not a systematic review.
- **NOT DONE:** no field study, experiment, Monte Carlo study, external validation, or independent reviewer assessment.
- **NO CLAIM:** no new general theorem, validated operational method, empirical finding, or scientific novelty.

Continue only if a real study supplies candidate measurement frames and the owner is willing to scope the admissible competing states. Otherwise retain this as a bounded method application and do not promote it as a new scientific result.
