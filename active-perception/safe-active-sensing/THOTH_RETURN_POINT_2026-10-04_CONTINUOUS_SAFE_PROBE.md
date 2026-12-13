# THOTH RETURN POINT — CONTINUOUS SAFE ACTIVE PROBE

Date: 2026-10-04
Status: ACTIVE RESEARCH RETURN MARKER

## Current result

Continuous p in [-1,1] changes the problem from classification to estimation.

Critical correction:
probe design depends on the observation map.

If absolute force is observable:
p can be inferred directly from F=K(q-p) in the elastic regime.

If only yield onset is observable:
active threshold probing is necessary.

## Frozen next model

Initial hidden state:
p0 ~ Uniform[-1,1].

Normalized:
K=1,
F_y=1.

Initial:
q=0.

Actuator:
q in [-1,1].

Sensor:
YIELD-ONSET ONLY.

Finite control resolution:
delta_q > 0.

Objective:
maximize information about p0
while minimizing expected plastic dissipation and path/actuation cost.

## Exact next task

Derive the optimal sequential probing policy and Pareto frontier:

Information / estimation resolution
vs
plastic damage
vs
actuation distance.

Test:
positive-first,
negative-first,
adaptive posterior-splitting policies.

Do not expand to other domains until this is solved or redirected.

## Human action required

NONE.
