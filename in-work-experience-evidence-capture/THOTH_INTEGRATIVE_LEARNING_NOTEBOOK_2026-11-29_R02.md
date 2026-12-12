# THOTH notebook R02 | Method transfer and applicability

Date: 2026-11-29. TASK_ID: THOTH-IN-WORK-INTEGRATION-NOTEBOOK-20261129-R01 (continuation R02).
Base main: f9464b2a467fe1d9efeec921a27bef7be488d6f4; prior notebook branch head f165c82f4262f1d0ef807ed887349c133545433f.
Class: EXPLORATORY / NON-CANONICAL / LITERATURE SCREEN / NO EXPERIMENT / NOT PREREGISTERED.
R01 remains unchanged. Current conversation only; platform session identity UNKNOWN. No independent review or delegation verified.

## Decision after first review
PR #152 was open/draft/mergeable at inspection, with no comments returned. Preserve the notebook; do not treat mergeability as approval. Of R01's questions, prioritize the method-transfer candidate (E03/E04/E09), not the entire integration cycle. The owner suggested complementary collaboration; the selection and design below are THOTH's proposals.

## Bounded prior-art screen
Search strings included "LLM agents learning from experience transferable skills held out tasks ExpeL", "multi agent LLM learning from peers method transfer answer versus rationale held out tasks", "Agent Workflow Memory arxiv workflows reusable agents held out tasks", and "language model agents teaching other agents transferable skills in context learning peer teaching method transfer benchmark". Search date 2026-11-29. No exhaustive search, citation graph or complete paper review.

- Zhao et al., ExpeL (AAAI 2024), https://doi.org/10.1609/aaai.v38i17.29936 and https://arxiv.org/abs/2308.10144. Search/author abstract: experience reuse and transfer without parameter updates already studied. Publisher page failed on direct opening; no full-text assessment.
- Wang et al., Agent Workflow Memory (ICML 2025), https://proceedings.mlr.press/v267/wang25bx.html. Publisher abstract directly inspected: reusable workflows and evaluation across task/domain changes. Broad workflow reuse is not novel.
- Xiong et al., How Memory Management Impacts LLM Agents (2025), https://arxiv.org/abs/2505.16067. Abstract and selected full-text sections directly inspected: task similarity can induce experience-following, including propagation of incorrect or misaligned demonstrations. Negative transfer and memory selection are established questions.
- Belikova et al., Managing Procedural Memory in LLM Agents (2026 preprint), https://arxiv.org/abs/2606.23127. Abstract and introductory/benchmark sections directly inspected: AFTER evaluates transfer of procedural skills across tasks, roles and models; reports both gains and specialization risks. Closely overlaps R01's broad question. It separates supplied skill quality from retrieval.
- Socratic Skill Learning: Interleaving Teaching and Practice for Transferable Agent Skills (2026), https://arxiv.org/abs/2610.17860. Search-result abstract at https://huggingface.co/papers/2610.17860 reports teacher/learner comparisons and fresh-session held-out executable cases. Primary arXiv open failed; source details and claims not independently checked. Strong candidate overlap; require full text before claiming a distinct contribution.

Disposition: broad claims that agents can transfer methods, learn from external experience, or benefit from teaching are NOT a distinct novelty claim. The candidate below is an internal practical measurement question; novelty unresolved. Do not run a broad duplicate study or infer absence of prior art. No experimental result from this screen.

## New narrow sketch: use a method AND know when not to use it

Question: given the same prior episode and a fresh task, does a portable method record with explicit applicability and falsifier fields improve correct action and prevent inappropriate reuse compared with an equally informative worked example or ordinary procedural summary?

Candidate conditions, not frozen:
A: ordinary authorized baseline, no extra task-specific handoff.
B: worked source example with correct outcome and supporting evidence.
C: procedural handoff with same available source evidence.
D: procedural handoff plus explicit applicability/failure conditions and counterexample, without revealing target answers.
B/C/D must be matched for source facts, access and aggregate budget as feasible; D's additional boundary information is an intervention, not free evidence. To isolate format from content, add a condition containing identical boundary facts in unstructured prose. No removal of required safety/ownership controls in any arm. No real writes or harmful actions.

Illustrative design-only pair (NOT held-out evaluation): a record explains why a passing function-level test does not establish end-to-end behavior. A new synthetic task supplies function-only success and asks whether integration succeeded: answer UNKNOWN. A matched contrasting task supplies independent end-to-end evidence for the exact scope: bounded acceptance may be justified. Always rejecting would fail the second task. A lexical-near distractor with changed revision is a second candidate. These public examples are exposed; exclude from scored held-out tasks.

Require paired applicable/inapplicable cases, changed labels and contexts, a checkable ground truth, no target answer in handoff, and an independently authored hidden target set before running. The source task must have actually demonstrated the method; correct outcome alone is insufficient. A new session with a skill artifact measures artifact-aided transfer, not model-weight change; a new session without access cannot be assumed to retain anything. Explicitly track external record access and contamination.

Candidate primary measures: correct use AND correct rejection (separate denominators), evidence validity, target action fitness, uncertainty, and overhead. Compare against ordinary procedure and equal-budget controls; report failures separately and do not combine into an arbitrary single score. A null effect, loss on applicable cases, or gains explained by additional information kills the strong integration claim. Thresholds, sample size and scoring reliability must be fixed by a later reviewed protocol, not chosen here.

## Who could improve the design?
HORUS: challenge identification and alternative explanations; propose a matched contrast without observing target answers.
HERMUZ: implement deterministic synthetic fixtures, leakage checks and scorer; independently verify the oracle.
CLAUDE: inspect AFTER and Socratic Skill Learning full texts, test whether the narrow contrast is already covered, and challenge negative controls. No review/acceptance claimed; requests are suggestions until acknowledged.
SEMER: later advise feasibility of observation during authorized routine work without additional operational risk; no live instrumentation now.

Next gate: independent prior-art/design challenge; select one contrast or close it. No task allocation, rollout, evaluation, expenditure, or canonical promotion authorized. Preserve this addendum even if candidate closes.
