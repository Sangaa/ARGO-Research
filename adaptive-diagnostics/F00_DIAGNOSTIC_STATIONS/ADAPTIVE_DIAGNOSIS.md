# ADAPTIVE DIAGNOSIS — COST-AWARE TEST ESCALATION

Status: `THOTH LOCALLY REASONED + EXECUTED TOY COST MODEL`

## New question

If local stations cannot distinguish every fault, should an expensive external diagnostic source be enabled all the time?

Not necessarily.

## Toy costs

Local station subset:
- D1 cost = 1
- D3 cost = 2
- local localization cost = 3

External disambiguating probe:
- E1 cost = 5

Fault prior used only for this toy calculation:
- ACK_PATH_LOSS = 0.10
- REMOTE_PEER_CRASH_AFTER_COMMIT = 0.05
- WORKER_STALL = 0.30
- DB_LOCK = 0.30
- INGRESS_DROP = 0.25

D1+D3 isolate all except:
`{ACK_PATH_LOSS, REMOTE_PEER_CRASH_AFTER_COMMIT}`.

Probability of entering that ambiguous class in the toy model:
`0.15`.

## Strategies

Always-on expensive evidence:
`3 + 5 = 8` cost units.

Adaptive escalation:
`3 + (0.15 × 5) = 3.75` expected cost units.

## Learning

Candidate design rule:

`CHEAP LOCALIZE -> TEST DIAGNOSABILITY -> ESCALATE EVIDENCE ONLY FOR REMAINING AMBIGUITY`

This is stronger than:
`LOG EVERYTHING ALWAYS`.

It also gives a concrete simplicity criterion:
a diagnostic mechanism should justify itself by the ambiguity it removes relative to its cost.

## Formal connection discovered

For a fixed candidate-fault universe, every observation/test separates some pairs of faults.

Selecting a minimum test set can therefore be viewed as covering all fault pairs that must be distinguishable.

This connects the learner's "diagnostic stations" idea to the established Minimum Test Collection / Minimum Test Set family.

With multiple simultaneous faults, delayed outcomes, noisy tests or changing fault state, the problem becomes substantially harder; dynamic fault-diagnosis literature uses set-covering-style formulations.

## Important boundary

The probability values and costs above are invented toy values.
They do NOT estimate real production rates or telemetry cost.

The durable result is the architecture pattern:
`LOCAL CHEAP EVIDENCE FIRST; EXPENSIVE EXTERNAL EVIDENCE CONDITIONALLY`.
