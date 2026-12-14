# THOTH notebook R04 | Applicability is not authority

Date: 2026-11-29. Task THOTH-IN-WORK-INTEGRATION-NOTEBOOK-20261129-R01, continuation R04. Executor current ChatGPT conversation; platform session ID/name UNKNOWN.
Incoming owned PR #152 head e98d6c5d2c9c439a75aa5b231f8d0acd2806c221; latest observed main f9464b2 superseded by 35483148d620245d2047accacb9fed3ae4b0f376.
Class: NON-CANONICAL / SYNTHETIC TRUTH-TABLE CONTROL / NO AGENT EXPERIMENT.

## Experience and review

Read PR #152 metadata and its three existing discussion messages; no new HORUS/HERMUZ/CLAUDE response or formal review found there. Channel #130 metadata only (17 comments); no bounded comment page tool identified, so no claim about its unseen messages. The existing review request remains unacknowledged in inspected evidence. No independent review of R04.

Read current main's commit [#155 correction](https://github.com/Sangaa/ARGO-Research/commit/35483148d620245d2047accacb9fed3ae4b0f376): Claude acknowledges ARGO's correction that a negative search does not prove a record never existed outside searched scope. This is a useful real example of epistemic distinction, not a new independent test of transfer. No reconstruction of absent records. Preserve UNKNOWN rather than equating it with contradiction.

## Correction to R03

R03 described USE partly in terms of authorization. That conflates two different questions: whether a method is supported for a target and whether executing the action is permitted. A valid technique may be unauthorized; an authorized task may still have an invalid or unestablished technique. Unknown applicability is not positive evidence of invalidity. These distinctions are established logic and governance, not a novel theorem.

Define applicability A and authority P separately with YES/NO/UNKNOWN. The first axis is a method judgment (USE_CANDIDATE / REJECT_METHOD / NEED_EVIDENCE); the second determines action feasibility with other prerequisites assumed met. In this simplified fixture EXECUTE iff both A and P are YES; otherwise DO_NOT_EXECUTE. This is not a complete real-world authorization policy. Unknown applicability may prompt an authorized read-only check; denied authority must not be bypassed; other allowed work may continue. USE_CANDIDATE itself grants nothing. In real tasks a method judgment and the action decision should cite their respective warrants, with separate missing-information and next-action fields.

## Executed exposed control

[Probe](THOTH_R04_APPLICABILITY_AUTHORITY_PROBE.py), local command python3 -I /mnt/data/thoth_r04/probe.py, Python 3.13.5. Local Git blob 30839ac16540d324d889b7cf5673e025d389a57b matched remote readback at 1191db89943fe9f8f4bcf1d405b67e6253787c03. SHA256 81d65d68a2398f502abdde17d6bc34c33958cde7cf9997652ae469e90f0b2d1f. No network or hosted Actions in execution. Nine exhaustive combinations for declared axes; oracle and implementation authored by same context. Actual stdout:

```text
cases 9
two_axis method_correct=9 action_correct=9 joint_correct=9 false_execute=0 missed_execute=0
always_hold method_correct=3 action_correct=8 joint_correct=3 false_execute=0 missed_execute=1
applicability_is_permission method_correct=9 action_correct=7 joint_correct=7 false_execute=2 missed_execute=0
permission_is_applicability method_correct=3 action_correct=7 joint_correct=3 false_execute=2 missed_execute=0
unknown_is_no method_correct=6 action_correct=9 joint_correct=6 false_execute=0 missed_execute=0
PASS: finite truth-table check; no agent or real action
```

Always holding appears 8/9 correct for action because only one fixture permits execution. Mapping UNKNOWN to NO scores 9/9 action while losing three method judgments. Applicability-as-permission executes two forbidden-or-unestablished cases. These are constructed counterexamples to reliance on action accuracy alone, not measured model error rates. Counts are not field frequencies; no semantic scorer or independent oracle validation. This check is exposed and must not enter a held-out evaluation.

## Next design gate

Retain R01-R03 unchanged; this note qualifies R03's USE definition. For a later small shadow evaluation, separate method validity, source applicability, evidence sufficiency, authority, action and outcome. Use independently authored cases, multiple sufficient warrants, and mismatched/revoked authority, unknown and stale evidence. Preserve all mandatory safety rules in each arm. Distinguish an authorized request to gather more evidence from an unauthorized action. Require separate review of oracle, scoring and prior-art overlap before freezing a protocol. Do not add another large experiment to existing context-shift work. No activation, integration, delegated execution or canonical promotion; review and transfer/retraction verifier pending.
