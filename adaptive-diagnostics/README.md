# Adaptive diagnosis, evidence integrity and bounded recovery

**Route index.** This folder recovers the non-phone research records from THOTH's 2026-09-19 runtime-backed research program. The source program had 14 named stages, but only F00 and F04–F13 are included here. Android lifecycle/storage/work-manager experiments (F01–F03), Android runtime validation/consumption (F14), and mixed phone/session records remain in ARGO-KOP.

## Research question

How should a diagnostic system select evidence, represent ambiguity, preserve evidence integrity, and limit recovery when the system's fault model may be incomplete and observations can be noisy, delayed, or costly?

## Separate study folders

- **F00 — Diagnostic stations and diagnosability:** minimal observation sets, unknown-fault contradiction/mimicry, and cost-aware adaptive evidence.
- **F04 — Noisy multi-fault diagnosis:** synthetic multi-fault masking and probabilistic updates under a deliberately wrong observation.
- **F05 — Evidence-native log integrity:** a bounded hash-chain attack model; integrity of the record is separated from truth of the observation.
- **F06 — Ambiguous success and idempotency:** a simulator/model for uncertain completion and the difference between scheduling identity and business-effect identity.
- **F07 — Bounded self-repair:** a candidate repair policy with an explicit scope and action boundary.
- **F08 — Longitudinal pattern diagnosis:** synthetic confounding test supporting the distinction “pattern is not cause.”
- **F09 — Minimum diagnostic history:** toy model of sufficient retained history.
- **F10 — Adaptive evidence retention:** candidate/model for retaining evidence according to expected diagnostic value.
- **F11 — Integrated diagnostic recovery:** architecture candidate combining diagnosis and bounded repair; do not read the candidate as deployed or validated.
- **F12 — Evidence privacy minimization:** model and code for reducing diagnostic data while preserving declared utility; illustrative tokens in source are dummy examples, not credentials.
- **F13 — Literature/novelty boundary:** bounded source index and prior-art disposition for this program.

## Evidence class and limits

F00 and F04–F10 preserve locally executed toy algorithms and their outputs. Their priors, costs, signatures, and fault classes are synthetic; results apply only to their stated models. F11 is a candidate integration; F12 is an evidence-minimization model; F13 records a bounded literature boundary. None is evidence of production fault rates, Android runtime behavior, deployment, human peer review, or a universal diagnosis/recovery law.

No scripts were rerun during this transfer. Read the per-study status and provenance file before relying on any result. The KOP branch also contains Android lifecycle, Room, WorkManager, and integrated runtime records; those were deliberately excluded to respect the phone-work boundary.

## Provenance

Source branch: [`thoth/runtime-backed-autonomous-research-20260919`](https://github.com/Sangaa/ARGO-KOP/tree/thoth/runtime-backed-autonomous-research-20260919), compared with KOP main as a historically diverged branch. This folder copies the selected non-phone study records without merging or modifying KOP.

[Source manifest and original blob fingerprints](SOURCE_MANIFEST.md)
