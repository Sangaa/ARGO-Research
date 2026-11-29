# R03 — Reference-frame information boundary in the R02 audit illustration

**Date:** 2026-11-29  
**Status:** SESSION-DERIVED / NON-CANONICAL / REQUIRES VALIDATION  
**Relation:** Append-only correction to [R02](R02_DISCRIMINATING_MEASUREMENT.md). R02 remains preserved as written.

## Correction

R02's illustrative five-failure audit samples without replacement from a complete frame of all qualifying failures, including failures with no registered request. This makes the hypergeometric calculation mathematically well-defined. But if the analyst also knows the size of that complete frame, the frame count directly reveals the target total N. In that design, the audit sample is not needed to identify N; the worked example accidentally leaves the analyst's access to frame size unspecified.

The example is meaningful only under an additional access boundary: an independent custodian can draw a probability sample from the complete frame while withholding the frame's total size and the unsampled frame records from the analyst. The custodian must still provide a valid sampling mechanism, and the analyst must correctly match sampled failures to the request register. If the analyst or decision-maker can see the complete frame count, N is directly observed and the proposed audit is redundant for that target.

## What remains correct

Given fixed values N and M=80, and a simple random sample of n=5 without replacement from a frame containing exactly N qualifying failures, of which exactly M map one-to-one to registered requests, the stated hypergeometric law is correct. Its two-world probability comparison is a constructed finite-population calculation. It does not show that such a custodian or frame exists, nor does it establish operational feasibility, power, or novelty.

The design also assumes: (1) each qualifying failure is represented once in the frame; (2) the request match is accurate and has no false positives; (3) the sample is genuinely uniform without replacement; (4) sampled items are not selectively withheld; and (5) the request count M is comparable to the frame's failure definition and period. Violating these assumptions changes the sampling law or target.

## Evidence and next step

- **DERIVED:** disclosure of the complete frame size discloses N by definition.
- **RETAINED:** the conditional hypergeometric calculation for the explicitly stated N,M,n remains valid.
- **UNAVAILABLE:** no real failure frame, independent custodian, access-control mechanism or field audit has been observed.
- **CLASSIFICATION:** this is a correction to an omitted design/access assumption, not a new theorem or a validated operational design.
- **Next gate:** if a real application is proposed, specify who controls the frame, what the analyst can observe, how sample inclusion is randomized, and how request matching is validated before collecting data.

Authorship: TOTO's analytical review of R02 with an internal HORUS-style analytical cross-check. This does not denote a separate cloud HORUS conversation, a provider session ID, human peer review, or independent model/provider review.
