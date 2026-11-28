# Experience reuse and errors — information need and price feedback

**Status:** session-derived experience candidates, non-canonical, not independently validated.  
**Scope:** This lane only; retain the original round records and errors.

## Reusable experience candidates

Before designing an experiment around a conceptual representation, follow the closest formal paper’s cited lineage. Read the direct predecessor where access permits, and inspect whether the later paper explicitly describes what it inherited and what assumption it relaxed. A lineage check can close a broad novelty claim more efficiently than expanding keyword searches alone.

Keep three evidential questions separate:

1. Is the representation/formalism already published?
2. Does a model predict human information acquisition or stopping?
3. Does that prediction outperform fair alternatives on held-out evidence?

Evidence for one level does not establish the next. A model combination is not a novel theory merely because its components were studied in separate papers.

A strong baseline must receive the same goal structure, evidence, beliefs, query reliability, costs, constraints and decision horizon. If the baseline omits a known goal formula, apparent advantage may be caused by unfair comparison. If a decision score differs only because it uses a different objective or approximation, describe that difference directly rather than calling it a new behavioral mechanism.

## Errors and corrections preserved

**Error risk 1:** We entertained the broad “need as a relation between goals and knowledge” as a possible novelty direction before resolving the formal framework’s 2019 predecessor. The 2024 Cambridge article identifies itself as an extension of that work and directly covers goal-relative missing information and multiple achievement routes.

**Correction 1:** Close broad novelty claims at the scope already covered; do not infer absence from a bounded search.

**Error risk 2:** A comparison could have favored the proposed logical model by giving the EVSI baseline less structure, or by treating a usefulness score as a human stopping mechanism. The full decision-model framing can encode a logical goal function; this shows representational capacity, not equivalence of all scores or human behavior. A stopping account alone also does not specify which query a person chooses next.

**Correction 2:** Require a predeclared, fair, conflicting prediction under identical decision inputs before proposing a human experiment. No such contrast was derived in R09; the current model-comparison and price-disclosure experiments are closed as NO-GO / NO EXPERIMENT on present evidence. Reopen only with new evidence that satisfies the gate.

These corrections do not imply all applications are known or useless. HORUS was a separate cloud ChatGPT conversation, not an external human reviewer. No experiment or human validation occurred.

## Source pointers

- [R08 predecessor and stop gate](R08_PRIOR_ART_2019_LINEAGE_AND_STOP_GATE.md)
- [R09 follow-on and model-identifiability gate](R09_FOLLOW_ON_AND_IDENTIFIABILITY_GATE.md)
- Springer 2019: https://link.springer.com/chapter/10.1007/978-3-030-33792-6_8
- Cambridge 2024: https://www.cambridge.org/core/journals/knowledge-engineering-review/article/usefulness-of-information-for-achieving-goals-with-disjunctive-premises/CA57FF08629B6CDD5B61F7C73BC8BFB1
- University of Trento IRIS, health-dialogue 2020: https://iris.unitn.it/handle/11572/330515
- SCITEPRESS, education 2026 full paper: https://www.scitepress.org/Papers/2026/144794/144794.pdf
- Earlier citation-drift correction remains in R04/R05 and prior Git history; this file does not replace it.


## R49–R50 reuse record

- **Time:** 2026-11-28T19:40:26+02:00
- **Actor/session:** TOTO work; exact provider conversation/session ID unavailable (SESSION_ID=UNKNOWN).
- **Prior source read:** this lane's README and R09 at source revision 64354531248f19a990a79d3256a7cc3541ccccf3; R09's current experiment boundary and fair-prediction gate were checked before adding R49–R50.
- **Applied:** kept the delay-feedback recurrence as a bounded mathematical follow-up; did not reopen the closed price-disclosure study or present the toy model as a model of real prices or people. Added a direct delay-difference prior-art check and marked the threshold as established by Levin–May (1976).
- **Observed outcome:** R49/R50 records and finite probes were added on a stacked draft branch; no data or participant experiment were run. The research PR is unmerged; no empirical improvement or canonical learning claim follows.
- **Status/limits:** retrieved and applied by authored report; no independent source-use audit. HORUS review was an internal analytical-agent review, not a separate cloud session or human peer review.

## R51 reuse record

- **Time:** 2026-11-28T19:48:50+02:00
- **Actor/session:** TOTO work; exact provider conversation/session ID unavailable (SESSION_ID=UNKNOWN).
- **Prior sources read:** R49/R50 reports at revision cca3c30ee2ce93cbb0b8c3054b2c7ee4731e44fe and the R09 gate at PR #61 head 64354531248f19a990a79d3256a7cc3541ccccf3.
- **Applied:** carried forward the boundary between a toy mathematical mechanism and an empirical price/system claim; used the no-go evidence to keep R51 separate from the closed price experiment. Turned the question about simultaneous responses into an explicit causal estimand and tested whether the observed joint distribution identifies it.
- **Observed outcome:** an exact Fraction construction gives identical observational distributions and different intervention effects. This supports a bounded non-identification result for the specified observation design, not a real-world causal conclusion.
- **Status/limits:** prior records retrieved and used; no independent source-use audit. The R51 model and probe are new in this round; HORUS review is pending. No learning improvement or canonical promotion is claimed.

### R51 internal review readback

- **Time:** 2026-11-28T19:50:32+02:00
- HORUS confirmed the exact observational distributions and intervention effects, but narrowed the scope: the two-model construction has common-cause confounding and shared treatment, not peer-to-peer interference. It also clarified that the signal content remains truthful whenever available and the counterfactual intervention changes availability while holding the truth and latent cause fixed.
- **Action changed:** the R51 record now distinguishes confounding, interference, and performativity; Manski is cited as adjacent reflection-problem background, Hudgens–Halloran for a future interference-aware design, and MacKenzie–Millo only for a possible future performativity question.
- **Review status:** PASS_BOUNDED / INTERNAL_ANALYTICAL_REVIEW. Not a separate cloud session, external peer review, or proof of a distinct provider/model.