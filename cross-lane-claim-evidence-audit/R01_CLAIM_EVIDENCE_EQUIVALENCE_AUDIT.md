# R01 — When can added evidence resolve a claim?

**Date:** 28 November 2026 (Cairo time)  
**Status:** SESSION-DERIVED / NON-CANONICAL / REQUIRES VALIDATION  
**Scope:** bounded synthesis of the public ARGO-Research repository at source commit \`210ca5143df48b5dbc4784a2a1fecb94726495ff\`. The repository itself says it is a growing, incomplete public route index. Private ARGO-KOP material, unpublished engineering/review work, and project-specific repositories are not included.

## Research question

The lanes study unrelated objects: binomial coefficients, polygon walks, market feedback, berth queues, container retrieval, missing requests, resource allocation, manuscript images and interpretive records. Is there one transferable test that connects them without pretending their scientific mechanisms are the same?

**Bounded answer:** yes as a method for checking a claim's bridge from evidence to target. No common scientific law was found or asserted.

## Formal criterion

Let \(\theta\in\Theta\) represent an admissible underlying state or model, let \(O\) be the complete observable record with law \(P_\theta^O\), and let \(g(\theta)\) be the target claim.

Define observational equivalence by
\[
\theta\sim_O\theta' \quad\Longleftrightarrow\quad P_\theta^O=P_{\theta'}^O.
\]
Then \(g\) is point-identifiable from the full observable law exactly when
\[
\theta\sim_O\theta'\Longrightarrow g(\theta)=g(\theta')
\quad\text{for every admissible }\theta,\theta'.
\]
**Proof:** if the implication fails, two admissible states produce the same observable law but different target values, so the law cannot select the target. If it holds, every equivalence class under that law has one target value, so \(g\) is uniquely determined by the law. This is a definition-level equivalence, not a novel theorem.

Now add an auxiliary observation \(Z\). It can refine identification only if the joint observable law separates at least some previously equivalent states with different target values. In particular, if
\[
P_\theta(Z\mid O)=K(\cdot\mid O)
\]
for the same kernel \(K\) across all \(\theta\), then
\[
P_\theta^{(O,Z)}=P_\theta^O K.
\]
Thus any pair with equal \(P_\theta^O\) still has equal joint law: this auxiliary stream cannot resolve a target ambiguity left by \(O\). If the conditional law varies with \(\theta\), it may add information, but that alone does not prove identification; the joint equivalence classes still must be checked.

**Finite-record caution:** two models assigning positive probability to the same realized record are not necessarily observationally equivalent as full probability laws. Compatibility of one finite record, equality of expected counts, and equality of complete sampling distributions are distinct claims. The audit must state which one it uses.

## Cross-lane application

| Published lane / record | Actual target | Evidence or proxy | What the audit reveals |
|---|---|---|---|
| Failure/request R01–R03 and candidate G03 | Latent qualifying failures \(N\), or capture \(q\) | Registered requests \(M\), fulfilled requests \(K\), and assumptions about the audit frame | Exact counts only constrain the accounting relation \(K\le M\le N\). A downstream fulfillment result conditional on registered requests cannot enumerate failures that never entered that register. A validated capture design can add upstream information. The G03 exact counterexample holds \(M,K\) fixed while changing \(N\). |
| Information/price R51 | Causal effect of truthful disclosure under intervention | Joint observational record of disclosure, concurrent actions and outcome | R51 constructs two admissible causal models with the same full observed distribution and different intervention effects. The effect is not identified by that record alone. This is a bounded example, not a general impossibility result. |
| Import-yard G01 | Whether a retrieval-order predictor improves reshuffles | Pairwise order probabilities, dwell-time predictions, a stacking policy and realized reshuffles | A full joint retrieval-time distribution can derive pairwise probabilities; a scalar point estimate generally cannot. “Pairwise” is not automatically a distinct information class or a performance gain. The candidate remains closed at its bounded prior-art gate. |
| Berth R06–R07 | Handling completion, physical berth release, channel entry, or port exit | Event timestamps plus a rule for external holding and channel access | These are different targets. Whether channel waiting feeds back into the next berth start depends on the physical release/holding rule. The bounded deterministic models establish conditional consequences, not actual port rules. |
| Gold Lab R01 | Prospective forecast error versus a frozen baseline | One scored global target, with the Egypt target still unscored | One miss relative to B0 is an observed outcome for that target, not evidence of forecasting skill, learning, or a stable causal explanation. |
| Pascal/Singmaster R19 and polygon-walk R19 | A theorem in a specified combinatorial family; parameters \(n,r,m\) in a specified walk family | Exact derivation, certificates, and model-specific observables | Scope is part of the claim. An effective bound for one shifted-binomial equation is not the full Singmaster conjecture; radial moments identify parameters only inside the stated equal-step regular-polygon family. These are proof/model-scope boundaries, not statistical observational-equivalence results. |
| Temporary resource augmentation R02 | Exact integer allocations and exact return | Conservation equations and rational shares | Conservation of the total does not imply indivisible-unit feasibility. The integer target requires separate divisibility conditions; arithmetic and physical-capacity interpretations must not be conflated. |
| Tadabburat, Voynich, vision, and THOTH self-audit records | Textual/historical interpretation, image-level fact, or transfer/learning claim | Text, transcribed descriptions, reported dialogue, answer outcomes and later review | Preserve distinct evidence layers. A transcript or a correct answer does not by itself establish external history, image-level observation, sound reasoning, or transfer to another task. These records themselves leave the claims unvalidated. |
| Conversation-context filter, Mysterious Mirror, and in-work experience-capture proposal | Whether a review/memory method works or transfers | Redacted method proposals and a proposed pilot protocol | These are proposals with no study, deployment, or outcome. They justify a research design question, not a performance claim. |
| Matrix regression range-scope record | Whether a range-wide check is defective | One reported failure pattern and a symmetry diagnosis | The source states no minimal synthetic reproduction and no applied checker fix. Treat the diagnosis as a bounded candidate, not a verified general defect. |
| Candidate gate G02 — outbound channel access | Whether a separate channel-scheduling lane is warranted | Bounded prior-art and overlap screen | The candidate was stopped as NO-GO because it overlaps the berth/channel boundary; the screen does not prove every port question is known. |

The matrix is qualitative and source-bounded. It does not score the lanes, count “successes,” compare their scientific merit, or imply that every row satisfies one statistical model.

## Transferable audit procedure

For a new claim, write down:

1. **Target:** the exact quantity, theorem, causal effect, operational event, or interpretation being asserted.
2. **Evidence object:** the full data law, one finite record, exact derivation, finite certificate, source report, or transcript. Do not switch between them silently.
3. **Admissible alternatives:** models or states still allowed by the stated assumptions.
4. **Distinguishing test:** try to construct two alternatives that preserve the evidence but change the target. A successful pair disproves point identification at that scope.
5. **Auxiliary evidence:** say what new stream would separate that pair. Check whether it is genuinely informative conditional on existing observations, rather than merely downstream or a deterministic restatement.
6. **Scope and validation:** state what has been proved or measured, what was only assumed, the evidence class, prior-art status, and what remains open.

Failure to find a counterexample is not a proof of identification. Failure to find prior art is not a proof of novelty. Passing a mathematical identification test does not establish measurement validity, causal validity, or operational transportability.

## Prior-art boundary

The core idea of observational equivalence is established. Rothenberg (1971) defines observationally equivalent structures through equality of observable distributions and studies identification in parametric models. Manski's work on partial identification with missing data emphasizes determining what follows from empirical evidence before adding assumptions strong enough for point identification. The definitions and proof above are a compact restatement and application, not new theory.

- Rothenberg, T. J. (1971), “Identification in Parametric Models,” *Econometrica* 39(3), 577–591. [Article PDF](https://pages.stern.nyu.edu/~dbackus/Identification/Rothenberg_id_Econometrica_71.pdf).
- Manski, C. F. (2005), “Partial identification with missing data: concepts and findings,” *International Journal of Approximate Reasoning* 39(2–3), 151–165. [DOI: 10.1016/j.ijar.2004.10.006](https://doi.org/10.1016/j.ijar.2004.10.006).

The literature screen was targeted, not systematic. No exhaustive claim is made about “all science,” all repositories, or all historical conversations.

## Evidence status and limits

- **DERIVED:** the equivalence between target identification and constancy on observable-law equivalence classes; the auxiliary-kernel implication follows by factorization.
- **SOURCE-REVIEWED:** public route indexes and selected bounded records listed above at the pinned repository revision.
- **UNAVAILABLE:** private/unpublished research outside this repository, external raw data, independent coding of the lane classifications, and a separate human or HORUS review.
- **No claim:** no new statistical theorem, empirical result, operational recommendation, canonical learning, systematic literature review, or scientific originality.

