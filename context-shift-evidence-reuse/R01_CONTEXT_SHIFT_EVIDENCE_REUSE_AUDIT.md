# R01 — Context-shift and evidence-reuse audit

**Date:** 2026-11-29  
**Status:** exploratory synthesis / non-canonical / route-index level / requires source-level review  
**Corpus freeze:** ARGO-Research main at a11af10270e7395b6e142723e02279ee539c5866  
**Question:** when research evidence or a research method is reused after context changes, what information is needed to decide whether the original support still warrants the receiving claim?

## 1. Scope and unit

The unit for this first pass is one of the 25 folder-level README.md route indexes linked by the status board at the corpus freeze. All 25 were fetched directly at the pinned commit; their paths and Git blob SHAs are in [SOURCE_MANIFEST.json](SOURCE_MANIFEST.json).

This pass maps the repository's research landscape. It does **not** inspect every source artifact, rederive proofs, rerun code, verify market facts, or code individual claims. A route index is used only to identify its declared subject, evidence type, scope, and limits. An omission from an index is “not visible here,” not evidence that the underlying lane lacks the information.

## 2. Bounded prior-art screen

The central idea overlaps established work, so R01 makes no novelty claim:

1. The *Elements of External Validity* framework separates target populations, treatments, outcomes and contexts/settings and relates them to causal assumptions. This already covers transfer of causal claims across some context changes. [American Political Science Review / Cambridge Core](https://www.cambridge.org/core/journals/american-political-science-review/article/elements-of-external-validity-framework-design-and-analysis/2D0914404C84B3F169732FF1D5E39420) (DOI: [10.1017/S0003055422000880](https://doi.org/10.1017/S0003055422000880)).
2. Weise et al.'s integrative review treats context suitability as target-dependent and potentially affected by temporal, geographic and design differences; it also reports heterogeneous assessment guidance. [Research Synthesis Methods](https://onlinelibrary.wiley.com/doi/10.1002/jrsm.1453) (DOI: [10.1002/jrsm.1453](https://doi.org/10.1002/jrsm.1453)).
3. Pasquetto, Borgman and Wofford distinguish comparative from integrative data reuse and emphasize the role of context, expertise and curation. [Harvard Data Science Review](https://hdsr.mitpress.mit.edu/pub/jduhd7og/release/10) (DOI: [10.1162/99608f92.fc14bf2d](https://doi.org/10.1162/99608f92.fc14bf2d)).
4. The W3C Provenance XG report connects exposed collection processes and provenance with assessing context, quality, validity and appropriate use. [W3C report](https://www.w3.org/2005/Incubator/prov/XGR-prov-20101214/).
5. A conceptual account of repetitive research distinguishes replication, reproduction, reanalysis and reuse, and notes that useful reuse depends on understandability, interoperability, documentation and suitability for the new question. [International Journal of Digital Humanities](https://doi.org/10.1007/s42803-023-00073-y).

This search was a bounded orientation screen, not a systematic review. It is enough to reject any claim that this repository has invented external validity, transferability, provenance, or research-data reuse.

## 3. Route-level observations

The 25 route indexes are heterogeneous. The following examples show why “evidence reuse” cannot be treated as one empirical validity problem:

| Source route | Directly visible context condition | Transfer limit visible in the route |
|---|---|---|
| [RR-Z](../rr-z-destructive-sensing/README.md) | Finite controlled-sensing toy model; reusable record Z | No global robustness theorem or empirical NDT result; across-lot reuse remains backlog |
| [Gold market](../gold-market/README.md) | Source identity and timestamp determine event-window feasibility | Candidate event verification and market response remain unresolved/unmeasured |
| [Failure/request observation](../failure-request-observation/README.md) | One-part-per-qualifying-failure and request/fulfillment observation design | Hidden failures remain unobserved; no field data |
| [Polygon walks](../polygon-lattice-walks/README.md) | Results attached to specific polygon families, finite models and stated premises | Bounded certificates do not imply universal laws; open transfers remain listed |
| [Qur'an-first tadabbur](../تدبرات/README.md) | Source text, reading, morphology and history are kept distinct | Method record only; no textual/historical finding or religious verdict |
| [Voynich geometry](../voynich-geometric-patterns/README.md) | Redacted session record; image-level source evidence is unavailable in this route | Arithmetic is conditional; geometry, motif and historical claims remain unverified |
| [Adaptive diagnostics](../adaptive-diagnostics/README.md) | Synthetic fault model and declared observation assumptions | Phone/runtime stages were excluded; no production validation |

These observations are taken from the pinned route-index text, not from a fresh verification of the underlying results. They show a shared **decision problem**—whether support travels to a new use—while the proof obligations differ by evidence class. That is a descriptive synthesis, not evidence of a shared scientific mechanism.

## 4. Provisional context-shift record

For source-level R02, the following fields are a candidate checklist, not a score:

1. **Artifact identity:** source path, version/commit, author or origin as recorded, and transformations/redactions.
2. **Original claim and target:** what the source supports, for which object, population, model family, time window, or decision.
3. **Warrant class:** proof, exact computation, simulation, observed source, literature, proposal, method record, or attributed interpretation.
4. **Declared conditions:** assumptions, parameters, sampling frame, measurement process, timing, and known exclusions.
5. **Receiving use:** the new claim/decision and its target context.
6. **Shift vector:** which relevant dimensions changed (time, population/domain, setting, measurement, model, purpose, access, or source version).
7. **Transfer bridge:** proof that assumptions still hold, adjustment/derivation, close replication, or new validation. If none exists, status is NOT ESTABLISHED.
8. **Revalidation trigger:** conditions that invalidate reuse or require a fresh check.

A missing field is an uncertainty to resolve, not an invitation to fill it with inference. Not every field applies to every evidence class; for example, population transportability is not a valid test of a mathematical proof, while a proof's parameter domain and assumptions are.

## 5. Provisional finding and alternatives

**Finding (low confidence):** the route-level corpus supports an evidence-class-aware context-shift audit, but not one common numerical validity scale. The existing cross-lane-evidence-warrants lane already describes claim-to-warrant discipline; the incremental question here is the source-to-target change and the transfer bridge.

**Alternative:** the proposed fields may simply restate existing provenance and context-suitability guidance without adding practical value. R02 must test whether the checklist catches a concrete over-transfer or instead produces redundant metadata.

## 6. Next round and falsifiers

R02 should freeze a small sample before coding: at least one bounded mathematical claim, one prospective/source-timing record, one observation-design result, one synthetic diagnostic result, and one source-method/session record. Two readers should code the fields independently and log disagreement. The proposal weakens or closes if:

- the fields cannot be applied without forcing unlike evidence into one scale;
- a claim's intended reuse target cannot be stated precisely enough to compare contexts;
- all identified risks are already fully handled by existing route/index systems and the proposed checklist adds no detection value; or
- the source-level sample contradicts the route-index impression.

No R02 source-level coding or second-reader agreement is claimed in this round.
