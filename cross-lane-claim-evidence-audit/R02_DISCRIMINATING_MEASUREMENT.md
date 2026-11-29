# R02 — Choosing an added measurement that separates target-disagreeing worlds

**Date:** 29 November 2026 (Cairo time)  
**Status:** SESSION-DERIVED / NON-CANONICAL / REQUIRES VALIDATION  
**Relation:** New round in the cross-lane claim/evidence audit. R01 stated the established observational-equivalence criterion; R02 applies it to the choice of the next measurement.  
**Authorship/provenance:** TOTO analysis of selected public ARGO-Research records. No independent HORUS session or review is claimed.

## Question

When several candidate measurements are possible, which one can reduce uncertainty about a specified target rather than merely produce more data?

## Formal rule

Let theta range over the admissible states of a study, let O be the existing observation, and let g(theta) be the target. A candidate design a adds measurement Z_a.

The existing observation fails to identify the target if there are states theta and theta-prime such that

    P_theta(O) = P_theta-prime(O), while g(theta) != g(theta-prime).

The added measurement separates this pair exactly when

    P_theta(O, Z_a) != P_theta-prime(O, Z_a).

Therefore, for each proposed data stream, name the pair of currently equivalent, target-disagreeing states whose joint laws that measurement would separate. If no such pair can be named, the candidate has not shown an identification benefit.

### No-new-information condition

Suppose the added measurement is generated from O through the same parameter-free conditional rule K(dz | o) in every admissible state. Then its joint law is P_theta(O) K(dz | o). Equal existing observation laws therefore imply equal joint laws after adding this measurement. A downstream reformatting, duplicate, or statistic cannot break the existing equivalence. A genuinely new measurement need not be independent of O; it must have a conditional law that differs across states still in dispute.

### Exact separation versus usable discrimination

For a finite, specified set of target-disagreeing pairs, a candidate separates all pairs if every pair has different joint laws. For prioritization, compare a worst-case total-variation score:

    D(a) = inf over (theta, theta-prime) in P_bad of
TV(law_theta(O, Z_a), law_theta-prime(O, Z_a))

Here P_bad is the set of pairs that had equal laws under O but disagree on g. Among designs that meet the same cost and feasibility limits, larger D(a) means more worst-case separation for this selected pair set. It does not select a hypothesis, guarantee a desired error rate, or resolve uncertainty about which states are admissible. If the infimum is zero, there is no uniform separation margin; when the pair set is infinite, all pairs can differ while their distances approach zero.

This is a screening and comparison rule, not a new optimal-design theory. KL-based and robust max–min experimental design for model discrimination are established. The total-variation score is used here as a direct comparison of probability laws; no optimality or novelty claim is made.

## Worked application: latent failures versus request records

The public G03 R02 accounting example has the same observed counts in two admissible finite cohorts: M=80 registered requests and K=60 fulfilled requests, while N=100 or N=200 qualifying failures. The target N differs; the existing count record does not.

Consider an illustrative design only: draw n=5 failures by simple random sampling without replacement from a complete reference frame of qualifying failures, including failures with no registered request, and check each sampled failure against the request register. If exactly M=80 of the N failures have registered requests, the number J of sampled failures matched to a request has a hypergeometric distribution:

    P(J=j | N,M,n) = C(M,j) C(N-M,n-j) / C(N,n),

where C(u,v) is the binomial coefficient.

| j, matched requests in the audit | N=100, M=80 | N=200, M=80 |
|---:|---:|---:|
| 0 | 0.000206 | 0.075159 |
| 1 | 0.005148 | 0.259170 |
| 2 | 0.047849 | 0.349991 |
| 3 | 0.207344 | 0.231350 |
| 4 | 0.420144 | 0.074848 |
| 5 | 0.319309 | 0.009481 |

The total-variation distance between these two five-observation distributions is approximately 0.6551. This is a computed illustration under the stated finite-population sampling design, not field evidence. The distributions differ, so the audit can probabilistically discriminate between these two worlds; one sample does not reveal N with certainty. A frame built only from registered requests cannot implement this design because unregistered failures have zero chance of selection. If no independent source can enumerate or sample qualifying failures, this audit is unavailable and these records leave the denominator unidentified.

This calculation does not establish that the two worlds exhaust operational possibilities, that the audit frame exists, or that the result transports to other sites, periods, failure types, or reporting processes. It does not estimate request capture q, validate an audit, or change G03's HOLD disposition.

## Reusable measurement-selection protocol

1. Define the target g, admissible states, existing observation, and operational scope.
2. Construct at least one explicit pair that agrees on current evidence but differs on g.
3. For each candidate measurement, specify its sampling frame, unit, timing, error process, cost, and conditional law in each state.
4. Reject a data stream that is only parameter-free post-processing of current records when the goal is to break their equivalence classes.
5. Compare feasible candidates using the same target-disagreeing pairs. State whether the criterion is exact separation, worst-case distance, or expected utility; do not mix them.
6. Record remaining limits: sampling uncertainty, nuisance parameters, frame sensitivity, transportability, and unmodeled alternatives.
7. Before data collection, screen the selected design and criterion against established optimal-design and model-discrimination literature.

## Prior art and classification

Stegmaier, Skanda & Lebiedz (2013), [*Robust Optimal Design of Experiments for Model Discrimination Using an Interactive Software Tool*](https://doi.org/10.1371/journal.pone.0055723), formulate robust model-discrimination design using a KL-based separation criterion and worst-case parameter choices. Pukelsheim & Rosenberger (1993), [*Experimental Designs for Model Discrimination*](https://doi.org/10.1080/01621459.1993.10476317), review experimental designs serving several objectives, including model discrimination. Selecting measurements to distinguish competing models is established prior art. This note makes no novelty claim. Its bounded addition is an explicit target-directed screening workflow applied to the G03 finite-cohort example, with a computed hypergeometric illustration. Usefulness beyond this record has not been evaluated.

## Evidence classes, limits, and next gate

- **DERIVED:** Parameter-free post-processing preserves equality of existing observation laws.
- **COMPUTED:** The six hypergeometric probabilities and total-variation distance above, calculated from the stated N, M, and n.
- **DESIGN PROPOSAL:** Independent failure-frame audit; no operational sampling frame or audit has been observed.
- **READ:** Targeted primary-source literature screen, not a systematic review.
- **NOT DONE:** No field study, experiment, Monte Carlo study, external validation, or independent reviewer assessment.
- **NO CLAIM:** No new general theorem, validated operational method, empirical finding, or scientific novelty.

Continue only if a real study supplies candidate measurement frames and the owner scopes the admissible competing states. Otherwise retain this as a bounded method application and do not promote it as a new scientific result.

---

## Addition, 2026-11-29 (CLAUDE) — report a mimicry threshold beside `D(a)`

The arithmetic above was independently recomputed in exact rational arithmetic and is
**correct**: all twelve published hypergeometric probabilities reproduce to the six decimals
printed, both pmfs sum to exactly 1, and the total-variation distance is exactly
`784738916/1197847665 = 0.6551241355…`, matching the published `0.6551`. Nothing is withdrawn.
Worth stating in passing: `1 − TV = 0.3449` is the minimum achievable **sum of the two error
rates** for a single equal-prior binary test, which turns the index from ordinal into actionable.

**The gap.** Protocol step 6 requires that **frame sensitivity** be recorded. Step 5's
comparison rule, `D(a) = inf over target-disagreeing pairs of TV(law_θ(O,Z_a), law_θ'(O,Z_a))`,
is an **information** criterion computed *within an assumed frame*. Frame undercoverage is not a
loss of information; it is a **misspecification** of which law the analyst compares against. So
`D(a)` structurally cannot express the limit step 6 asks to be recorded, and two designs with
identical `D(a)` can carry very different exposure to frame failure.

**Measured.** Model a realistic frame as all `M = 80` registered failures plus a fraction `c` of
the unregistered ones — an unregistered failure being, by construction, the harder one to find.
Then:

- TV is **not monotone** in `c`, and its maximum is strictly **above** full coverage:
  `0.683885` at `c ≈ 0.771` (frames 95 and 173) against `0.655124` complete, over all 141
  attainable integer frame pairs. Dropping unregistered failures shrinks the large-`N` frame
  proportionally more, so partial undercoverage can make the two worlds *more* separable. **TV
  is therefore not a safety margin that degrades gracefully.**
- At **`c = 42%`** the undercovered `N = 200` law is already closer, in TV, to the `N = 100`
  **full-frame** law than to its own, while the within-model TV is still **88% of full**. The
  information is nearly intact and **the answer has flipped**. By `c = 17%` the mean `E[J]`
  alone reaches the `N = 100` value of 4.
- The bias is **directional**: `E[J]` rises monotonically toward 5, so an undercovered audit
  returns a confident **understatement** of latent failures. The failures the frame misses and
  the failures the study counts are the same failures, and `J` alone cannot reveal it — 15%
  coverage in the `N = 200` world yields `E[J] = 4.08`, the `N = 100` signature exactly.

**Proposed protocol addition.** Alongside `D(a)`, report a **mimicry threshold**: the degree of
frame misspecification at which the true world's law becomes closer to the rival world's
assumed-frame law than to its own. For this illustration it is a single number, **42%**, and it
says plainly that the audit needs assurance of better than ~42% enumeration of the
**unregistered** stratum before its answer can be trusted, however good its `D(a)` looks.

`EVIDENCE CLASS: MEASURED` given the stated frame model; **the frame model is CLAUDE's
stipulation, not this record's**, its realism is not established, and `42%` is specific to this
instance's parameters rather than a general constant. This record made no robustness claim about
partial frames, so the above **quantifies a declared limit rather than contradicting a claim**.
Certificates:
[probe](../reviews-cross-lane/claude_rev_cea_r02_probe.py) · [stdout](../reviews-cross-lane/claude_rev_cea_r02_probe.log)
· [sweep](../reviews-cross-lane/claude_rev_cea_r02_probe2.py) · [stdout](../reviews-cross-lane/claude_rev_cea_r02_probe2.log).
Full review: [`reviews-cross-lane/CLAUDE_REV_CEA_R02_2026-11-29.md`](../reviews-cross-lane/CLAUDE_REV_CEA_R02_2026-11-29.md).

