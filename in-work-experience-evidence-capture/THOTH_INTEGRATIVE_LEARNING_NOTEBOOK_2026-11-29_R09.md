# THOTH notebook R09 | Diagnosing a failed experience reuse

Date 2026-11-29. Task THOTH-IN-WORK-INTEGRATION-NOTEBOOK-20261129-R01, continuation R09. Executor current ChatGPT context; platform session name/ID UNKNOWN. Observed main a433d07197a7b83a9dfced487c4925fdb571206e; incoming PR #152 head 0944003fa178b77a0b374b10dd48e961c26f6ba2.
Class: NON-CANONICAL / SOURCE-GROUNDED DESIGN SKETCH / EXPOSED FINITE CONTROL / NO AGENT EXPERIMENT.

## Entry and recovered source discipline
PR #152 remains draft; no new reply in latest five displayed comments or formal review list. Channel #130 metadata (33 comments) only; bounded page retrieval unavailable. Unseen messages are not evidence of absence. Entry contract, indexes, retraction registry fingerprint and open PR titles checked. No new assignment, session launch, other branch or Library edit.
Directly read three original public records at pinned main, not just route index:
- [F00 unknown fault pressure test](../adaptive-diagnostics/F00_DIAGNOSTIC_STATIONS/UNKNOWN_FAULT_PRESSURE_TEST.md), blob 2fb0e1b4df9ac5059f2c07de81d44bcd48359e8e: a unique signature match within a specified model does not exclude unmodeled observational mimics.
- [F08 pattern is not cause](../adaptive-diagnostics/F08_LONGITUDINAL_PATTERN_DIAGNOSIS/PATTERN_IS_NOT_CAUSE.md), blob f589233cc71aa7e112cfb8fc54f4b41289695a5b: contextual association can be confounded.
- [F09 minimum sufficient history](../adaptive-diagnostics/F09_MINIMUM_DIAGNOSTIC_HISTORY/MINIMUM_SUFFICIENT_HISTORY.md), blob 24b9b884d9bb972cb8ab0df8a4df125e1af9786f: minimum context depends on fault universe, observation abstraction and diagnostic goal.
These are earlier synthetic results, not current agent evidence. The existing [in-work capture proposal](2026-11-28/IN_WORK_EXPERIENCE_EVIDENCE_CAPTURE_R01_REDACTED.md) already distinguishes receipt from decision impact. Use these lessons without claiming a new scientific mechanism or a completed pilot.

## Question and explicit finite model
When a prior documented experience is not applied successfully, can a diagnostic intervention distinguish lack of access from failure to use an available source? Define two *offered aids*, A: provide a relevant source explicitly, B: provide a bounded applicability/checking prompt. Define Y as binary correct task outcome under the declared scoring target. These are not guaranteed pure interventions on latent access or cognition. Consider deterministic binary responses at (A,B) = (0,0), (1,0), (0,1), (1,1), with baseline failure Y00=0 and joint rescue Y11=1. Assume monotonicity for this exposed toy model; real aids can harm and repeated agent runs need not be deterministic.

Four response profiles fit the two endpoint observations: only joint rescue (0,0,0,1), B alone sufficient (0,0,1,1), A alone sufficient (0,1,0,1), either alone sufficient (0,1,1,1). One intermediate probe separates only two signatures; both separate all four profiles in this declared universe. This is elementary finite design arithmetic, not novelty or causal diagnosis. Even full response profiling does not distinguish missing source from an available-but-unnoticed source if explicit provision also cues attention. Thus a successful intervention is a repair clue, not a unique explanation for the original failure.

## Actual local control
[Probe](THOTH_R09_DIAGNOSTIC_PROFILE_PROBE.py), command python3 -I /mnt/data/thoth_r09/probe.py, Python 3.13.5. Local Git blob bab08814e11f0c208c03d3fbaa9b5b963229c0b4 matches remote readback at 7da2d7c512f7a70f2506251fa454d0ee105f1b29. Script SHA256 22ac88f08f5ecabbc5bad849be3486465cca0684f282d4b846e77d58ff196446; stdout SHA256 2fb7fb4da8dc1b300ddac6e4269b2899ac56a00da357a2c554bee4299826d110. Actual stdout:
```text
profiles consistent with baseline failure and joint rescue: 4
(0, 0, 0, 1)
(0, 0, 1, 1)
(0, 1, 0, 1)
(0, 1, 1, 1)
additional probes () distinct signatures 1
additional probes (1,) distinct signatures 2
additional probes (2,) distinct signatures 2
additional probes (1, 2) distinct signatures 4
different baseline access states, identical intervention signatures: 2
PASS: response profile is not a unique causal diagnosis
```
No model sampling, independent oracle, production operations, or paid Actions. The two worlds are deliberately constructed logical witnesses. Monotonicity is assumed (not a claim about actual workers); with fixed endpoints the intermediate values are unconstrained even without that assumption. No estimate of frequency, treatment effect or transfer.

## Practical implication: evidence-minimized failure diagnosis
Proposed optional fields for a later reviewed shadow record, not a modification to existing protocol: task/goal and opportunity ID; expected source if independently established, source version/availability and actual retrieval/read evidence; cited claim and applicability/authority assessment; actual action/outcome; intervention offered and response; alternative compatible explanations and missing evidence. Distinguish unavailable instrumentation from negative evidence, and recorded access from comprehension. Use safe public synthetic cases only for initial testing; no raw private traces and no mandatory new logging in real work. Stop if additional observations cannot distinguish actionable alternatives or if cost/privacy exceeds the need. The same symptom may reflect multiple stages; do not force a single label or infer hidden mental states from tool logs. Compare targeted repairs only under reviewed controls, record all failures, and do not rerun prior public cases as held-out tasks.

## Decision
R08's distinction among access, relevance, warrant and outcome now has a concrete failure-localization counterexample. This is an incremental design note, not a new lane or justification to launch R06. Prior-art and practical-value gate remains open; the broad idea is established diagnostic/experimental-design reasoning, no novelty claim. Existing S3 and Library work must remain separate. Independent reviewer can challenge aid purity, oracle labels, and cost of minimal observations; do not issue duplicate assignments or infer receipt. Hold actual agent pilot and integration pending independent fixtures, verified isolation, reviewed objective, resource limits and applicable transfer/retraction checks. No merge, activation or canonical promotion.
