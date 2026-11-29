# F09 — MINIMUM SUFFICIENT DIAGNOSTIC HISTORY

Status:
`THOTH LOCALLY EXECUTED TEMPORAL-SIGNATURE TOY MODEL`

## Question

How much historical context must a system retain to distinguish faults that share the same current symptom?

## Model

Four candidate paths all terminate in:
`SLOW`.

Immediate prior event is also shared:
`WAIT`.

Histories:
- MEMORY_PRESSURE_PATH;
- AUTH_REFRESH_LOOP;
- RETRY_STORM;
- DB_CONTENTION.

## Result

Current symptom only:
not discriminating.

One pre-symptom event:
`WAIT`.

All four remain indistinguishable.

Two pre-symptom events:
each class becomes unique in this declared model.

Three events:
also unique, but adds history without increasing class distinguishability here.

Therefore the bounded model has:

`MINIMUM SUFFICIENT CONTEXT LENGTH = 2 PRE-SYMPTOM EVENTS`.

## Important correction

"Record more" is not automatically better.

More history can add:
- privacy exposure;
- storage cost;
- processing cost;
- spurious correlations;
- retention obligations;
- attack surface.

Too little history loses temporal mechanism.

Candidate design problem:

`MINIMIZE HISTORY COST SUBJECT TO REQUIRED DIAGNOSTIC DISTINGUISHABILITY`.

## Dependency on abstraction

The result "2" is NOT a universal number.

It depends on:
- event vocabulary;
- fault universe;
- timing abstraction;
- observation quality;
- whether multiple faults are allowed;
- whether history events are missing/noisy;
- diagnostic goal.

Changing event abstraction can change the required history length.

## Connection to diagnostic stations

Spatial observability asks:
`WHICH LOCATIONS / TESTS MUST I OBSERVE?`

Temporal observability asks:
`HOW FAR BACK MUST I REMEMBER?`

Both can be optimized under cost.

This suggests a larger design space:

`DIAGNOSTIC INFORMATION = WHERE × WHAT × WHEN`.

## Long-horizon question

Could a system adapt retention dynamically?

Example:
- keep cheap summaries normally;
- expand evidence retention around anomaly onset;
- preserve only the minimal causal neighborhood after resolution;
- drop unrelated high-volume detail.

This may give better evidence with lower privacy/storage cost than permanent maximal logging.

## Boundary

This is a tiny deterministic signature model.

No production retention policy or privacy guarantee is established.
