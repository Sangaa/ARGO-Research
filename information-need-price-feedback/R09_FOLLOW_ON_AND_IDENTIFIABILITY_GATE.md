# R09 — Follow-on Literature and Model-Identifiability Gate

**Status:** session-derived research record; non-canonical. Current logical-need/price-feedback experiment disposition: **CLOSE / NO EXPERIMENT on the present design**. This is a bounded negative result, not a proof that no future contribution exists.

**Session provenance:** TOTO continued review in the separate ChatGPT conversation titled `HORUS - HO281126164801`. HORUS is a separate conversation context, not an internal analytical agent in this chat, not a human reviewer, and not evidence of an independent model/provider. Its contribution below is recorded as a read-only analytical review. No human or external peer review occurred.

## 1. Question for this round

After R08 closed broad novelty claims for goal-relative usefulness and logical goal routes, test the remaining predictive candidate against a strong sequential decision baseline:

> Can a model that represents goal dependencies and current knowledge predict human information acquisition or stopping better than a fair sequential expected-value-of-sample-information (EVSI) model and a desired-level-of-confidence (DLC) stopping model?

This round also checks whether recent follow-on papers change that boundary. It is a targeted follow-on search, not a systematic review.

## 2. Follow-on literature found

### 2.1 Information usefulness in health dialogues (2020)

Santos Teixeira, M., da Costa Pereira, C., & Dragoni, M. (2020). “Information Usefulness as a Strategy for Action Selection in Health Dialogues.” *2020 IEEE/WIC/ACM International Joint Conference on Web Intelligence and Intelligent Agent Technology (WI-IAT)*, pp. 323–330. DOI: [10.1109/WIIAT50758.2020.00046](https://doi.org/10.1109/WIIAT50758.2020.00046).

The University of Trento IRIS record supplies the citation and abstract. It describes a health-dialogue agent adapting information-management actions to context: for diagnosis it may reduce uncertainty; for risky self-management it may reduce interaction count and detect danger quickly. The abstract says the authors evaluate their next-action metric against baselines. The repository lists no attached full text, and the baseline definitions, sample, and numeric results were not independently checked here.

**Boundary:** this is direct prior art for context-sensitive, usefulness-based next-action selection. The retrieved evidence does not show a human-choice experiment on whether people themselves continue searching or stop, nor a comparison combining logical goal structure, psychological confidence thresholds, and EVSI.

### 2.2 Expertise-aware usefulness in education (2026)

da Costa Pereira, C. (2026). “An Expertise-Aware Framework for Usefulness of Information in Education and Lifelong Learning.” *Proceedings of the 18th International Conference on Agents and Artificial Intelligence (ICAART 2026)*, Vol. 2, pp. 1017–1024. SCITEPRESS. DOI: [10.5220/0014479400004052](https://doi.org/10.5220/0014479400004052). The conference proceedings and full paper are published by SCITEPRESS; as of this November 2026 review, it is citable prior work, not a future proposal.

The publisher PDF states that this work extends the 2019 usefulness framework from binary concept presence to graded, evolving expertise, and applies it to skill gaps, residual needs, and excess content in training options. HORUS reports checking the introduction, formal definitions, framework, case study, and conclusion. The paper’s case study is described as hypothetical/illustrative profiles and training options; it is not a human experiment measuring real information-acquisition or stopping behavior. No full proof or independent recalculation was performed.

**Boundary:** the generic usefulness-of-information approach, goal-relative knowledge gaps, and graded knowledge are active, published lines of work. This paper further weakens any broad novelty claim about a dynamic or graded need representation; it does not settle predictive comparison with human stopping models.

### 2.3 Cognitive-agent retrieval framework (PRIMA 2020; metadata caveat)

El Zein, D., & da Costa Pereira, C. “A Cognitive Agent Framework in Information Retrieval: Using User Beliefs to Customize Results.” *PRIMA 2020*, pp. 325–333. DOI: [10.1007/978-3-030-69322-0_21](https://doi.org/10.1007/978-3-030-69322-0_21).

A publisher page was not successfully retrieved in this round. HORUS reports finding an author-manuscript copy and partial text through a secondary host after the HAL repository route denied access; some catalogue records show a 2021 e-book date although the conference is PRIMA 2020. The work is therefore retained as a relevant follow-on lead, not relied on for a decisive claim here. It describes adapting retrieval results from system beliefs about user knowledge; system belief about a user is not a direct measurement of the user’s actual confidence or stopping threshold.

## 3. Identifiability check with HORUS

Let the world state be (H=(A,B,C,D)), and the goal condition be

[
\varphi(H) = (A \land B) \lor (C \land D).
]

A sequential decision model can define terminal utility from the goal condition, (U(a,H)=u(a,\varphi(H))), maintain a belief state (b), update it after query (q) yields (y), and compare stopping with acquiring information:

[
V_{\text{search}}(b,q)=\mathbb{E}_{y}[V(b_{q,y})]-C_q.
]

When the goal formula, beliefs, query likelihoods, utilities, costs, constraints, horizon, and stopping rule are all supplied, this decision model can encode the same AND/OR dependency structure. For example, once (A\land B) is established as sufficient, information about the alternative (C,D) route has no decision value under a utility that depends only on whether the goal is achieved (before search cost).

This establishes a representational point: the proposed logical structure is not outside the expressive capacity of a fully specified decision model. It does **not** establish numerical equivalence between the published usefulness metrics and EVSI, equal computational cost, or equal predictions of human behavior. Different scores can arise from different objectives, approximations, beliefs, or behavioral assumptions. Those differences must be stated explicitly; they cannot be presented as proof that the logical representation is a new behavioral mechanism.

A crucial fairness correction follows: do not compare a goal-structure model with an EVSI baseline that omits the known goal formula or receives less information. Conversely, do not treat DLC alone as a complete next-query-selection model; it is a stopping account, not by itself an acquisition policy.

## 4. Human-test gate and disposition

A human experiment would be justified only if a pair or set of tasks can be derived **before seeing outcomes** in which:

1. the full EVSI baseline and the competing model receive the same goal formula, evidence, beliefs, query reliability, utilities, costs, horizon, and constraints;
2. DLC is given a defined, fair role and fitted without leakage;
3. logical usefulness or a combined model makes a specific, different prediction about the next query or stop decision; and
4. that difference is evaluated on held-out choices with a predeclared proper scoring rule (for example, log loss) and a predeclared practically meaningful improvement threshold.

HORUS and TOTO did not derive such a controlled contrast. Making a score differ by changing the decision criterion or weakening the baseline would not meet the gate. No evidence in this bounded search establishes that the exact narrow comparison is absent from all literature, so originality remains unresolved; an unresolved comparison alone is not sufficient reason to run a study.

**Decision:** close the present logical-need comparison and the proposed price-disclosure experiment as **NO-GO / NO EXPERIMENT on current evidence**. Reopen only if new literature or a complete derivation produces the predeclared, fair, falsifiable distinction above. This is a decision about this research proposal, not a claim that the underlying concepts are useless or that no future application can be novel.

## 5. Research record, limits, and evidence classes

- **Directly retrieved publisher text:** SCITEPRESS 2026 full paper PDF and its formal description/case study.
- **Institutional record and abstract:** University of Trento IRIS entry for the 2020 health-dialogue paper; no full text was attached there.
- **Bounded lead:** El Zein & da Costa Pereira PRIMA work; publisher retrieval failed, so it is not treated as fully verified in this round.
- **Prior-round evidence carried forward:** R08’s direct Springer/Cambridge lineage check and R16’s review of Hausmann & Läge (2008) are summarized, not repeated as new evidence in R09. See those pinned round records.
- **HORUS analysis:** separate ChatGPT conversation review; not independent external verification. No experiments, simulations, participant data, or fresh mathematical proof were produced.
- **Negative result:** no fair, distinct, predeclared prediction was derived for the proposed combined model.
- **Unresolved:** whether a future narrowly specified task yields a genuine held-out predictive advantage; whether the exact comparison already exists in literature; originality of the separate price-provenance contrast.
- **Preserved process limitation:** the polygon-walk dependency audit was retrospective after the historical move; this round does not retroactively satisfy a pre-move check.

## 6. Transferable experience/error candidate

Separate three claims when evaluating a proposed model: **representational expressiveness**, **behavioral mechanism**, and **out-of-sample predictive gain**. A stronger baseline must receive the same goal structure and evidence. A theoretical combination is not a contribution unless it yields a distinct, testable consequence or a separately demonstrated computational/practical advantage.

Keep this record session-derived and non-canonical until the repository’s experience-card process validates and promotes it.
