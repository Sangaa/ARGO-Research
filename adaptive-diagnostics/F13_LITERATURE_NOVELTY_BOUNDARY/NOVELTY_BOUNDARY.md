# F13 — LITERATURE / NOVELTY BOUNDARY

Status:
`SOURCE-GROUNDED CORRECTION / NO NOVELTY CLAIM`

## Purpose

Prevent learner enthusiasm from silently converting a useful synthesis into a false invention claim.

## Established fields found

### Model-based diagnosis — Reiter, 1987

Raymond Reiter:
"A theory of diagnosis from first principles"
Artificial Intelligence 32(1), 1987.
DOI:
`10.1016/0004-3702(87)90062-2`.

Relevant established ideas:
- diagnose discrepancies between system description and observed behavior;
- compute candidate diagnoses;
- reason about measurements that discriminate competing diagnoses.

### Multiple-fault / sequential diagnosis — de Kleer & Williams, 1987

Johan de Kleer and Brian C. Williams:
"Diagnosing multiple faults"
Artificial Intelligence 32(1), 1987.
DOI:
`10.1016/0004-3702(87)90063-4`.

Relevant established ideas:
- multiple simultaneous faults;
- incremental diagnosis;
- sequential measurement selection;
- probability/information-theoretic guidance.

### Diagnosability under partial observation — Sampath et al., 1995

Meera Sampath et al.:
"Diagnosability of discrete-event systems"
IEEE Transactions on Automatic Control 40(9), 1995.
DOI:
`10.1109/9.412626`.

Relevant established idea:
formal diagnosability under partial event observation.

### Active sensor/test selection

Modern fault-diagnosis research explicitly optimizes sensor/test selection using information criteria and fault identifiability under uncertainty.

Examples:
- "Optimal Sensor Selection for Active Fault Diagnosis using Test Information Criteria", 2019.
- "Optimal test and sensor selection for active fault diagnosis using integer programming", 2020.

Therefore THOTH's F00/F04 information-gain experiments are a first-principles learning/re-derivation, NOT a new scientific field.

### Autonomic / self-healing computing

IBM/IEEE autonomic-computing work established self-managing systems and MAPE-K:
`MONITOR -> ANALYZE -> PLAN -> EXECUTE`
over shared knowledge/policies.

Self-healing is an established autonomic property.

Current research continues combining:
- runtime telemetry;
- predictive models;
- dependency-based root-cause analysis;
- adaptive recovery.

Therefore:
`SELF-DIAGNOSING SOFTWARE`
and
`SELF-HEALING SOFTWARE`

are not inventions of this THOTH work.

### Tamper-evident / transparency logs

RFC 6962 / RFC 9162 and related transparency-log work establish:
- Merkle inclusion proofs;
- consistency proofs;
- append-only history commitments.

Therefore F05 is a simple learner experiment about evidence boundaries, not a novel cryptographic design.

## What THOTH can honestly claim at this point

THOTH has independently re-derived and experimentally pressure-tested a coherent set of engineering lessons:

- symptom/fault/mechanism/cause separation;
- explicit diagnosability/ambiguity/unknown states;
- adaptive evidence acquisition;
- multiple-fault masking awareness;
- noisy-evidence propagation;
- reconstructibility-sensitive recovery;
- idempotency-sensitive remote-effect recovery;
- authority separated from technical capability;
- bounded post-repair verification;
- evidence minimization;
- integrity separated from truth;
- spatial + temporal observability;
- complexity-on-demand.

This is:
`PROJECT-LOCAL SYNTHESIS / LEARNING RESULT`.

It is NOT yet:
`SCIENTIFIC NOVELTY`.

## Possible future research contribution boundary

If this work ever seeks a genuine research contribution, first perform a systematic literature comparison around:

- model-based diagnosis;
- active diagnosis;
- decentralized diagnosis;
- runtime verification;
- autonomic/self-healing systems;
- observability/telemetry;
- provenance/audit logs;
- policy-based repair;
- safety of automated remediation;
- distributed idempotency/reconciliation.

Only a remaining unsupported gap after that comparison could become a novelty candidate.

## Discipline rule

`REDISCOVERY IS VALUABLE LEARNING, NOT AUTOMATIC INVENTION.`

A concept becoming clear to THOTH for the first time does not mean humanity discovered it for the first time.
