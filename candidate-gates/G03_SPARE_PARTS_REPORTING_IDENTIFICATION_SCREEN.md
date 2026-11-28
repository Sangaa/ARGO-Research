# G03 — Spare-parts warranty demand and the observation process (screening hold)

**Disposition:** `HOLD — IDENTIFICATION / PRIOR-ART GATE ONLY`  
**Research lane:** not opened.  
**Novelty:** not claimed. This screen does not establish that the exact question is new or already published.

## Candidate and decision boundary

HORUS proposed a question after G01 and G02 were closed: do reporting delay and stockout-related censoring distort spare-parts demand inferred from warranty claims and fulfilled transactions?

The screen narrowed that broad question. The only potentially distinct empirical question is whether **a customer's or service center's information about likely part availability changes the probability or timing of the first failure notification or registration, before a formal part request enters the inventory system**.

That event is separate from a registered request waiting for stock, repair waiting for stock, and an administrative warranty claim submitted after repair. A stockout does not censor demand when the unfilled request is reliably recorded as a backorder. It may hide unmet need only when the observation process loses the request or the failure itself.

The operational decision motivating the screen is estimating the need for one non-substitutable warranty-covered part over a fixed replenishment horizon. Physical failure-generated need and the later transaction or replenishment date are different quantities.

## Proposed event record

The following dates would have to remain separate:

1. equipment in-service date;
2. physical failure occurrence and independent detection;
3. customer discovery of the failure;
4. first customer notification;
5. service-center registration;
6. formal part request;
7. stock/availability state and what the actor was told;
8. repair start and completion;
9. warranty claim submission/administrative posting;
10. part fulfillment and data-extraction cutoff.

Required covariates include part and equipment model, installed-base exposure, warranty eligibility, failure severity, location/service center, customer type, prior maintenance, inventory snapshots, backorders, substitutions, replenishment events, and the communication showing actual or perceived availability.

A candidate estimand for a later, separately authorized study is the difference in probability of a first notification within a fixed horizon under credible availability versus unavailability information, among independently identified failures. This is only a proposed estimand. It is not identified from completed claims alone.

## Repository and subject boundary

This is an after-sales parts-demand measurement topic. It is distinct from the repository's Pascal/Singmaster and polygon-walk mathematics, container-yard retrieval order (G01), outbound waterway sequencing (G02), and the fixed-sequence berth-buffer lane. The screen consulted the candidate-gate register; no new active lane or topic folder was created.

The owner's earlier practical framing linked model sales, installed population, warranty period, supplier stock and lead time. That is motivation supplied by the owner, not a result or a novelty claim. HORUS proposed G03 in a separate ChatGPT conversation, title `HORUS - HO281126164801`, conversation ID `6b0ae942-395c-83ea-8053-82584930bcca`. This is a separate conversation, not evidence of a separate human, model provider, or peer reviewer.

## Targeted prior-art screen

| Source | Established overlap relevant to G03 | Screen limit |
|---|---|---|
| Arnold, R., Chukova, S., & Hayakawa, Y. (2020). “Delayed Reporting of Faults in Warranty Claims.” *IEEE Transactions on Reliability*, 69(4), 1178–1194. DOI [10.1109/TR.2019.2957503](https://doi.org/10.1109/TR.2019.2957503). | The paper models nonfatal faults accumulating before simultaneous report/repair; reporting is a stochastic process dependent on the fault-generating process. Its abstract describes extensions and estimation on simulated and automotive warranty data. This is the closest located precedent for dependent failure/report observation. | Bibliographic record and abstract checked; full mathematical model not audited. Inventory state or availability-information exposure was not established as a modeled variable from the material reviewed. |
| Babakmehr, M. et al. (2024; first published 25 September 2023). “Data-driven framework for warranty claims forecasting with an application for automotive components.” *Engineering Reports*, 6(5), e12764. DOI [10.1002/eng2.12764](https://doi.org/10.1002/eng2.12764). | Models warranty-data maturation, covariate-dependent reporting delay, and administrative lag from repair to claim entry; uses a Cox model for reporting delay. | Publisher full text reviewed for relevant reporting-delay sections; no complete replication or independent source-data access. Its delay is anchored after repair, so it does not by itself answer whether stock information changes first notification. |
| Jain, A., Rudi, N., & Wang, T. (2015). “Demand Estimation and Ordering Under Censoring: Stock-Out Timing Is (Almost) All You Need.” *Operations Research*, 63(1), 134–150. DOI [10.1287/opre.2014.1326](https://doi.org/10.1287/opre.2014.1326). | Estimates demand under inventory-censored sales and studies how stockout timing informs ordering. | INFORMS publisher abstract checked. The setting is inventory demand learning, not first notification of a physical warranty failure. |
| Amniattalab, A., Frenk, J. B. G., & Hekimoğlu, M. (2023). “On spare parts demand and the installed base concept: A theoretical approach.” *International Journal of Production Economics*, 266, 109043. DOI [10.1016/j.ijpe.2023.109043](https://doi.org/10.1016/j.ijpe.2023.109043). | Connects installed base, sales, usage, failures and spare-parts demand through a stochastic life-cycle model. | Publisher metadata/abstract checked; full model not audited in this screen. |
| Vodenicharova, M. S., & Genova, Y. (2025). “The Role of Spare Parts Supply Chains in the Success of New Computer Technology Products.” *Logistics*, 9(4), 148. DOI [10.3390/logistics9040148](https://doi.org/10.3390/logistics9040148). | Uses operational warranty-service requests and describes missed service deadlines when the needed part is unavailable at the time of the request. It supports a downstream stockout-to-service-delay pathway. | Publisher full text checked. The study starts from submitted requests and does not establish stock-related suppression of first failure notification. |

The search was targeted and bounded, not systematic. It surfaced strong precedents for dependent reporting, warranty-data maturation, censored demand, installed-base spare demand and stock-caused service delay. It did **not** establish whether a prior study already models availability-information effects on first notification/registration. Not finding that exact phrase is not evidence of novelty.

## Joint review and correction history

HORUS's first G03 memo proposed a broad combined demand-distortion question and recommended a prior-art/data screen. TOTO's targeted search surfaced Arnold et al. (2020), a closer dependent-reporting precedent than the first memo had identified. TOTO also checked publisher material for the 2025 after-sales service study. The second HORUS review accepted that the earlier screen had underweighted dependent reporting.

The joint review added two key distinctions:

- actual stock and perceived availability are not interchangeable; the proposed behavior requires evidence that the customer/service center knew or believed a part was unavailable;
- physical failure, first notification, registration, part request, repair and claim posting must not be collapsed into a single “report” date.

HORUS revised the status to `HOLD`, not GO for experiments. It judged a novel mathematical mechanism **not established**, a distinct empirical question **plausible**, and identification/data availability **not established**.

## Main identification failure

Ordinary completed-claim and fulfillment records do not show failures that never generated a recorded notification or request. Also, high failure incidence can both increase notification volume and deplete inventory, so a correlation between stockouts and reporting is not a causal effect.

A defensible future study would need, at minimum:

- a failure denominator independently detected before the part-availability exposure;
- timestamped first discovery, notification, registration, request, repair, claim and fulfillment events;
- historical stock records plus the actual availability information communicated to the customer or service center;
- a justified causal identification design that separates availability information from failure severity, workload and inventory depletion.

A randomized or quasi-experimental design is only a future possibility. No field intervention is proposed or authorized here. Synthetic data cannot establish that the mechanism occurs in practice.

## Decision and reopen gate

**HOLD at identification and full-text prior-art screening; NO-GO for experimental development now.**

Reopen only if both conditions are met:

1. a full-text comparison shows that the closest dependent warranty-reporting models do not already cover the availability-information effect being asked about; and
2. a lawful, accessible source can independently identify failures, information exposure and the event chronology needed to estimate the proposed effect.

If either condition fails, close G03. Do not rescue it by adding a forecasting algorithm, treating unfulfilled units as missing by default, or equating part unavailability with customer awareness.

## Evidence classes and unperformed work

- Literature metadata/abstracts and selected publisher text: **SOURCE REVIEWED / BOUNDED**.
- G03's event model, estimand and reopen gate: **PROPOSED / UNVALIDATED**.
- Operational effect, causal relation, model result, dataset feasibility and novelty: **UNAVAILABLE / UNESTABLISHED**.
- No company/customer dataset was accessed; no simulation, estimation, field study, experiments or tests were run.
- No human peer review occurred. HORUS's contribution was a second analysis in a separate ChatGPT conversation, not an independent external review.
