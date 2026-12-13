# F04A — NOISY SENSOR DIAGNOSIS

Status:
`THOTH LOCALLY EXECUTED FIRST-PRINCIPLES PROBABILISTIC MODEL`

## Why this experiment exists

The earlier diagnostic prototypes used deterministic station outputs.

That assumption is too strong.

Real diagnostic observations can be:
- delayed;
- missing;
- sampled at the wrong instant;
- corrupted;
- stale;
- or simply imperfect indicators.

Hard elimination has a dangerous property:
one incorrect observation can delete the true candidate entirely.

## Model

Five modeled single-fault classes.
Five diagnostic tests/stations.
Each test has an explicitly declared toy reliability.

Likelihood model:
- expected observation receives the test reliability;
- remaining probability mass is distributed across alternative outcomes.

No machine-learning library is used.

## Pressure case

Synthetic true class:
`DB_LOCK`.

Observations:
- D1 = accepted;
- D2 = started;
- D3 = committed.

D3 is intentionally wrong for the declared DB_LOCK signature.

## Result after noisy D3

Posterior:
- DB_LOCK = 0.728866
- ACK_PATH_LOSS = 0.161970
- REMOTE_PEER_CRASH_AFTER_COMMIT = 0.080985
- WORKER_STALL = 0.026995
- INGRESS_DROP = 0.001184

The true class remains plausible rather than being hard-deleted.

## Adaptive next-test selection

Among unused tests:
- D4 information gain / cost = 0.202648
- E1 information gain / cost = 0.154318

So the toy policy selects the cheaper D4 first even though E1 has higher raw information gain.

Observed:
`D4 = not_reached`.

Updated DB_LOCK posterior:
`0.929629`.

## Learning

Candidate diagnostic discipline:

`OBSERVATION QUALITY IS PART OF THE EVIDENCE MODEL.`

Do not represent a noisy sensor as a perfect fact merely because the software received a value.

And:

`UNCERTAINTY SHOULD PROPAGATE THROUGH DIAGNOSIS INSTEAD OF DISAPPEARING AT THE FIRST IF-STATEMENT.`

## Important boundaries

The reliabilities and priors are invented toy numbers.

This does not establish:
- calibration;
- real fault frequencies;
- independence among tests;
- correct likelihood models for production systems.

A future real system would need empirical calibration and dependence handling.
