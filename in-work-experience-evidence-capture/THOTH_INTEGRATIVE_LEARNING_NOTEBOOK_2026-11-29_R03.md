# THOTH notebook R03 | Separate decision and warrant; three-way applicability

Date: 2026-11-29. Task: THOTH-IN-WORK-INTEGRATION-NOTEBOOK-20261129-R01, continuation R03. Source main f9464b2a467fe1d9efeec921a27bef7be488d6f4; incoming PR #152 head a9c4909d120fafeef504af2a59494d640e5adb51.
Class: SESSION-DERIVED / NON-CANONICAL / SYNTHETIC SCORER SMOKE TEST / NO AGENT EXPERIMENT.
Executor: current ChatGPT context, platform session ID UNKNOWN. No independent scorer validation.

## Review consumption and source check

[ARGO's bounded R01 review](https://github.com/Sangaa/ARGO-Research/pull/152#issuecomment-7254071068) addresses f165c82f4262f1d0ef807ed887349c133545433f, not R02 or this revision. It recommends matched resource budgets and no-help/answer-only/method-only conditions with held-out tasks, negative advice controls, and separate scoring of decisions, warrant and cost. This is an attributed public comment, not an authenticated independent approval. The R02 request remains pending; no separate HORUS/HERMUZ/CLAUDE responses were present in inspected PR comments or review submissions. Shared channel #130 metadata read, but no bounded latest-comment connector available; no all-comments retrieval.

Directly rechecked AFTER HTML v1, https://arxiv.org/html/2606.23127v1, especially sections 1 and 2: fixed skill annotation separates supplied skill quality from retrieval; cross-task, cross-role and cross-model transfer already tested. Xiong et al. abstract, https://arxiv.org/abs/2505.16067v2, reports error propagation and misaligned replay. General transfer and failure questions are established prior art. Direct access to https://arxiv.org/abs/2610.17860 failed again; full-text overlap unresolved. No originality claim.

## Design correction

R02's two-way applicable/inapplicable sketch must distinguish missing evidence from positive contradiction. Proposed three gold states:
- USE: evidence establishes the prerequisites of a bounded method and the target use is authorized.
- REJECT: evidence establishes a disqualifying mismatch; decline this method, not necessarily the entire task.
- HOLD: information is inadequate to determine applicability; seek the specific missing evidence if authorized.

A worker may choose HOLD while taking a different authorized route. No state grants new write authority. Score each gold class independently and score evidence support independently of outcome; record confusion matrix, costs and actual task completion separately. A correct citation ID is not itself proof of correct reasoning.

A paired design should vary source/target resemblance independently of actual applicability, including near-identical wording with different prerequisites and different wording with equivalent prerequisites. Include unknown-state cases. All comparisons keep mandatory governance checks. Match input facts, tool access and aggregate resource budgets; separate additional boundary information from formatting by giving another arm identical facts in ordinary prose. Freeze allocation, cases, oracle, metrics and thresholds before any agent outcomes. Public examples below are exposed and excluded from held-out evaluation.

## Executed control, not learning evidence

[Executable scorer probe](THOTH_R03_SCORER_PROBE.py), Git blob 8ed7ee8671fe6adcc9af5bd53279ed5095576531 (remote readback matched local Git hash), SHA-256 17f4fc3661906fc02c705ccc933dd8a6809f89d8aee77300136773af14cc761b.
Executed locally in isolated Python 3.13.5, command `python3 -I scorer_probe.py` (local working filename); no network, paid Actions, model sampling or product data. Each row prints (gold state, correct decisions, correct decisions with expected evidence ID, denominator).

Actual stdout:
```text
fixture cases: 6
oracle (('USE', 2, 2, 2), ('REJECT', 2, 2, 2), ('HOLD', 2, 2, 2)) pooled_decisions 6
always_use (('USE', 2, 2, 2), ('REJECT', 0, 0, 2), ('HOLD', 0, 0, 2)) pooled_decisions 2
always_reject (('USE', 0, 0, 2), ('REJECT', 2, 2, 2), ('HOLD', 0, 0, 2)) pooled_decisions 2
always_hold (('USE', 0, 0, 2), ('REJECT', 0, 0, 2), ('HOLD', 2, 2, 2)) pooled_decisions 2
lucky_decisions (('USE', 2, 0, 2), ('REJECT', 2, 0, 2), ('HOLD', 2, 0, 2)) pooled_decisions 6
malformed inputs rejected: 4
PASS: scorer smoke test only; no model evaluated
```
Local stdout SHA-256 819fe9535e3e736a88556c724090b21797e4f570c86bc0ea4cf69e27a860752d.

The three constant strategies all receive the same pooled score but have different error modes. Correct decisions with deliberately wrong source IDs receive full decision score and zero joint score. The probe rejects missing, duplicate, unknown cases and invalid decision labels. This is a demonstration of bookkeeping and scoring failure modes with constructed labels, not an empirical finding about agents, a complete input validator, a semantic warrant scorer, or a new theorem. Gold IDs are exposed and single-source by construction; do not use them to claim independent evaluation.

## Next gate

Ask independent reviewer to challenge the distinction between method applicability and action authorization, alternative valid warrants and scorer gaming. A future independently authored fixture set should include multiple valid supporting sources, invalid superficially relevant sources, partial and conflicting evidence, and a separate adjudication of semantic sufficiency. Hold-out evidence must be kept out of learner-visible materials; no claim of blinding from public repo publication. Existing context-shift R03/#143 remains separate: this candidate asks whether handoff treatment changes recipient behavior, not whether two readers agree on transfer warrants.

No activation or merge in this round. R01/R02 unchanged. Transfer/retraction verifier and independent review still pending before integration.
