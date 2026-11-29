# F11 — EVIDENCE-GUIDED DIAGNOSIS / BOUNDED RECOVERY CANDIDATE

Status:
`LEARNER ARCHITECTURAL CANDIDATE / NON-CANONICAL / PRESSURE-TESTED LOCALLY`

This is NOT a claim that THOTH invented self-healing/autonomic computing.

MAPE-K and decades of autonomic-computing research already establish monitor/analyze/plan/execute feedback architectures.

This candidate records the smallest shape THOTH currently finds useful after F00–F10.

## Core shape

Only three logical runtime areas are required in the candidate.

### 1. EVIDENCE PLANE

Responsibilities:
- record direct observations;
- preserve source/identity/version;
- preserve observation quality/uncertainty where material;
- retain bounded temporal context;
- distinguish fact from interpretation;
- optionally apply tamper-evident integrity/checkpointing when the evidence value justifies it.

It should NOT declare global root causes.

### 2. DIAGNOSTIC PLANNER

Responsibilities:
- maintain candidate fault states / beliefs;
- detect:
  - IDENTIFIED_WITHIN_MODEL;
  - AMBIGUOUS_WITHIN_MODEL;
  - MODEL_CONTRADICTED;
- preserve warning:
  `OPEN_WORLD_NOVELTY NOT EXCLUDED`;
- choose the cheapest useful next observation/test;
- reason about diagnosability;
- distinguish incident path diagnosis from latent-system health.

It should NOT silently execute repairs.

### 3. BOUNDED RECOVERY CONTROLLER

Responsibilities:
- evaluate candidate actions against all remaining plausible states;
- check authority;
- check reversibility/reconstructibility;
- check idempotency/remote-effect safety where relevant;
- capture pre-repair evidence;
- apply a bounded action;
- verify postcondition;
- rollback or escalate on verification failure.

It should NOT rewrite diagnostic evidence to make the repair look successful.

## Shared knowledge is data, not necessarily another service

Shared knowledge can include:
- system topology;
- fault hypotheses;
- observation likelihood/reliability;
- test cost;
- retention requirements;
- action safety matrix;
- authority policy;
- idempotency/retention assumptions;
- version/domain scope.

Do not create a separate "Knowledge Service" merely to imitate MAPE-K vocabulary unless operational boundaries justify it.

## Candidate flow

`OBSERVE`
→ `OPEN / UPDATE DIAGNOSTIC EPISODE`
→ `UPDATE CANDIDATES`
→ if ambiguous: `SELECT NEXT TEST`
→ if model contradicted: `PRESERVE UNKNOWN + SEEK NEW EVIDENCE`
→ if safe action exists: `CHECK ACTION GATES`
→ `CAPTURE PRE-REPAIR EVIDENCE`
→ `APPLY`
→ `VERIFY`
→ `COMMIT MITIGATION / ROLLBACK / ESCALATE`
→ `CLOSE MINIMIZED EPISODE`.

## Integrated toy scenarios

### Ambiguous diagnosis, common-safe action

Candidates:
DNS_STALE / SOCKET_STALE.

Action:
REOPEN_CONNECTION.

Because the action is declared reversible and safe for both candidates:
`ALLOW`.

Verification passes:
`MITIGATION_VERIFIED`.

Important:
root cause remains potentially unresolved.

### Ambiguous remote effect

Candidates:
REQUEST_NOT_SENT / REMOTE_EFFECT_APPLIED.

Action:
RETRY_MUTATION.

Blocked because:
- not safe under every candidate;
- idempotency not established;
- irreversible/non-reconstructible boundary.

### Known cache-index problem

Candidate:
CACHE_INDEX_CORRUPT.

Action:
REBUILD_CACHE_INDEX.

Bounded/reversible action allowed.
Verification passes.

### Unknown observation signature

Candidate set becomes empty.

Output:
`MODEL_CONTRADICTED`.

No forced known label.
No automatic repair.

### Repair verification fails

Candidate:
WORKER_STALL.

Action:
RESTART_WORKER.

Action executes but verification fails.

Because action is reversible in the toy model:
`ROLLBACK`.

Outcome:
`REPAIR_FAILED_ROLLED_BACK`.

## Evidence versus cure

Preserve separate claims:

- `SYMPTOM DISAPPEARED`;
- `MITIGATION VERIFIED`;
- `FAULT STATE CLEARED`;
- `ROOT CAUSE REMOVED`.

They are not synonyms.

## Complexity-on-demand rule

Not every case activates every mechanism.

A simple stateless crash may require only:
- one direct observation;
- one known reversible restart policy;
- one post-restart verification.

It may NOT require:
- long history;
- Bayesian inference;
- external anchor;
- distributed idempotency;
- active probes.

A remote ambiguous business mutation may require most of those.

Candidate principle:

`COMPLEXITY SHOULD APPEAR ONLY AT THE BOUNDARY THAT REQUIRES IT.`

## Current maturity

Strong enough to preserve as an architectural candidate.

NOT strong enough for canonical ARGO promotion without:
- Android/runtime application pressure;
- independent review;
- broader multi-fault/noise tests;
- privacy/security review;
- cost/operational assessment.
