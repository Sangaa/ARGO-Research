# R02 — Source-level context-shift transfer audit

**Date:** 2026-11-29  
**Status:** exploratory / non-canonical / purposive pilot / single analyst / no reliability claim  
**Corpus freeze:** `Sangaa/ARGO-Research@a6471f49094f8ee74a11c79d14f2b74e2af6d2ee`  
**Question:** when a record is carried into a different target use, which parts remain reusable, and what bridge is needed before its original claim can support the new use?

## 1. Aim and scope

R01 compared 25 folder-level route indexes and proposed a context-shift record. R02 checks whether that proposal survives contact with source documents. The eight source-to-target pairs below were selected deliberately to cover distinct evidence classes and pressure-test transfer boundaries. This is not a random or representative sample of all records. The linked source documents, immutable commit and Git blob SHAs are in [R02_SOURCE_MANIFEST.json](R02_SOURCE_MANIFEST.json).

For each pair I recorded: source object and claim; its stated warrant and scope; proposed receiving use; changed or unknown dimensions; whether the source contains a bridge to that use; and the narrowest defensible disposition. The dimensions are descriptive flags, not a score. The table describes hypothetical reuse tests, except where a source record itself documents a derivation from an earlier model.

## 2. Coding rule

I separated three objects that can otherwise be collapsed:

1. **Artifact identity:** whether the same bytes, source path, author/provenance and version can still be pointed to.
2. **Warrant:** what sort of support the record contains — proof/derivation, bounded computation, timestamp calculation, source review, proposal, or attributed interpretation.
3. **Receiving claim:** what the new target would assert, for which domain, parameters, event, source, or purpose.

A context change was marked only where a source document or the proposed receiver made it explicit. Missing detail is **UNKNOWN**, not “same.” A bridge is one of: proof already covering the receiving assumptions; a new derivation under them; validated source/input identity; or new empirical/source validation. Merely copying the artifact is not a bridge.

## 3. Eight source-to-target probes

| Source record | Proposed receiving use | Shift observed | Bridge in the inspected source | Disposition |
|---|---|---|---|---|
| [RR-Z technical note](../rr-z-destructive-sensing/records/PAPER_TECHNICAL_NOTE_RR_Z_AMORTIZED_DESTRUCTIVE_SENSING_2026-10-07.md) | Claim that destructive testing is generally better in industrial NDT or across specimens | Finite-horizon toy POMDP → broad empirical/industrial setting; model variables → physical damage and field outcomes | The note explicitly disclaims broad empirical realism, a complete NDT model and universal superiority | **Claim not established.** The toy-model derivation remains reusable only within its stated model. |
| [Gold R11](../gold-market/R11/R11_2026-11-29_PRIMARY_TIMESTAMP_FROM_THE_ID.md) | Apply the ID-decoding technique to a new post, then claim it was the first appearance of an event or that the market reacted | Same platform’s identifier rule may persist, but the post ID, source transcription, event identity and “first appearance” target change | The record says the ID transcription remains unverified, the decoded creation time does not prove originality/first appearance, and no market data were measured | **Method reuse is conditional** on exact ID and platform-rule validation. The event and market claims do not transfer. |
| [Failure R02](../failure-request-observation/R02_VALIDATION_AND_FINITE_SAMPLE_BOUNDS.md) → [R03](../failure-request-observation/R03_HETEROGENEOUS_CAPTURE_BOUNDS.md) | Move from one common request-capture probability (q) to heterogeneous per-failure (q_i) | A model assumption changes; the receiving estimand remains latent failures (N) in a fixed cohort/window | R03 explicitly supplies a separate Poisson-binomial coupling under validated **unit-level** bounds ($q_L \leq q_i \leq q_U$), with the original cohort/window and no-false-positive assumptions retained | **A bridge is documented in the source record** for that narrower model. It is not field validation, and an average-(q) bound is not a substitute for unit-level bounds. |
| [Singmaster frozen V3](../pascal-singmaster/referee/SINGMASTER_UNIFORM_QUADRATIC_BOUND_FROZEN_V3_2026-11-26.md) | Treat the fixed equal-displacement bound as a solution to the full repetition problem or transfer it to other shapes | One equation and parameter regime → all repeated entries or a different combinatorial object | The theorem states specific (n,k,t) constraints and one equation; its own novelty boundary is narrower than the full conjecture | **No general transfer.** Reuse the theorem only after showing that the receiving instance satisfies its exact hypotheses. |
| [Blackwell coupling-cube classification](../active-perception/blackwell-order/RESEARCH_COUPLING_CUBE_EXACT_BOUNDARY_CLASSIFICATION.md) | Use the exact finite-cube result to certify an actual sensing device or safe physical probing policy | Abstract finite channel/coupling cube → physical instrument, noise, timing and safety | The source is exact only for its declared cube; the record’s next target is a new arbitrary finite experiment, not a physical validation | **No physical claim transfers.** A mapping from the device to the formal channel and separate physical validation are absent. |
| [Polygon-walk R19](../polygon-lattice-walks/R19/TOTO_RESEARCH_SPARKS_R19.md) | Extend the radial-moment result to arbitrary step laws, unequal weights or non-polygon walks | IID equiprobable regular (m)-gon steps and stated moments → broader distributions/geometries | R19 explicitly excludes unknown weights, unequal lengths, correlated steps, noise and arbitrary non-polygon competitors | **No transfer to the broader family.** The exact finite model result remains available for cases inside the declared family. |
| [Tadabbur 009C](../تدبرات/studies/2026-10__quran-temporal-operators/records/THOTH_PASS_009C_AHILLA_MAWAQIT_BRIDGE_MICROPASS_2026-10-14.md) | Cite the micro-pass as establishing a broad theological, historical, or lexical equivalence | Two anchors and specified candidate links → a general religious or historical claim | 009C reports “no bridge” under its preregistered criteria, says no full root study was opened, and prohibits citing it as proof of equivalence or universal unrelatedness | **No broader claim transfers.** The bounded negative result and its limits may be cited as that record’s disposition only. |
| [Voynich derivative](../voynich-geometric-patterns/2026-10-24/VOYNICH_GEOMETRY_SESSION_REDACTED_DERIVATIVE.md) | Turn reported counts/geometry into a manuscript-level or semantic conclusion | Secondary descriptions and reported transcriptions → primary folio measurement or interpretation | The derivative says no raw images/pixels or blinded cross-document analysis were available and marks the leads unverified | **Not established.** The conditional arithmetic can be reconstructed from its stated input; it does not establish that the input describes the manuscript. |

## 4. Result of this pilot

The eight probes did not support one transferable “validity score.” They separated into three operational outcomes:

- **One documented analytical bridge:** R02 → R03 records an explicit change of capture model and a new derivation under unit-level bounds. This audit read the records; it did not independently re-prove the mathematics.
- **One conditional method reuse:** an identifier-decoding procedure can be considered for a new post only after the exact identifier and platform convention are checked. That does not transfer the source event’s identity, chronology or any market effect.
- **Six receiving claims not established:** in the remaining probes, the source itself either excludes the receiving setting, narrows the mathematical domain, reports no bridge, or lacks the primary input required for the new claim.

These counts describe this **purposively selected eight-pair pilot only**. They do not estimate how often transfer fails in the whole repository. The pattern suggests that artifact identity can remain stable while warrant and claim applicability change. It also suggests different evidence classes need different bridge checks: parameter-domain proof for mathematics; model-to-device mapping for simulations; event/source identity and timing for market records; and a primary text/reading/history chain for documentary interpretation. This is an analyst inference from the selected records, not an independently tested rule.

## 5. R02 refinement to the candidate record

Keep common fields for source identity/version, source claim, warrant class, receiving target/use, changed dimensions, bridge evidence, revalidation trigger and disposition. Add evidence-class-specific fields rather than forcing every lane into population/setting terminology:

- **Formal mathematics:** object, hypotheses, parameter domain, quantifiers and conclusion.
- **Computation/simulation:** code and version, model, inputs, search range, oracle and exact output.
- **Observation/event records:** event identity, collection channel, timestamp semantics, sampling frame, cutoff and source verification.
- **Textual/documentary interpretation:** text/version, reading or transcription, morphology, attribution, and the separate bridge to historical claims.
- **Methods:** separate reuse of a procedure from reuse of the prior result or conclusion.

No overall numerical score is proposed. A missing field remains unknown; a source-only record cannot become validated merely because it has been relocated.

## 6. Prior art, limits, and next gate

R01’s bounded prior-art screen already found established external-validity, context-suitability, provenance and research-data-reuse work. R02 makes no originality claim and does not repeat that screen as a systematic review.

Limitations: eight purposively selected pairs; one analyst; no inter-rater comparison; no code reruns; no source-claim re-derivation beyond reading the records; no market, physical-sensor, manuscript-image or religious/historical validation. Several proposed receivers are deliberately broad stress tests, not documented ARGO uses.

**Next gate (R03):** freeze a larger source-to-target set before coding; have a genuinely separate reader code it from the pinned source records; report disagreements, UNKNOWN rates and evidence-class-specific failure modes. If the fields cannot be applied without inventing a common scale, retain the protocol only as a navigation aid.
