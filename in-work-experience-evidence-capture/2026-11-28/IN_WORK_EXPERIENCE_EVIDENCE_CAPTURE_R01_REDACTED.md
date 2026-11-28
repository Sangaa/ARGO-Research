# ARGO R02 | In-work experience evidence capture | Pilot R01

**Task:** #784  
**Owner-originated correction:** capture new experience and learning evidence during real
work, not only after the session.  
**Status:** PROPOSED / ISOLATED BRANCH / NONCANONICAL / LIVE SEAT RECEIPT NOT VERIFIED  
**Derivative class:** PRIVATE_SOURCE_REDACTED_DERIVATIVE

## Candidate operating protocol

When a material observation, failure, correction, improved technique or applicable prior
lesson occurs during authorized work:

1. Capture a short event at the nearest safe checkpoint without interrupting an atomic
   task or terminating the session.
2. Link exact source evidence where available (commit/ref/path/blob, run or test ID and
   relevant input/output). Label it as user-reported, directly observed, tool-reported,
   independently verified or inferred.
3. State one falsifiable learning candidate and its applicability limits. Preserve failed
   attempts and counterevidence; do not promote automatically.
4. At handoff, pass the event ID and source and request receiver readback, decision impact
   and a counterexample where useful. A citation or read receipt alone does not prove
   changed behavior.
5. Treat repeated retellings of one underlying source as one source, not independent
   replications.
6. Continue authorized work within existing ownership, governance, budget and safety
   boundaries. The protocol grants no new write authority, tests or project takeover.

## Candidate event fields

```text
EVENT_ID:
TASK_ID:
ROLE / SELF_CLAIMED_SESSION_ID:
OBSERVED_AT / RECORDED_AT:
SOURCE_REF:
CONTEXT + INPUT:
ACTION:
OBSERVED_RESULT:
FAILURE_OR_COUNTEREVIDENCE:
LEARNING_CANDIDATE:
EVIDENCE_CLASS:
CONFIDENCE / APPLICABILITY:
NEXT_TEST / RECEIVER:
RECEIVER_ACK:
REUSED_IN_DECISION:
```

## Proposed evaluation gates

- **P0 capture:** active chairs produce source-linked entries during existing work,
  including a failure or correction; an independent reader checks exact sources.
- **P1 transfer:** a distinct receiving session reads an original source and reports
  acknowledgement and any decision change; compare with an unassisted baseline when
  feasible.
- **P2 replication:** repeat across distinct chair/task contexts while preserving
  counterexamples and common-source dependence.
- **P3 governed integration:** review, limited entry-point wiring, and normal approval
  before main promotion. Measure actual reuse, recurrence, re-entry time and documentation
  overhead.

If a source is missing, the receiver does not consume it, or capture interrupts real work,
mark the attempt failed or partial and revise the protocol before any wider rollout.
Never assign a retrospective pass.

## Baseline and authority boundary

Before a pilot, record source-verification time, reuse decisions, repeated errors and
checkpoint overhead. Measure the same after. If comparison is unavailable, state UNKNOWN,
not improvement.

This is a research proposal, not an edit to role entry cards or governance. It does not
claim that any chair received or ran the pilot, that an independent review occurred, or
that repository notes prove model-weight learning. The source's live tracking listed
worker receipt, execution, independent review and all-seat deployment as pending.

## Provenance and limits

The source is a private operational design record. This public derivative retains the
abstract protocol and evaluation gates, while omitting private branch paths and internal
source identifiers. The original remains unchanged in the private repository.
