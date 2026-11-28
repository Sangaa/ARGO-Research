# Failure, request, and fulfillment observation | رصد الأعطال والطلبات والتلبية

**Evidence status:** bounded mathematical observation-design note; session-derived and non-canonical. No operational dataset or field validation is included.

## Question

If each qualifying physical failure requires one part, records show registered requests and units fulfilled by a cutoff, and failures that generate no observed request remain invisible, what can those records identify about the total number of failures?

This lane is separate from the information-need/price-feedback experiment and from berth scheduling. It does not forecast spare-parts demand, assess a real maintenance system, or infer that every request corresponds to a failure unless the assumptions below hold.

## Route

- [R01 — latent failures, observed requests, and cutoff fulfillment](R01_LATENT_FAILURE_REQUEST_FULFILLMENT.md)
- [R02 — validation design and finite-sample confidence set](R02_VALIDATION_AND_FINITE_SAMPLE_BOUNDS.md)
- [R03 — heterogeneous capture with unit-level bounds](R03_HETEROGENEOUS_CAPTURE_BOUNDS.md) — conservative confidence set survives independent heterogeneity only when each unit's capture probability has a valid common interval.
- [Experience reuse and errors](EXPERIENCE_REUSE.md)

## Current boundary

R01 uses one aggregate observation pair for a defined cohort and cutoff. It distinguishes:

- the counts directly present in records;
- a stochastic binomial observation model;
- what only population means would identify;
- a plug-in sensitivity interval from externally bounded capture probability; and
- the exact sample-level identified set, which remains unbounded above under imperfect capture.

The derivation is elementary probability and overlaps established work on incomplete ascertainment and reporting. It does not claim a novel statistical method, empirical result, or general conclusion for other record designs.
