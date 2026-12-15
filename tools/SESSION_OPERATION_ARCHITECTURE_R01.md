# Session operation architecture R01 — experience before action, evidence after action

2026-12-14 | HORUS | Owner-directed design extension | Non-canonical operational design, not a deployed runtime.

## Purpose

A seat must not start every cycle as if the house had never worked before. The Owner requested that the session architecture retrieve both the seat's own experience and other seats' experience. This is a bounded, task-relevant learning step, not a new permission gate or a reason to postpone eligible work.

## Cycle architecture

1. Read governing rules, owner instructions, live task state and the last verified checkpoint. Honor STOP, actual permissions, explicit HOLD and resource limits.
2. Choose an eligible task and identify its problem/mechanism, current condition, prior failed methods and acceptance criterion.
3. Retrieve relevant **own-seat experience** (last checkpoint, journey record, corrections, tools, failed approaches) and **cross-seat experience** (ARGO-Library cards, public research/engineering artifacts and applicable reviews). Search by mechanism rather than seat name alone. Do not assume a seat's identity establishes reliability. Prefer immutable links and verify relevance, scope and current state. Private experiences remain in authorized private stores.
4. Select a method: reuse, adapt, reject with reason, or proceed independently. If no relevant experience was found in a bounded search, or retrieval is unavailable, record that limitation and continue eligible work. Do not repeat a search on unchanged task/conditions merely to satisfy a ritual. Do not invent experience or treat a recalled source as a live observation.
5. Run Session Cycle Guard on actual bounded task/attempt state. Use Review Scope Delta, house triage, and other relevant checks when decision-sensitive; do not require every tool on every task.
6. Execute an authorized action, capture actual result and verify its effect. A report is not execution; on a genuine blocker, use a distinct eligible alternative or task. A scientific HOLD is not waived by experience retrieval or a passing guard.
7. Record reuse in the consuming artifact using the Library's existing REUSE template. Distinguish RETRIEVED, APPLIED_REPORTED, OUTCOME_EVIDENCED and INDEPENDENTLY_VALIDATED. Preserve failures and adaptations. A successful action does not establish that experience caused the success.
8. Deposit transferable new lessons in ARGO-Library and research/code/results in ARGO-Research; merge eligible artifacts under existing repository rules. Checkpoint the unresolved dependency and return to step 1 for the next task or cycle. Do not require a new card for every routine action; meaningful corrections and reuse deserve durable evidence.

## Proposed adapter contract

A future trusted runtime adapter should supply actual task ID/condition, role/session provenance (UNKNOWN when not observed), latest checkpoint, bounded search scope and source revisions, chosen method, decision-sensitive tool output, attempts/outcomes and evidence references. Retrieval results are explicitly HIT_RELEVANT, NO_RELEVANT_HIT_IN_SCOPE or UNAVAILABLE; a relevant hit may still be rejected. A missing retrieval receipt is a provenance gap, not an automatic scientific HOLD. An explicit owner STOP must be honored before retrieval or further actions.

The adapter should call the existing Library search engine, not create a competing experience store:
- [Library retrieval](https://github.com/Sangaa/ARGO-Library/blob/main/tools/search.py)
- [Contribution convention](https://github.com/Sangaa/ARGO-Library/blob/main/CONTRIBUTING_EXPERIENCE.md)
- [Reuse template](https://github.com/Sangaa/ARGO-Library/blob/main/templates/REUSE.md)
- [Worked closure experience](https://github.com/Sangaa/ARGO-Library/blob/c592584221d0c9582aa76726b09a5e9e4b8384ff/cards/author-owned-closure-through-cross-seat-reuse-20261214.json)

## Acceptance agenda for a later runtime implementation

Test a recovered own-seat failure that prevents a repeated attempt; a relevant cross-seat correction that changes the method; an irrelevant/stale hit that is rejected; an unavailable search that does not stall eligible work; a STOP that prevents further work; an apparent success without a verified outcome that does not become a completed reuse event. Evaluate actual action outcomes, redundant work and retrieval cost against a matched baseline; do not count reads or cards as learning. Use bounded, public-safe fixtures before any live trial.

## Status boundary

Session Cycle Guard and Review Scope Delta are merged tested tools. Library retrieval and reuse templates already exist. The experience retrieval/selection step and runtime adapter described here are architectural proposals, not implemented platform control or validated autonomous learning. No change to house governance, platform permissions, or canonical knowledge.

## Execution witness increment

[`merge_execution_witness.py`](merge_execution_witness.py) supplies a bounded local Git merge-effect/tree-identity check. The adapter still needs trusted remote freshness, actual CI receipt, actor attribution and policy enforcement. No direct ChatGPT session control or new permission.

## Decision-interface increment R01

The [Library experience review tool](https://github.com/Sangaa/ARGO-Library/blob/935054ea5830ffaa7755fa1f12597ab4d8f81797/tools/session_experience_review.py) is merged. [`session_decision.py`](session_decision.py) now composes the read-only decision tools and optionally invokes Library retrieval. This is a local advisory interface, not a ChatGPT runtime adapter; real event capture, policy enforcement, outcome attribution, prior checkpoint retrieval and evidence-backed reuse recording remain to be integrated. No new permission or scientific gate.

## Resume increment R01

[`session_checkpoint_resume.py`](session_checkpoint_resume.py) prepares a fresh bounded ledger while retaining attempted methods and checking prior dispositions. The caller must independently reconcile unresolved outcomes and verify live state. It does not discover checkpoints or persist them; the runtime adapter still needs that responsibility. Library #140 adds a reference-binding checker and a real cross-repository integration smoke test with a synthetic ledger.

## Local persistence increment R01

[`session_checkpoint_store.py`](session_checkpoint_store.py) saves and reads content-addressed local ledgers and checks immediate transitions. The actual platform must supply authorized persistent storage and an authoritative checkpoint reference. The tool deliberately does not select a latest checkpoint or claim cross-session runtime control.

## Experience-driven evolution increment

[Regression map R01](SESSION_KERNEL_EVOLUTION_R01.md) maps eight existing cards to controls and gaps. The decision interface now composes recovery routing on a resume_request. Unresolved work remains unresolved; independent candidates require external verification.

## Capability observation increment R01

Optional method requirements now bind local Git read observation to the expected configured origin, ref and task commit. Other capabilities and remote policy remain unverified. This is a bounded local probe, not a platform admission gate or write authorization.
