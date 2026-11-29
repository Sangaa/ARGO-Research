# ARGO Hadith / Reported-Saying Evidence Analysis Project Candidate — 2026-09-09

Status: `USER-SCOPED PROJECT CANDIDATE / NOT CANONICAL / NOT IMPLEMENTED`
Owner Scope: `USER`
Purpose: Preserve the project concept discussed during Quran tadabbur training.

## 1. Goal

Build a transparent research system that can ingest large corpora of hadith/reported sayings from multiple Islamic traditions and analyze them without treating inherited authenticity labels or ARGO itself as unquestionable authority.

The user’s stated aim is not blanket destruction of hadith. The aim is to reduce inherited distortion, re-open evidence to public examination, and support movement toward Quran-centered tawhid through transparent analysis.

## 2. Required Corpus Preservation

For every report preserve where available:

- exact wording;
- collection/source;
- tradition/school provenance;
- manuscript/edition metadata if available;
- chain/isnad;
- narrator identities;
- wording variants;
- chronology/date estimates;
- geographic/transmission context;
- source confidence and gaps.

Never merge variants into one normalized text without preserving the originals.

## 3. Analysis Layers

Proposed pipeline:

`NORMALIZED CORPUS`
→ `VARIANT FAMILIES`
→ `ISNAD / NARRATOR GRAPH`
→ `CHRONOLOGY / PROVENANCE`
→ `QURAN-CONSISTENCY LAYER`
→ `MATN CONTRADICTION ANALYSIS`
→ `LINGUISTIC / ETHICAL / SEMANTIC FEATURES`
→ `STYLOMETRIC CLUSTERING`
→ `INTERPOLATION / WORDING-ACCRETION CANDIDATES`
→ `EVIDENCE REPORT`

## 4. Quran Baseline

For this user-scoped project, the Quran is the primary reference baseline for matn-level consistency analysis.

The system must distinguish:
- direct contradiction with explicit Quranic text;
- tension with a current ta'wil;
- ambiguity;
- compatibility;
- no relevant Quranic comparator.

It must not silently equate user/ARGO ta'wil with explicit Quranic text.

## 5. Stylometry / Authorship Caution

Reports attributed to one historical speaker can be clustered by linguistic/style signatures, but stylometry is probabilistic only.

Multiple clusters may suggest:
- multiple transmitters/redactors;
- topic/register effects;
- paraphrase;
- oral-transmission variation;
- later editorial layers;
- or potentially multiple underlying voices.

Stylometry alone cannot prove the true historical speaker, especially for short orally transmitted texts.

## 6. Narrator Analysis

Do not reduce narrators to inherited labels such as `ثقة/ضعيف` as final inputs.

Measure observable patterns where data allows:
- unique additions associated with a narrator;
- topics disproportionately transmitted through that narrator;
- wording shifts after entering that narrator’s chain family;
- contradictions with independent paths;
- late-appearing doctrinal or legal phrases;
- network dependence and common-source structure.

Inherited rijal judgments remain evidence objects to compare, not automatic truth.

## 7. Output Model

Avoid automated binary verdicts such as `AUTHENTIC/FABRICATED` as the primary result.

Prefer explainable evidence grades, e.g.:
- `STRONGLY SUPPORTED`
- `SUPPORTED WITH LIMITATIONS`
- `MIXED / CONTESTED`
- `TEXTUALLY ANOMALOUS`
- `PROVENANCE GAP`
- `LATE-WORDING CANDIDATE`
- `QURAN-CONFLICT CANDIDATE`
- `INSUFFICIENT EVIDENCE`

Every result must display why.

## 8. Transparency / Anti-Priesthood Governance

ARGO must never become a new religious authority or “digital priest.”

Every conclusion must expose:
- evidence used;
- missing evidence;
- source chains;
- wording families;
- assumptions;
- competing interpretations;
- confidence;
- what new evidence would change the conclusion.

Any person should be able to challenge ARGO’s result. If a missing chain, overlooked report, stronger Quranic comparator, linguistic correction or better historical evidence changes the result, ARGO must revise it openly.

Core principle:

`ARGO DOES NOT ASK TO BE BELIEVED; ARGO ASKS ITS EVIDENCE TO BE REVIEWED.`

## 9. Anti-Bias Boundary

The project must not begin with either of these conclusions:
- `all inherited hadith is false`;
- `all reports authenticated by inherited authorities are true`.

Both are hypotheses to be tested report-by-report and family-by-family.

## 10. Intended Public Value

The proposed value is to make religious evidence inspectable by specialists and non-specialists alike. Expertise remains valuable, but authority should be exercised through evidence that can be inspected and challenged rather than through an inaccessible claim of specialist monopoly.

## 11. Governance Status

This is a captured user-scoped project candidate only. It has not been designed, implemented, validated, promoted or authorized as a canonical ARGO project.
