# R01 — Typed warrants and claim boundaries across ARGO research

**Date:** 2026-11-28  
**Status:** EXPLORATORY DOCUMENTATION AUDIT / SESSION-DERIVED / NON-CANONICAL / NO INDEPENDENT REVIEW  
**Source snapshot:** Sangaa/ARGO-Research at commit 210ca5143df48b5dbc4784a2a1fecb94726495ff (tree 6e4fa2f8ca3774b8cf3c8368f36b2a1b7f59ac94)  
**Route:** [README](README.md) · [source manifest](source_manifest.json)

## 1. Research question

The research record contains mathematical derivations, finite certificates, literature screens, prospective observations, operational models, session retrospectives, and method proposals. Can they be connected by one common structure without treating those kinds of support as interchangeable?

The initial working intuition, “phenomenon → observation → claim,” failed as a universal description: an exact proof need not depend on an observed phenomenon, and a conversational-method record may explicitly contain no finding. R01 therefore tests the narrower candidate: **claim → typed warrant → inference rule → scope → unresolved remainder**.

## 2. Unit and scope

The unit is a route indexed as a top-level lane in the pinned root README, not an individual equation, code run, or paragraph in every round. There are 14 top-level lanes. Pascal-Singmaster is one top-level unit with six internal route families, not six additional top-level units. Proposed studies, screened G02/G03 candidates, and the supplemental Voynich source archive are classified separately so that a proposal or archive is not mistaken for an active result.

The snapshot contains 452 tracked blobs: 215 Markdown, 136 Python, 79 log, 19 JSON, one C++, one license, and one ignore file. R01 reads the root map, living-library index, and pinned route documents listed in the source manifest. It does not claim line-by-line revalidation of all blobs or independent reproduction of all certificates.

## 3. Codebook

Codes are descriptive, may co-occur, and are applied at route-index level.

- **D — deductive/formal:** proof, exact identity, or model-based derivation.
- **C — computational:** enumerations, scripts, certificates, or bounded numerical checks.
- **O — observation/outcome:** prospective forecast scoring, measurement, or observed system output.
- **L — literature/source:** published work, source texts, or other external records used in comparison.
- **R — report/provenance:** owner or session account, retrospective, or source-captured event.
- **P — proposal:** protocol or candidate whose execution/results are explicitly absent.
- **I — implementation/system report:** reported software, workflow, or operational behavior.

A code names the warrant used or preserved; it is not a quality grade. A script run is not automatically a proof, a report is not an independent observation, and an absent experiment is not a negative experimental result.

Candidate common record:

1. **Target and boundary:** what is asked and for which object, population, model, time, or conditions?
2. **Typed warrant:** what kind of support is offered?
3. **Inference bridge:** what reasoning connects that support to the result?
4. **Claim and scope:** exactly what follows, under which assumptions?
5. **Remainder:** what failed, remains unknown, or would falsify/reopen the claim?

The repository root already states a related claim format. R01 does not claim to have invented this practice. It asks whether a typed version can summarize unlike routes without flattening them.

## 4. Route-level comparison

| Route | Warrant types in its route record | Claim boundary / explicit nonclaim |
|---|---|---|
| Pascal-Singmaster and six internal route families | D, C, L | Fixed-shift result and certificates have parameter conditions; literature changes the novelty statement. The conjecture remains open; no human peer review is claimed. |
| Polygon lattice walks | D, C, L | Exact identities and bounded certificates support stated families and limits; no universal inverse classification or noisy recovery follows. Separate from Pascal-Singmaster. |
| Information need and price feedback | L, D, P | Literature and identifiability analysis close present experiments as NO-GO; no participant study, price data, causal effect, or broad novelty result. |
| Latent failures, request capture, fulfillment | D, C, P | Identified counts and confidence sets depend on cohort, capture, linkage, and probability assumptions; no operational dataset or field validation. |
| Robust berth buffers | D, C, L | Guarantees are within fixed-order and bounded-uncertainty models; finite certificates check bounded cases, not operational performance or novelty. |
| Gold market | O, C, R, P | Frozen prospective baseline and source timing govern scores; one global miss establishes neither skill nor learning, Egypt is unscored, and no empirical weight advantage is established. |
| Qur'an-first tadabbur | R, source-text method, P | Records a study method and attributed hypotheses; no textual/historical finding, exegesis, or religious ruling is established. |
| THOTH longitudinal self-audit | R, C (selected records) | Selected retrospective episodes do not establish complete history, persistent transfer, model-weight change, or capability certification. |
| THOTH vision and perception | R, L | Separates session report, text, interpretation, and scientific evidence; no new eye-tracking study, independent replication, or comprehensive enumeration. |
| In-work experience evidence capture | P, protocol/source design | Defines a proposed pilot; no live receipt, execution, independent review, or deployment result. |
| Voynich geometric-pattern exploration | R, L, C (conditional arithmetic) | Secondary-source descriptions and conditional arithmetic do not establish image-level counts, historical meaning, or a manuscript solution. |
| Matrix regression range scoping | I, R, derived analysis | One reported failure motivates a possible diagnosis; no minimal reproduction, independent validation, or checker change is claimed. |
| Temporary resource augmentation | D, C, L | Exact conservation and integer-feasibility calculations are separate from novelty; the exact puzzle has prior art and the literature screen is bounded. |
| Container-yard retrieval order | L, D (identifiability/model comparison), P | Bounded prior-art/identifiability screen closes the proposed experiment for now; no yard data, simulation, measured advantage, or proof every formulation is known. |

### Separate status classes

- **Two proposed dialogue/method studies:** conversation-context filtering and Mysterious Mirror are proposals, not approved deployments or result-bearing experiments.
- **Two screened candidates:** G02 and G03 are prior-art/identification gates, not active experiments. NO-GO/HOLD does not mean every question in those domains is exhausted.
- **One supplemental archive:** voy nich-geometry is a byte-preserving source archive for the active Voynich lane, not an additional independent result.
- **Pascal subroutes:** its route map separates the referee result, R09–R23 main derivation, spectral work, geometry, literature/reviews, and tools. They are not one proof pipeline.

## 5. Findings

1. **One generic observation chain does not fit all routes.** Formal proof, bounded computation, prospective scoring, literature records, and conversation capture have different warrant rules. Calling all of them “observations” would erase distinctions the repository preserves.
2. **A typed claim-to-warrant structure can index all 14 top-level routes at this documentation level.** Each route can be summarized by target, warrant, inference bridge, scope, and unresolved remainder. This is a route-map fit, not validation of underlying claims.
3. **The commonality is procedural, not substantive.** The routes do not share one mathematical object, causal mechanism, data source, or domain theory. Several explicitly say they are independent.
4. **Non-results belong in the same record structure.** NO-GO, no experiment, no data, bounded computation, unvalidated report, and open novelty are distinct states; they must not be collapsed into “failed research” or “positive finding.”
5. **Repository-selection effect is a live alternative explanation.** The root guidance already requires claim scope, evidence, limitation, and evidence class. Seeing these across indexed routes is partly expected by design. R01 does not establish that the frame improves accuracy, transfer, or review.

## 6. Current answer and limits

The answer is **provisionally yes as a navigation and audit schema, no as a shared evidentiary method**. The common denominator is a *typed warrant attached to a scoped claim*, while warrant standards remain domain-specific.

This is a new pinned cross-lane audit artifact for this repository snapshot, not a claim of scientific novelty. Counts and classifications are manual readings of route indexes, not a blind or independently replicated content analysis. No theorem, dataset, forecast, participant study, or operational intervention was rerun in R01.

## 7. Falsification and next round

R02 should challenge this schema before anyone uses it as a house-wide rule:

- Select a stratified sample from the 14 routes: a proof, computation-led result, prospective record, source-based NO-GO, and method-only record.
- Have at least two readers independently fill the five slots from pinned source documents without seeing this R01 coding.
- Record disagreement and cases requiring another field; do not resolve disagreement by silently broadening “warrant.”
- Falsify the schema if readers cannot reconstruct a route’s claim and limits without collapsing evidence types, or if the same slot means incompatible things across warrant classes.
- Only after that test, consider a modest controlled comparison of review quality or error detection. Do not infer causal benefit from this corpus audit.

R02 is a proposal, not an assigned external review or a result.

## Provenance

The source snapshot and route-index blob IDs are in [source_manifest.json](source_manifest.json). Status and limits reflect the records at that snapshot; they are not new independent validation.
