# F00 — DIAGNOSTIC-STATION MINIMALITY / DIAGNOSABILITY

Status: `THOTH LOCALLY EXECUTED MODEL / NOT ANDROID RUNTIME EVIDENCE`

## Question

How little local self-knowledge is enough for a system to narrow its own failure domain?

## Toy model

Four local stations:
- D1 ingress acceptance;
- D2 worker progress;
- D3 durable-store progress;
- D4 egress/ack progress.

The station values are deliberately direct observations, not labels such as "network failure" or "DB bug".

## Experiment 1 — reduce instrumentation

Four candidate faults were assigned direct station signatures:
- ACK_PATH_LOSS;
- WORKER_STALL;
- DB_LOCK;
- INGRESS_DROP.

Brute-force search over station subsets found that four stations were not necessary for this bounded fault universe.

Minimal distinguishing subsets:
- `D1 + D3`;
- `D2 + D3`.

Correction:
`MORE DIAGNOSTIC STATIONS != MORE NECESSARY INFORMATION`.

Station placement can be treated as an optimization problem over distinguishability and cost.

## Experiment 2 — force an observability limit

A fifth candidate fault was added:

`REMOTE_PEER_CRASH_AFTER_COMMIT`

Its local observation signature was intentionally identical to `ACK_PATH_LOSS`:

`accepted / completed / committed / sent_no_ack`.

Result:
no subset of D1..D4, including all four stations, could distinguish the two causes.

Therefore:

`NO LOCAL ALGORITHM CAN RECOVER INFORMATION THAT THE OBSERVATIONS DO NOT CONTAIN.`

Correct output is not a fabricated root cause.

Correct output is a candidate set / uncertainty statement:

`CAUSE ∈ {ACK_PATH_LOSS, REMOTE_PEER_CRASH_AFTER_COMMIT}`

and:

`MISSING EVIDENCE = external peer observation or lower-layer network evidence`.

## Learning

The diagnostic architecture needs two separate questions:

1. `LOCALIZATION`: which fault domains remain compatible with observations?
2. `DIAGNOSABILITY`: are the available observations sufficient to distinguish the remaining candidates at all?

A system should be allowed to terminate diagnosis with:
`AMBIGUOUS UNDER CURRENT OBSERVABILITY`.

That is stronger than confident guessing.

## Simplicity consequence

Do not add a checkpoint merely because it is possible.

Add a checkpoint when it:
- separates otherwise-confusable failure signatures;
- protects an important invariant;
- materially reduces fault-domain entropy;
- or supplies evidence required for recovery/authority.

## Boundary

This toy experiment proves only the algorithmic point for the declared signatures.
It is not evidence that these signatures model a real network correctly.

Future work:
- assign observation cost;
- handle noisy/probabilistic tests;
- handle multiple simultaneous faults;
- handle delayed observations;
- choose adaptive next tests rather than a fixed station set.
