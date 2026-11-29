# MARKET FAILURE-SIGNAL & OPPORTUNITY MINING METHOD — CANDIDATE

Transaction: `RTX-2026-09-21-ARGO-MARKET-FAILURE-SIGNAL-METHOD-CANDIDATE-001`

Status: `SESSION-DERIVED / NON-CANONICAL / RESEARCH-METHOD CANDIDATE / REQUIRES VALIDATION`

Authority boundary:
- Created from Human Authority direction in the 2026-09-21 product-comparison session.
- Records a reusable research-method candidate only.
- Does not promote itself into ARGO canonical knowledge.
- Does not activate THOTH, HORUS, MAAT, or HERMUZ automatically.
- Does not authorize main mutation, product development, procurement, or market launch.

## 1. Origin

This candidate was derived from a consumer-product study of a home IPL device in Egypt.

The key learning signal was not the device verdict itself. It was the analytical pattern:

`RAW MARKET SIGNAL → COMPETING CAUSAL EXPLANATIONS → DENOMINATOR CHECK → SOURCE-LAYERED EVIDENCE → DEFECT/FRICTION EXTRACTION → OPPORTUNITY MODEL → VALIDATION`

The triggering observation was a high visible count of used devices. The analysis demonstrated that raw listing counts alone could not establish product failure because multiple alternative explanations existed, including:
- installed-base size;
- impulse purchase;
- routine abandonment;
- reseller/new-stock contamination;
- duplicate listings;
- model-age effects;
- category-level resale behavior.

This converted a simple comparison into a reusable market-research method.

## 2. Research Goal

Use public market evidence to identify:

1. genuine unmet customer needs;
2. recurring defects and friction in existing products;
3. misleading apparent signals that must not be overinterpreted;
4. opportunity gaps suitable for product or software design;
5. features whose demand is supported by evidence rather than intuition;
6. segments where competitors systematically under-serve users;
7. risks that should be avoided in a new product;
8. hypotheses that can be tested before expensive development.

## 3. Core Scientific Principle

Never treat frequency as causality.

A visible complaint, return, resale listing, uninstall, low rating, support request, or feature request is a signal, not a conclusion.

For every market signal:

`OBSERVATION != CAUSE`

Require competing hypotheses.

Example:

Observation:
`Many used units are listed for resale.`

Possible hypotheses:
- H1: poor effectiveness;
- H2: difficult adherence;
- H3: large installed base;
- H4: high impulse-purchase rate;
- H5: high trader/reseller participation;
- H6: strong upgrade cycle;
- H7: seasonal demand;
- H8: counterfeit or grey-market distortion.

The method must attempt to falsify each material hypothesis before converting the observation into a product requirement.

## 4. Evidence Layers

Evidence should be tagged by provenance and weight.

### L0 — Direct measured / official primary evidence
Examples:
- clinical or technical studies;
- product manuals;
- official specifications;
- standards/certifications;
- published API/runtime documentation;
- measured performance;
- audited failure reports;
- verified telemetry where legally and ethically available.

### L1 — Independent structured evidence
Examples:
- peer-reviewed comparative studies;
- laboratory reviews;
- independent benchmarks;
- consumer-organization testing;
- large-scale reputable surveys.

### L2 — Market behavior evidence
Examples:
- used-market listings;
- price decay;
- stock-outs;
- return/repair patterns;
- app-store rank/retention indicators;
- support forum frequency;
- marketplace availability;
- reseller density.

### L3 — User-experience evidence
Examples:
- long-form reviews;
- Reddit/forum discussions;
- app reviews;
- complaint communities;
- product Q&A;
- social posts with detailed usage histories.

### L4 — Seller/marketing evidence
Examples:
- product claims;
- retailer reviews;
- influencer/sponsored content;
- feature pages.

L4 may generate hypotheses but should not independently verify strong claims.

## 5. Denominator Rule

Never compare raw event counts when population exposure differs.

Preferred measures include:

`Complaint Rate = Valid Complaints / Estimated Active Users`

`Resale Pressure = Unique Used Listings / Estimated Installed Base`

`Failure Rate = Verified Failures / Units Exposed`

`Feature Demand Rate = Independent Feature Requests / Relevant User Population`

`Defect Severity Index = Frequency × User Impact × Persistence × Switching Cost`

If the denominator is unavailable:
- mark the rate as unavailable;
- do not manufacture a pseudo-rate;
- use bounded qualitative language;
- search for proxy denominators such as sales rank, review volume, download estimates, unit shipment disclosures, market share, or active-user estimates;
- preserve uncertainty.

## 6. Market-Signal Hygiene

Before counting a market signal, normalize it.

For resale/listing data:
- deduplicate repeated ads;
- separate used from new/open-box/reseller stock;
- separate model variants;
- remove keyword collisions;
- record listing age;
- record seller type where inferable;
- distinguish sold/completed listings from active listings when possible;
- track price vs new price;
- note remaining warranty;
- note stated reason for sale;
- avoid assuming seller statements are independently verified.

For reviews:
- deduplicate copied text;
- separate verified purchase where available;
- distinguish first-impression reviews from long-term reviews;
- record usage duration;
- identify incentivized/sponsored reviews;
- separate product defect from misuse, logistics, seller, and support complaints.

For software:
- separate product crash from network outage, OS incompatibility, account problem, billing, UX friction, missing feature, and user misunderstanding;
- distinguish version-specific defects from persistent architecture-level defects;
- normalize by platform/version/user count where possible.

## 7. Defect Taxonomy

Each negative signal should be classified rather than pooled.

Suggested classes:

- `CORE_EFFECTIVENESS`
- `RELIABILITY`
- `PERFORMANCE`
- `USABILITY`
- `ONBOARDING`
- `WORKFLOW_FRICTION`
- `COMPATIBILITY`
- `SAFETY`
- `PRIVACY`
- `COST`
- `MAINTENANCE`
- `SUPPORT`
- `DOCUMENTATION`
- `DISCOVERABILITY`
- `FEATURE_GAP`
- `INTEGRATION_GAP`
- `PORTABILITY`
- `ACCESSIBILITY`
- `TRUST / CLAIM-CONSISTENCY`
- `ADHERENCE / ROUTINE BURDEN`
- `SELLER / DISTRIBUTION`
- `COUNTERFEIT / SUPPLY-CHAIN`
- `UNKNOWN`

Do not collapse all dissatisfaction into "bad product."

## 8. User-Need Extraction

Convert defects into explicit need statements.

Format:

`Observed Friction → User Consequence → Latent Need → Candidate Capability`

Example:
`users abandon a repeated manual routine → desired result is not sustained → users need lower-adherence burden → candidate automation/reminder/scheduling/adaptive workflow`

For software:
`users repeatedly export data manually → workflow delay/error → need interoperable transfer → candidate API/export/sync capability`

The transformation from complaint to feature is an inference and must remain marked as such until validated.

## 9. Opportunity-Gap Matrix

For each candidate capability record:

| Field | Meaning |
|---|---|
| Problem | Evidence-backed user friction |
| Population | Who experiences it |
| Frequency | How often observed |
| Severity | Consequence when it occurs |
| Existing competitor response | How current products address it |
| Residual gap | What remains unresolved |
| User workaround | What users do today |
| Switching cost | Cost of changing solution |
| Willingness signal | Evidence users value a fix |
| Technical feasibility | Can we build it |
| Differentiation durability | How easy it is to copy |
| Evidence confidence | VERIFIED / PARTIAL / INFERRED / UNAVAILABLE |
| Falsifier | What evidence would disprove the opportunity |
| Candidate experiment | Cheapest useful validation |

## 10. Competitive Defect Mining

Do not study competitors only by feature comparison.

For each competitor, build four parallel maps:

### A. Capability Map
What the product can do.

### B. Failure/Friction Map
Where users struggle.

### C. Workaround Map
How users compensate.

### D. Abandonment/Switching Map
Why users stop, resell, uninstall, cancel, or move to alternatives.

The high-value design opportunities often live in the intersection:

`RECURRING DEFECT + HIGH USER IMPACT + WEAK COMPETITOR RESPONSE + FEASIBLE FIX`

## 11. Feature-Request Mining

Feature requests should be grouped by underlying job-to-be-done, not wording.

Example:
- "add PDF export"
- "send report by email"
- "download history"
- "share result"

May belong to one underlying need:
`portable/shareable output`

This prevents building four features when one capability can satisfy the latent requirement.

Preserve original phrases as evidence; semantic grouping is a separate analytical layer.

## 12. Contradiction Analysis

Explicitly search for evidence against the dominant narrative.

For every apparent market problem ask:
- Are satisfied users simply less vocal?
- Is the complaint tied to one version/model?
- Is the issue caused by misuse?
- Does a competing product show the same complaint rate?
- Is the problem already fixed?
- Are high complaint counts explained by market share?
- Is resale caused by successful completion rather than failure?
- Are reviews dominated by a geography or demographic not relevant to the intended market?

Record contradictions. Do not average them away.

## 13. Price and Value Analysis

Price should be evaluated against delivered value and uncertainty.

Useful measures:
- new price;
- used price;
- resale retention;
- repair/maintenance cost;
- subscription cost;
- consumables;
- time cost;
- learning/adherence cost;
- support burden;
- switching cost;
- total cost of ownership.

A cheaper product may be economically worse if it creates high workflow cost.
A premium product may be poor value if its extra price buys little additional utility.

## 14. Market-Readiness Output

The method should produce five separate outputs, not one vague verdict:

1. `MARKET FACTS`
2. `USER PAIN MAP`
3. `COMPETITOR GAP MAP`
4. `PRODUCT OPPORTUNITY CANDIDATES`
5. `VALIDATION PLAN`

A sixth optional output is:

6. `DO-NOT-BUILD / FALSE-OPPORTUNITY LIST`

This preserves failed hypotheses and prevents rediscovering attractive but unsupported ideas.

## 15. Product-Building Loop

Recommended loop:

`MARKET OBSERVATION`
→ `NORMALIZE SIGNAL`
→ `CLASSIFY PROBLEM`
→ `GENERATE COMPETING CAUSES`
→ `SEARCH FOR DENOMINATOR`
→ `COLLECT MULTI-LAYER EVIDENCE`
→ `FALSIFY / DOWNGRADE HYPOTHESES`
→ `EXTRACT USER NEED`
→ `FORM OPPORTUNITY CANDIDATE`
→ `CHEAPEST-FALSIFIER TEST`
→ `PROTOTYPE`
→ `USER TEST`
→ `MEASURE OUTCOME`
→ `REVISE / KILL / ADVANCE`

Do not proceed from review mining directly to full implementation.

## 16. Software-Specific Extension

For software and digital products, mine:

- app-store reviews by version;
- GitHub issues/discussions where public and relevant;
- changelogs;
- support forums;
- incident pages;
- feature-request boards;
- uninstall/cancellation reasons if legitimately available;
- API pain points;
- integration complaints;
- performance benchmarks;
- accessibility complaints;
- privacy concerns;
- pricing-plan friction;
- migration stories;
- user-created scripts/workarounds;
- repeated manual steps;
- data-lock-in complaints;
- competitor-switch narratives.

Special signal:
`USER-BUILT WORKAROUND = POSSIBLE UNMET PRODUCT REQUIREMENT`

Repeated spreadsheets, scripts, browser extensions, manual copy/paste, unofficial APIs, or community patches can be stronger opportunity signals than explicit feature requests.

## 17. Knowledge-Base Structure

A future market-intelligence knowledge base should preserve:

### Entity
Product / software / competitor / version / geography / segment.

### Evidence Unit
Source, date, quote/observation, provenance, confidence, population, version, region.

### Problem Unit
Normalized defect/friction class.

### Need Unit
Underlying user need.

### Opportunity Unit
Candidate capability/product response.

### Relationship Types
- `EVIDENCE_SUPPORTS_PROBLEM`
- `EVIDENCE_CONTRADICTS_PROBLEM`
- `PROBLEM_AFFECTS_SEGMENT`
- `PROBLEM_IMPLIES_NEED`
- `NEED_MOTIVATES_CAPABILITY`
- `COMPETITOR_ADDRESSES_NEED`
- `COMPETITOR_FAILS_TO_ADDRESS_NEED`
- `WORKAROUND_SIGNALS_NEED`
- `EXPERIMENT_VALIDATES_OPPORTUNITY`
- `EXPERIMENT_FALSIFIES_OPPORTUNITY`

This keeps raw market evidence separate from product-design interpretation.

## 18. Evidence Status Vocabulary

Use:
- `VERIFIED`
- `PARTIALLY VERIFIED`
- `OBSERVED`
- `SUPPORTED`
- `INFERRED`
- `ASSUMED`
- `UNAVAILABLE`
- `CONTRADICTED`
- `FALSIFIED`
- `UNRESOLVED`

Never silently upgrade one state to another.

## 19. Research Quality Gates

Before recommending a product opportunity, require:

- at least two materially independent evidence channels where practical;
- explicit denominator status;
- competitor baseline;
- contradiction search;
- affected population definition;
- geography/version/time relevance;
- confidence label;
- falsifier;
- cheapest next validation;
- source provenance.

For high-cost development, add direct user validation before build authorization.

## 20. Example Transfer Beyond Consumer Products

### Logistics / Operations
Raw signal:
`Vendor X has many delayed shipments.`

Required normalization:
`delays / shipments handled`, by customer, lane, cutoff, season, carrier, factory and delay cause.

Potential product opportunity:
software that detects pre-cutoff risk, missing-document patterns or recurring vendor failure modes.

### SaaS
Raw signal:
`competitor has many complaints about reporting.`

Decompose:
speed, export format, data freshness, filtering, sharing, auditability, permissions.

Opportunity:
build only the residual high-value gap supported by evidence.

### Mobile App
Raw signal:
`users request offline mode.`

Investigate:
network reliability, travel use, privacy, latency, data cost, field operations.

Possible requirement may be caching or queued sync rather than full offline architecture.

## 21. Candidate Method Name

Working name:

`ARGO MARKET FAILURE-SIGNAL & OPPORTUNITY MINING METHOD (MFSOM)`

Alternative descriptive name:

`EVIDENCE-GUIDED MARKET GAP MINING`

Naming is not canonical and may be revised later.

## 22. Validation Plan for This Method

This candidate should not be promoted from one IPL study.

Recommended validation:

1. Apply to at least one software product category.
2. Apply to at least one physical product category unrelated to IPL.
3. Apply to one operational/service domain.
4. Freeze initial opportunity predictions before deeper research.
5. Compare predicted gaps with later direct user interviews or measurable market evidence.
6. Record false positives and false negatives.
7. Test whether denominator/contradiction gates materially improve decisions versus naive review counting.
8. Have an independent review assess overfitting, source bias and causal overreach.

Only after cross-domain reuse and validation should canonical promotion be considered.

## 23. Current Disposition

`EXPERIENCE CAPTURED = YES`

`REUSABLE RESEARCH-METHOD CANDIDATE = YES`

`CROSS-DOMAIN VALIDATION = NOT YET PERFORMED`

`CANONICAL ARGO KNOWLEDGE = NO`

`THOTH ACQUISITION = NO`

`HORUS META-ANALYSIS = NOT YET REQUESTED`

`MAAT GOVERNANCE REVIEW = NOT YET REQUESTED`

`MAIN MUTATION = NO`

## 24. Transferable Insight

The main strategic value is not merely better product comparison.

The method can turn competitor weakness into structured product intelligence:

`COMPETITOR FAILURE EVIDENCE + USER WORKAROUNDS + UNSERVED NEEDS + TECHNICAL FEASIBILITY → VALIDATABLE PRODUCT OPPORTUNITIES`

Used correctly, one research process can simultaneously:
- reduce purchase risk;
- learn the market;
- reveal customer pain;
- generate product requirements;
- expose competitor weaknesses;
- prevent unsupported feature building;
- create a reusable market knowledge base;
- improve future product positioning.

The method must remain evidence-led. Competitor defects are not requirements until the underlying user need and market value are validated.
