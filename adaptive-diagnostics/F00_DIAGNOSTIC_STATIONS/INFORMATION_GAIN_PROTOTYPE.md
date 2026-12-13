# INFORMATION-GAIN DIAGNOSTIC PROTOTYPE

Status:
`THOTH LOCALLY EXECUTED ALGORITHMIC MODEL`

## Objective

Replace a fixed "run every diagnostic" plan with an adaptive plan that asks:

`WHICH NEXT OBSERVATION REMOVES THE MOST UNCERTAINTY PER UNIT COST?`

## Method

For a bounded deterministic fault universe:
1. maintain the candidate fault set;
2. compute current entropy from toy priors;
3. for each unused test, partition candidates by possible outcomes;
4. compute expected remaining entropy;
5. divide information gain by declared test cost;
6. choose the highest score;
7. observe;
8. remove incompatible candidates;
9. stop at one candidate or at an irreducible ambiguity.

No AI/ML library is used.

## Bounded result

With the declared signatures and toy priors:

- `D2` is selected first;
- it uniquely identifies INGRESS_DROP, WORKER_STALL and DB_LOCK;
- only the `completed` outcome leaves the pair:
  - ACK_PATH_LOSS;
  - REMOTE_PEER_CRASH_AFTER_COMMIT;
- then the expensive external test `E1` is selected.

Per-fault test cost:
- first three classes = 1;
- ambiguous pair = 6.

Expected adaptive cost under the toy priors:
`1.75`.

Always running every declared test:
`11`.

## Important interpretation

The meaningful result is NOT the numeric ratio.

The useful pattern is:

`CHEAP HIGH-DISCRIMINATION OBSERVATION FIRST`
→
`EXPENSIVE TEST ONLY INSIDE A REAL AMBIGUITY CLASS`.

## Correction to earlier thinking

A diagnostic architecture does not merely need:
- enough stations;
- minimal stations.

It can need:
`ADAPTIVE STATION SELECTION`.

The best next diagnostic may depend on what has already been observed.

## Boundaries

This prototype assumes:
- one fault at a time;
- deterministic test outcomes;
- known candidate fault universe;
- declared priors;
- fixed test costs;
- no delayed/noisy observations.

None of these assumptions should be silently generalized.

Future pressure tests:
- multiple simultaneous faults;
- unknown/novel fault;
- noisy observations;
- stale/delayed evidence;
- changing test cost;
- false-positive/false-negative sensors;
- value-of-information versus action/recovery cost.
