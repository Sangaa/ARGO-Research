# Experience-driven session kernel evolution R01

Owner-directed extension, 2026-12-14. The kernel is a prototype to be refined from operational errors and experience cards, not a finished controller. Eight cards were actually read at Library commit 2333cacc09164b8bc37a9be9e8fc2950c3d0a40d; this is a selected sample, not a corpus-wide assessment.

| Source card | Recorded status | Operational failure / proposed control | Existing coverage and remaining gap |
|---|---|---|---|
| [Author-owned closure](https://github.com/Sangaa/ARGO-Library/blob/2333cacc09164b8bc37a9be9e8fc2950c3d0a40d/cards/author-owned-closure-through-cross-seat-reuse-20261214.json) | VERIFIED_BOUNDED | Delegation instead of closure; tested tree differs from merge tree. Preserve scope, act through eligible tools, read back effect. | Guard, review delta, merge witness, recovery route. Need actual CI attestation and bounded pilot. |
| [Protection evidence](https://github.com/Sangaa/ARGO-Library/blob/2333cacc09164b8bc37a9be9e8fc2950c3d0a40d/cards/bind-protection-evidence-to-target-repository-20261203.json) | VERIFIED_BOUNDED | Sibling repo policy mistaken for target policy. | Local witness is not policy. Need current target-specific policy/capability observation. |
| [Scheduled execution binding](https://github.com/Sangaa/ARGO-Library/blob/2333cacc09164b8bc37a9be9e8fc2950c3d0a40d/cards/bind-scheduled-execution-to-work-capable-session-20261201.json) and [scheduled chat case](https://github.com/Sangaa/ARGO-Library/blob/2333cacc09164b8bc37a9be9e8fc2950c3d0a40d/cards/scheduled-chat-session-without-work-evidence-20261201.json) | USER_REPORTED (overlapping account, not two independently verified incidents) | Prompt delivered without demonstrated execution. | Need capability probe and actual artifact evidence; do not assume normal Chat cannot execute, or Work always can. |
| [Handoff readback](https://github.com/Sangaa/ARGO-Library/blob/2333cacc09164b8bc37a9be9e8fc2950c3d0a40d/cards/handoff-readback-is-not-behavioral-transfer-20261128.json) | SOURCE_ONLY | ACK mistaken for behavior change. | Library transfer reference checker binds records; actual changed behavior and baseline remain unmeasured. |
| [Reported run](https://github.com/Sangaa/ARGO-Library/blob/2333cacc09164b8bc37a9be9e8fc2950c3d0a40d/cards/reported-run-is-not-execution-evidence-until-observed-20261129.json) | UNRESOLVED | Earlier result claim predates observed run. | Receipt replay protection and merge witness are partial; need timestamped actual command evidence. Preserve original failure and correction. |
| [Unactivated learning program](https://github.com/Sangaa/ARGO-Library/blob/2333cacc09164b8bc37a9be9e8fc2950c3d0a40d/cards/unactivated-learning-program-is-not-outcome-evidence-20261128.json) | SOURCE_ONLY | Planned evaluation counted as learning. | Require exposure, observed task outcomes and baseline; pilot not yet evidence of adoption. |
| [Checkpoint precision](https://github.com/Sangaa/ARGO-Library/blob/2333cacc09164b8bc37a9be9e8fc2950c3d0a40d/cards/research-route-checkpoint-precision-20261127-r04.json) | SOURCE_ONLY | Missing index entries and invented time precision. | Store readback and hashes cover local identity; discovery, full references and honest timestamp precision remain gaps. |

## Evolution loop (proposal; no new governance gate)
1. Capture a reproducible observed failure with source, environment, input, actual output and limitations. Keep user reports distinct from replay evidence.
2. Retrieve relevant own-seat and cross-seat cards; look for a repeated mechanism rather than merely similar wording.
3. Map the mechanism to the smallest affected component. Prefer a negative regression fixture and a targeted fix over adding a new tool.
4. Test the original failing case, nearby positive cases and interactions. Retain false positives and false negatives. Never relabel an unrun test as passed.
5. Integrate under existing repository conditions. Check exact artifact and readback. Have WASL's independent pilot report actual behavior.
6. Record transfer and outcome with the existing Library convention. Compare repeated attempts, completed work with evidence, false stops, unnecessary checks and cost before/after on comparable tasks. No numerical improvement claim until observations exist.
7. Repeat on new failures; do not make card review a new blocker or automatically promote canonical knowledge.

Current implementation increment: the decision interface accepts a resume_request and invokes recovery routing itself. A prepared resume goes through the existing decision path. An unresolved checkpoint retains the reconciliation result and exposes only declared-disjoint candidates, never an executable next action. This is an integration fix, not live session control. The independent pilot requested at the house coordination channel remains pending; no results inferred.

Priority after integration: (1) capability and exact target observation, (2) trustworthy command/outcome receipts, (3) actual pilot regression and behavior metrics. No separate memory store, new approval ceremony or paid infrastructure required by this design.

Implementation follow-up: the first priority now has a bounded local Git read probe integrated into the decision interface. Six real-fixture controls distinguish target mismatch, missing capability evidence and actual read observation. Remote ruleset and write capability remain separate unresolved observations. No session label is treated as a capability.

## Independent pilot feedback R02 (2026-12-14)

WASL reported actual local CLI execution and a manually executed Git alternative with readback, on earlier pinned Research/Library revisions. A lexical false-positive case (a plant-pollination query containing a merge-related term) confirmed the relevance gap; normal Chat Python/Git commands ran, but remote DNS/checkout acquisition failed. Neither finding is an automated platform-wide claim. The first corrective increment adds a task/card-bound applicability judgment and negative regression controls, preserving independent work when no card applies. It does not automate semantic relevance. The transport obstacle is a separate open issue; test a bounded source-delivery route rather than infer incapacity from failed DNS. Independent replay on the updated version remains needed.

## Source transport follow-up

A frozen public capsule plus verified installer now separates code acquisition from Git checkout acquisition. The exact source revision is `e22008ec0c43df4c8b952947be8c84291c90dbf4`; CI compares the bytes and runs the decision CLI in an empty directory. This does not reconstruct the Library corpus or live target checkout, and is not proof that normal Chat can transfer the two files. The independent pilot should test that bridge specifically, not rerun all previous controls.

## Selected experience transport integration

The decision adapter now invokes the actual Library engine in explicit selected-corpus mode, with the executable Library sources frozen at a known commit. The test copies candidate kernel files and extracts a pinned Library runtime into new directories. This addresses local clone dependence for these bounded operations only. The prior R01 frozen kernel must be updated separately after the adapter is merged. Source delivery into Chat and independent retest remain open.

## Frozen integrated pilot R02

Freeze the merged adapter source and preserve R01. The bounded runner verifies two capsules, records actual output and exit, and checks alternate method plus eight-card retrieval without a clone. Independent normal-Chat source delivery is still open. No new platform permission or task dispatch is introduced.

## Command evidence increment R01

The earlier reported-run provenance card motivates an explicit operator-side command recorder: write intent first, capture actual output/exit, verify the bound receipt, keep unknown effects unresolved. This is separate from the existing effect witness and must not promote a zero exit to DONE. A future adapter can associate verified receipt references with the ledger after an independent test. No platform control or secret-bearing public logs.

## Command receipt integration increment

The decision interface can now read optional attempt-bound local receipts, without exposing argv or raw output in its response. Zero exit cannot upgrade reported DONE. Unresolved/timed-out claims require reconciliation; independent candidates remain visible as unverified possibilities. Cross-cycle receipt claims and live external effect verification remain separate. This is a candidate-code extension; the frozen R02 pilot remains unchanged.

## Process-interruption recovery experiment R01

[Exact executed harness, raw results and limitations](../horus-cycle-exchange/HORUS_R03_INTERRUPTION_RECOVERY_R01_20261215.md). Existing R03 was used without modification. Two local runs returned exit 0; a real process interruption occurred after a synthetic non-idempotent effect and before receipt publication. Persisted checkpoint plus caller-observed reconciliation selected the independent next task instead of blind replay. This is not a live Chat-session restart or general learning result. Next independent consumer test is specified in the record.

## Divergent checkpoint authority experiment

[R03 fork controls, raw evidence and scope](../horus-cycle-exchange/HORUS_R03_CHECKPOINT_AUTHORITY_R03_20261215.md). Two individually valid siblings yielded different STOP/continue decisions with the same observed task state; reversing mtime changed a caller's heuristic without changing content. Explicit current STOP overrode the active pointer. No new kernel behavior or authority mechanism claimed.

## Task-relevant retry condition experiment R06

[Executed controls and scope](../horus-cycle-exchange/HORUS_R03_RETRY_CONDITION_R06_20261215.md). The same unchanged R03 cycle guard receives three different caller condition encodings. Whole-snapshot hash required four actual worker attempts (three failures); constant required one but missed feasible delivery; predeclared task predicate required two (one failure) and delivered exact bytes. This tests task-specific abstraction, not learned semantic diagnosis or independent-session improvement.
