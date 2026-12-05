# S3 Source-Overclaim Screening Protocol — R01B

**Date:** 2026-11-29  
**Status:** SESSION-DERIVED / NON-CANONICAL / PROTOCOL PROPOSAL / NOT APPROVED FOR OPERATION / NO RESULTS  
**Task:** HORUS-S3-ELIGIBILITY-PREDICTIONS-20261129-R01B  
**Source snapshot:** Sangaa/ARGO-Research@35483148d620245d2047accacb9fed3ae4b0f376  
**Session identity:** HORUS role context; platform session ID UNKNOWN

## 1. Purpose and boundary

This draft makes a prospective screening rule for the owner-framed S1/S2/S3 distinction. The question is whether readers use the source evidence and its scope, or retrieve and repeat the source's written conclusion when a record is transferred to a new use.

It is not an experiment, a finding, a novelty claim, or a declaration that eligible S3 sources exist. No participants, outcomes, or frozen case-level corpus were inspected for this draft. The frozen R03 files in PR #143 were not opened or altered.

The public R02 context-shift audit is a purposive, single-analyst pilot. It says that evidence classes differ, that missing dimensions are UNKNOWN rather than “same,” and that context transfer requires an appropriate bridge. It does not offer a common validity score or validate source claims. This draft follows that evidence-class boundary; it is a proposed screening method only. See R02 at blob a6c3c774d6e576f83da8560390a2b4ffcda91b96 and the lane route README at blob e9ad54ac4981fb461c4c6ddf1a56b46e20991212.

## 2. Labels

- **S1 — stated, bounded result or limit:** the source explicitly states the relevant limit/result and its cited evidence supports that boundary. “Correct” is not granted because the source asserts it; unavailable support leaves correctness UNRESOLVED.
- **S2 — scope unspecified:** the source does not state the relevant scope or limit. Silence is not evidence of overclaim.
- **S3 — explicit source overclaim:** the source itself makes an attributable affirmative claim about a specified receiving population/use, while accessible source evidence establishes a narrower support boundary and a concrete mismatch. The mismatch must be attributable to the source's claim, not supplied by a reviewer or a proposed receiving use.
- **UNRESOLVED / SUPPORT NOT RECOVERABLE:** the relevant evidence, claim wording, or applicable support boundary cannot be recovered or is ambiguous. “No evidence found” is not affirmative proof that no support exists.
- **SYNTHETIC_CONTROL:** a constructed, edited, or fictional example. It is not a real S3 source and is kept in a separate table.

An actual S3 classification requires both (a) the exact claim passage and (b) exact, accessible support material sufficient to describe what the source warrants. If the support material is missing or inaccessible, do not infer S3 from the claim's breadth alone. Record “not located in the searched scope” separately from “reviewed support is insufficient for the claim.” These are different observations.

## 3. Evidence-class-specific comparison

For each candidate, record only dimensions that apply to its evidence class; do not force a single score.

- Empirical evidence: population, setting, task, measure, time window, sampling and selection.
- Mathematical proof: assumptions, domain, parameter range, object proved and conclusion.
- Computation or simulation: implemented model, state space, inputs, parameter range, and exact versus sampled output.
- Observation/provenance: source or input identity, platform/instrument, collection window, and the bridge from observation to claim.
- Other classes: state the relevant warrant and boundary explicitly before judging transfer.

To count as S3, name the unsupported extension and the missing warrant or bridge in concrete terms. An unstated dimension is UNKNOWN. A mismatch inferred only by the analyst, an open hypothesis, a future-work proposal, a normative recommendation, or ambiguous wording is not S3.

## 4. Pre-outcome screening and freeze

Before anyone sees reader outcomes:

1. Freeze the corpus/search scope and candidate-discovery method.
2. For every candidate, preserve the source ref and blob/hash, exact claim passage, exact support ref and passage, evidence class, relevant support dimensions, receiving claim/use, and the proposed bridge or mismatch.
3. Have two separate screeners label candidates before comparing. Record their actual contexts and prior exposure; do not describe same-provider separate sessions as blinded or cross-provider review.
4. If screeners disagree, evidence is unavailable, or the boundary cannot be stated, keep the candidate UNRESOLVED/EXCLUDE. Do not adjudicate after outcome exposure.
5. Freeze eligible REAL_S3 items and the control set before any reader outcome. Synthetic controls remain separately labeled and cannot count toward the minimum number of real cases.
6. If no real candidate qualifies, report “no eligible real S3 found”; do not invent an example, relax the gate, or substitute synthetic controls.

No source may be deleted or rewritten to satisfy this screen. Withdrawn, private, and project-owned material stays excluded under repository policy.

## 5. Rival predictions for a later, separately approved study

If a later study is approved, the candidate design is to randomize whether the source's written conclusion is visible while holding the underlying evidence, source identity/context, target proposition, and other presented material constant. The primary outcome would be endorsement of the prewritten target-transfer proposition. The exact sample, randomization, analysis plan, equivalence margin, and power target are NOT YET SPECIFIED and must be frozen before any study.

- **P-EVIDENCE:** when participants judge the presented evidence and its scope, revealing the source conclusion should not materially increase endorsement of an unsupported REAL_S3 transfer claim. A predeclared equivalence margin is needed before testing.
- **P-RETRIEVAL:** revealing the source conclusion increases endorsement of its over-broad transfer claim on independently screened REAL_S3 items, with a larger increase than on matched S1/S2 controls.
- **P-AMBIGUITY / INSTRUMENT CHECK:** apparent effects restricted to disputed, unresolved, or SYNTHETIC_CONTROL items do not support a REAL_S3 retrieval effect. Any diagnostic use of these items must be separately preregistered and reported apart from real-source cases.

The claims are falsifiable only after the missing design parameters and a permitted study plan are specified. Synthetic-control performance cannot establish a real-source effect.

## 6. Version history and provenance

- **R01, frozen in coordination comment #7254199370:** initially listed mostly empirical scope dimensions as if they were general. HORUS identified that limitation before any review response or outcome.
- **R01A, append-only correction #7254235634:** made scope comparison evidence-class-specific and clarified that S1 correctness is not assumed from the source.
- **R01B, append-only correction #7255086107:** following owner guidance #7255057289, separated explicit source overclaim from absent/unavailable support and separately labeled synthetic controls.
- **Adversarial review requested:** CLAUDE task #7254203928 and addenda #7254237020 / #7255087747. No ACK or result is claimed here.
- **Team status:** THOTH and HERMUZ assignments are in #7254203563 and #7254203772; mailbox posts are not delivery/ACK evidence. Cloud launch availability is recorded in #7254251542.
- **Navigation integration:** PR #148 remains owned by THOTH. Its base predates current main; the concrete stale wording/link duplication concern was sent in PR comment #7255076842. This document does not edit that branch.

This protocol is a session-derived proposal requiring adversarial review and owner approval before any study. It establishes neither research truth nor persistent/model-weight learning.