# R04 — Targeted prior-art screen, corrections, and experiment boundary

**Status:** screening memo; candidate unresolved; no claim of novelty. **No experiment has been run.**
**Lane:** information need / rumor-linked price signals.

## Session and provenance

HORUS first contributed an internal analytical-agent review in TOTO's earlier conversation. The owner then explicitly requested a separate cloud ChatGPT conversation; the resulting session is titled **HORUS - HO281126164801**. It is a separate conversation/context, not a human or external peer review. The provider conversation identifier is retained in the private experience record and is not reproduced in this public repository.

This record is a corrected successor to the initial R04 commit. The erroneous historical reference is preserved in Git history and in the erratum below; the text here gives the corrected present citation.

## Question under review

Does **truthfully disclosing the social origin** of a price trace, while showing the same actual trace and holding the fictional event evidence fixed, change a later participant's perceived information-sufficiency gap or independent verification behavior compared with a condition where source details are withheld under an appropriately reviewed consent/debrief procedure?

This question is narrower than asking whether rumors move prices or whether people use social signals. A price can reveal information about others' actions; the proposed contrast estimates the total effect of disclosing provenance, which may include perceived credibility, attention, trust, or responsibility. It does not isolate a pure psychological mechanism.

## Targeted prior-art screen (not systematic)

1. **Information sufficiency and seeking are established constructs.** Griffin, Dunwoody & Neuwirth's RISP model includes perceived information sufficiency, learning capacity, channel beliefs, seeking and processing. Hwang & Jeong experimentally manipulated the sufficiency threshold and current knowledge; the threshold manipulation affected seeking intention, while the current-knowledge manipulation did not. This was a risk-communication study, not a market-price experiment.
2. **Social context and fact-checking overlap strongly with the behavioral outcome.** Jun, Meng & Johar report eight experiments on social presence and fact-checking, including cues about people who had previously performed the task. Their work distinguishes belief from verification. Therefore a difference in verification, or a gap between belief and verification, is not by itself a new mechanism.
3. **Rumor/social-media effects on market prices are established.** Jia, Redigolo, Shu & Zhao (2020) examine social-media activity around merger rumors and market price discovery. This is field evidence about market responses; it does not directly measure an individual's RISP sufficiency gap.
4. **Prices can carry social information and create cascades.** Shachat & Srinivasan (2022) experimentally study informational price cascades and non-aggregation of asymmetric information. An earlier 2011 MPRA working paper is a precursor/version of the same research line, not a separate independent study. Davis, Korenok & Lightle (2025) study public disclosure, endogenous information acquisition and price informativeness in a laboratory market. These works make price signals and information acquisition established components, even though they do not establish the exact proposed provenance-disclosure contrast.
5. **Rumor verification is also established.** Merlino, Pin & Tabasso model costly verification during rumor diffusion. Its model does not by itself establish an empirical price-trace effect.

### Screening conclusion

The broad proposal “price feedback changes information seeking” is too broad to support an originality claim. This targeted screen did not find a verified exact match for the proposed joint design, but it did not prove that no such study exists. The exact combination and any research gap remain **UNRESOLVED**; the next step is a reproducible search and full-text comparison, not a novelty claim or experiment launch.

## Experiment boundary — proposal only, revised after HORUS review

- Use a fictional event and fictional asset, with no real-world rumor or real-money trade.
- Establish a truth value for the event in advance. A separate human group sees the same rumor but no private signal, truth feedback, or other evidence about the event; it generates one actual price trace. The generating process must be logged and checked so that, by design, the trace has no event-relevant information conditional on the common rumor. Social information about the group's actions may remain.
- Randomize a new participant cohort to view that **same actual trace** either with a truthful disclosure that it came from a prior group reacting to the rumor, or with source details withheld under consent, ethics review, and debriefing. Never describe a human trace replayed by software as an independently machine-generated trace.
- The contrast estimates the total effect of provenance disclosure under a fixed trace. It cannot isolate credibility or attention as mechanisms. Measure those separately as post-exposure outcomes; do not condition on them as if they were pre-treatment confounders.
- Measure current perceived knowledge and the sufficiency threshold separately; define the gap in advance. Measure belief about the event separately from seeking or using an independent verification source.
- Choose **one** primary outcome before data collection. Current proposal: change in the perceived sufficiency gap. Treat actual verification behavior as a prespecified secondary outcome. Pre-register the contrast, exclusions, and a practically meaningful effect threshold.
- Do not infer that the sufficiency gap mediates verification merely because both change. A non-significant belief difference does not prove belief equivalence; any equivalence claim needs a prespecified bound and test.
- This design tests a transfer between cohorts, not a closed, repeated feedback loop: the later cohort's actions do not alter the trace it sees.

### Corrected source-information condition

Let H be the event truth, R the common rumor, P the prior group's price trace, and U the group's behavioral/random variation. A proposed generator is P = f(R,U), with U independent of H conditional on R. The desired property is P ⫫ H | R. This is a design requirement, not a result: it must be justified and checked from the actual generator. It does not make P socially uninformative, and it must not be asserted just because the first group was told it had no private evidence.

## Erratum and preserved learning

- **Observed drift:** R01 cited Jia et al. (2020) correctly. R04's first version and the linked private R11 record instead listed “Wu, Y., et al. (2020)” while retaining DOI 10.1016/j.jacceco.2020.101334. That DOI and article number identify the Jia, Redigolo, Shu & Zhao paper. The cause of the author-name drift is unknown and is not inferred.
- **Correction in this successor:** cite Jia, W., Redigolo, G., Shu, S., & Zhao, J. (2020). The old wording remains preserved in version history and in R11; it is not silently erased.
- **HORUS design correction:** the earlier suggestion to label a replay of a human-generated trace as an automated-origin control is withdrawn. Replay changes the display method, not the data's origin. The revised proposal tests truthful disclosure versus source details withheld; it does not claim to isolate provenance from credibility or attention.
- **HORUS session attribution:** distinguish the prior internal-agent review from the later separately opened ChatGPT conversation. The latter is independent at the conversation/context level only, not independent human review.
- These are session-derived learning candidates; they are not canonical knowledge.

## Evidence limits and next gate

- The review used publisher and academic-repository metadata, abstracts, and selected accessible text. Full-text coverage was partial; no systematic database search, complete appendix review, data reanalysis, experiment or simulation was performed.
- No participants, market data, or experimental outcomes exist for this project.
- Next gate: log databases and exact search strings, dates, inclusion/exclusion criteria and full-text availability. Compare close work on RISP thresholds, social presence/fact-checking, information acquisition/value, and price learning in one overlap matrix. Revise or abandon the question if an equivalent design exists.
- **Originality remains unresolved. Experiment remains on hold.**

## References (verified core set)

- Griffin, R. J., Dunwoody, S., & Neuwirth, K. (1999). “Proposed Model of the Relationship of Risk Information Seeking and Processing to the Development of Preventive Behaviors.” *Environmental Research*, 80, 230–245. https://doi.org/10.1006/enrs.1998.3940
- Hwang, Y., & Jeong, S.-H. (2016). “Information Insufficiency and Information Seeking: An Experiment.” *Science Communication*, 38(6), 679–698. https://doi.org/10.1177/1075547016673200
- Jun, Y., Meng, R., & Johar, G. V. (2017). “Perceived social presence reduces fact-checking.” *Proceedings of the National Academy of Sciences*, 114(23), 5976–5981. https://doi.org/10.1073/pnas.1700175114
- Jia, W., Redigolo, G., Shu, S., & Zhao, J. (2020). “Can social media distort price discovery? Evidence from merger rumors.” *Journal of Accounting and Economics*, 70(1), 101334. https://doi.org/10.1016/j.jacceco.2020.101334
- Shachat, J., & Srinivasan, A. (2022). “Informational price cascades and non-aggregation of asymmetric information in experimental asset markets.” *Journal of Behavioral Finance*, 23(4), 388–407. https://doi.org/10.1080/15427560.2022.2081970
  - Precursor working paper: Shachat & Srinivasan, MPRA Paper 30349 (2011), same title. https://mpra.ub.uni-muenchen.de/30349/
- Davis, D., Korenok, O., & Lightle, J. (2025). “The effects of public disclosures and information acquisition on price informativeness in a multi-attribute asset market.” *Journal of Behavioral and Experimental Finance*, 47, 101084. https://doi.org/10.1016/j.jbef.2025.101084
- Merlino, L. P., Pin, P., & Tabasso, N. (2023). “Debunking Rumors in Networks.” *American Economic Journal: Microeconomics*, 15(1), 467–496. https://doi.org/10.1257/mic.20200403
