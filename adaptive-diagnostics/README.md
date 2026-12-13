# Adaptive diagnosis, evidence integrity and bounded recovery

**Route index.** This folder recovers the non-phone research records from THOTH's 2026-09-19 runtime-backed research program. The source program had 14 named stages, but only F00 and F04–F13 are included here. Android lifecycle/storage/work-manager experiments (F01–F03), Android runtime validation/consumption (F14), and mixed phone/session records remain in ARGO-KOP.

## Research question

How should a diagnostic system select evidence, represent ambiguity, preserve evidence integrity, and limit recovery when the system's fault model may be incomplete and observations can be noisy, delayed, or costly?

## Separate study folders

- **[F00](F00_DIAGNOSTIC_STATIONS/) — Diagnostic stations and diagnosability:** minimal observation sets, unknown-fault contradiction/mimicry, and cost-aware adaptive evidence.
- **[F04](F04_NOISY_MULTI_FAULT_DIAGNOSIS/) — Noisy multi-fault diagnosis:** synthetic multi-fault masking and probabilistic updates under a deliberately wrong observation.
- **[F05](F05_EVIDENCE_NATIVE_LOG/) — Evidence-native log integrity:** a bounded hash-chain attack model; integrity of the record is separated from truth of the observation.
- **[F06](F06_AMBIGUOUS_SUCCESS_IDEMPOTENCY/) — Ambiguous success and idempotency:** a simulator/model for uncertain completion and the difference between scheduling identity and business-effect identity.
- **[F07](F07_BOUNDED_SELF_REPAIR/) — Bounded self-repair:** a candidate repair policy with an explicit scope and action boundary.
- **[F08](F08_LONGITUDINAL_PATTERN_DIAGNOSIS/) — Longitudinal pattern diagnosis:** synthetic confounding test supporting the distinction “pattern is not cause.”
- **[F09](F09_MINIMUM_DIAGNOSTIC_HISTORY/) — Minimum diagnostic history:** toy model of sufficient retained history.
- **[F10](F10_ADAPTIVE_EVIDENCE_RETENTION/) — Adaptive evidence retention:** candidate/model for retaining evidence according to expected diagnostic value.
- **[F11](F11_INTEGRATED_DIAGNOSTIC_RECOVERY_CANDIDATE/) — Integrated diagnostic recovery:** architecture candidate combining diagnosis and bounded repair; do not read the candidate as deployed or validated.
- **[F12](F12_EVIDENCE_PRIVACY_MINIMIZATION/) — Evidence privacy minimization:** model and code for reducing diagnostic data while preserving declared utility; illustrative tokens in source are dummy examples, not credentials.
- **[F13](F13_LITERATURE_NOVELTY_BOUNDARY/) — Literature/novelty boundary:** bounded source index and prior-art disposition for this program.

## Evidence class and limits

F00 and F04–F10 preserve locally executed toy algorithms and their outputs. Their priors, costs, signatures, and fault classes are synthetic; results apply only to their stated models. F11 is a candidate integration; F12 is an evidence-minimization model; F13 records a bounded literature boundary. None is evidence of production fault rates, Android runtime behavior, deployment, human peer review, or a universal diagnosis/recovery law.

No scripts were rerun during this transfer. Read the per-study status and provenance file before relying on any result. The KOP branch also contains Android lifecycle, Room, WorkManager, and integrated runtime records; those were deliberately excluded to respect the phone-work boundary.

## Provenance

Source branch: [`thoth/runtime-backed-autonomous-research-20260919`](https://github.com/Sangaa/ARGO-KOP/tree/thoth/runtime-backed-autonomous-research-20260919), compared with KOP main as a historically diverged branch. This folder copies the selected non-phone study records without merging or modifying KOP.

[Source manifest and original blob fingerprints](SOURCE_MANIFEST.md)

## Later bounded candidate archive

- [Retry Gate R13–R24](retry-gate-20261213/README.md): source-preserving synthetic continuation candidate, locally rerun R13–R23; R24 original timeout preserved, bounded diagnostic rerun passed all 24 cases. Independent review and transfer checks pending. Not a deployed tool or accepted scientific result.

- [Retry Gate R01–R12](retry-gate-r01-r12-20261213/README.md): recovered and reconstructed synthetic JavaScript programs with replay evidence and explicit provenance; archival candidate pending independent review.
