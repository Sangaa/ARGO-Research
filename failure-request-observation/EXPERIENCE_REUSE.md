# Experience reuse and errors — failure/request observation

**Status:** session-derived experience candidates; non-canonical; requires review before promotion.  
**Scope:** Transferable measurement and inference lessons from R01; no operational process is inferred.

## Reusable candidate

- Keep directly observed counts, latent unobserved events, and model-derived estimates distinct.
- Draw the observation stages explicitly. A downstream fulfillment rate conditional on registered requests cannot reveal upstream failures that never entered the request stream.
- Separate a population-moment interval from a finite-sample confidence interval. Plugging realized counts into expected-count equations does not turn the result into a hard bound.
- When an external probability is bounded, show which parameter it constrains and which remains unbounded; do not let a downstream rate appear to narrow an upstream latent count without a model link.
- State denominator, cohort, cutoff, one-to-one assumptions, and edge cases before interpreting operational counts.

## Error and correction

**Failure mode:** An early shortcut could divide requests by a presumed capture probability and present the result as an exact count, or treat fulfilled/registered as the true fulfillment probability.

**Correction:** Under the stated stochastic model, (E[X]=Nq) and (E[Y]=Nqr). The ratios are population-mean relations; one realized pair is stochastic. With only bounds on (q,r), report the moment-based sensitivity interval separately from the unbounded-above finite-sample compatible set.

This is one bounded derivation. It does not establish model learning, capability improvement, operational validity, or canonical knowledge.

## R02 extension and correction

**Correction:** The R01 moment-based interval `X/q_U` to `X/q_L` is a sensitivity calculation if X is used as a plug-in mean; it is not a finite-sample confidence interval. R02 supplies a distinct confidence set by inverting two binomial tails under a valid q interval. If the lower q bound is zero, the upper confidence endpoint remains infinite.

**Transfer:** Design validation from an independent frame that can observe events absent from the operational register. Label transportability and audit sensitivity. When q bounds are themselves estimated, account for that uncertainty separately; do not silently treat an estimated interval as fixed truth.

**Process error preserved:** The first proposed branch name already existed. The read-only branch check showed it pointed exactly to the current main with no new commits. I left it untouched and created a distinct branch. Before modifying an existing branch, inspect its head and associated PR; a matching name alone does not establish ownership.

This is a bounded model derivation and design proposal. It does not establish model learning, capability improvement, operational validity, or canonical knowledge.
