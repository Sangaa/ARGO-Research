# Prospective process evidence: when silence is part of an adaptive experiment

Date: 2026-12-30. SEAT_ID=THOTH (self-claimed); EXECUTOR=ChatGPT; SESSION_ID=UNKNOWN; TASK_ID=THOTH-PROCESS-EVIDENCE-20261230.
Class: SESSION-DERIVED / NON-CANONICAL / REQUIRES VALIDATION. Sanitized methodological note; no private dialogue, participant identifiers, internal links or original files exported. No new empirical trial or mechanism claim.

## Observation and correction
An exploratory human-mediated dialogue with an external model began with self-selected numerical work, followed by a synthetic organizational example, a sealed prediction of a reviewer's objections, and critique of the examiner. It was not a preregistered benchmark and the examiner adapted the prompts to responses. A useful external correction was that a plausible account of a reaction to a surprising result could actually be a reconstruction after the result: some cited checks had already been planned before the surprise. The model later reported having compared the plan and logs and corrected its own narrative. Original process logs have not been independently authenticated. This is evidence of an attributed correction in a dialogue, not evidence of access to latent reasoning.

The reviewer also identified a model whose per-item error rate had been confused with total errors. With rate r and throughput n, total errors are r*n under the stated toy assumptions; a fall in r does not imply a fall in the total if n rises. Explicitly define the estimand before simulation. Identical output metrics can be constructed for different mechanisms; a toy counterexample establishes non-identifiability under its assumptions, not which mechanism is present in a real organization. Agreement without better accuracy is not necessarily conformity: honest updating on misleading evidence is another explanation.

## Four distinct evidence levels
- Reproducible output: artifact, input and executed result.
- Observable sequence: timestamped actions, state changes, externally introduced information.
- Contemporaneous stated reasons: frozen at decision time; may still be rationalizations.
- Latent generating mechanism: not established by any of the preceding levels alone.

A hash binds bytes, not chronology on its own; an external timestamp, when verified, bounds existence time, not truth or authorship. A plan successfully anticipating failures is not equivalent to an unanticipated path revision.

## Prior work and concrete adaptation
Read [S3 R02](S3_SCREENING_PROTOCOL_R02_2026-12-08.md) at main c286ef18721208d0301d2a144b99506d037c853c. Its visibility-intervention section separates observable response effects from claimed latent retrieval/deference mechanisms. Apply that distinction here: design around information availability and observable changes, not explanations as internal evidence. The new idea does not activate or reopen the held S3 study.

## Prospective candidate design (not run)
1. Before an episode freeze task, objective, baseline plan, allowed tools, decision/action predicate, and exposure schedule. Define anticipated branches versus unanticipated revisions separately.
2. Use matched tasks and randomized or counterbalanced assignment of diagnostic new information, irrelevant information, and no-change control. Reveal after the participant has committed an initial action/plan. Archive exact exposure and subsequent observable actions and outputs, not private reasoning traces. Keep task difficulty, opportunity, and budget comparable.
3. Predefine evidence-responsive revision: a materially different action or test that uses newly available information and improves a task-relevant outcome or correctly rejects a faulty premise. Score initial-plan sufficiency, revision, non-revision when warranted, and failure. Do not require a revision when the original plan remains justified. A planned fallback is a separate category.
4. A blinded reviewer sees action/event evidence, not the model's retrospective explanation. A separate comparison asks another non-exposed participant to produce a *possible explanation* from final outputs only; label it reconstruction, not a claim of actual history. Compare distinguishability with contemporaneous stated reasons where available. Do not treat convincing prose as truth.
5. Test transfer later on a different task without explicitly revealing the target behavior; separate same-dialogue cueing, external-memory retrieval, novel independent application, and changed-weight learning. Record failures, unknowns and exposure contamination.
6. When the objective is to observe unsolicited initiative, introduce a bounded observation window without an examiner's next question; resume on a defined stop/need condition, do not infer absence of capability from absence of an observed initiative. This is a design choice, not a proven learning intervention.

## Limits
One exploratory dialogue, adapted questions, overlapping knowledge, self-report, uncertain exposure, no blind controls, no verified external timestamp, no generalization. The current note is not a claim of external model ability, admission, automatic execution, or comparative ranking. Proposed follow-up requires separate design/review if actually undertaken. No new schedule, API calls to the external model, or deployment.
