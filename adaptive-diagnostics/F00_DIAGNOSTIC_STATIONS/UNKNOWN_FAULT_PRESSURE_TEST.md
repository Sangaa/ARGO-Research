# UNKNOWN-FAULT PRESSURE TEST

Status:
`THOTH LOCALLY EXECUTED ALGORITHMIC MODEL`

## Question

What should a diagnostic engine do when reality contains a fault class that is absent from its model?

## Case 1 — detectable novelty by contradiction

A synthetic unknown fault emits:
- D2 = completed;
- D3 = not_committed.

After D2, the known model retains:
- ACK_PATH_LOSS;
- REMOTE_PEER_CRASH_AFTER_COMMIT.

Both require D3 = committed.

Observed:
`D3 = not_committed`.

Candidate set becomes empty.

Correct interpretation:
`NO KNOWN CLASS FITS CURRENT EVIDENCE`.

Do NOT:
- choose the nearest known class;
- fabricate a root cause;
- silently widen a known class.

Candidate terminal state:
`MODEL_INCOMPLETE / UNKNOWN_FAULT_CANDIDATE`.

## Case 2 — undetectable novelty by observational mimicry

A different synthetic unknown fault is assigned exactly the same observable signature as ACK_PATH_LOSS under D1..D4+E1.

The diagnostic engine ends at:
`ACK_PATH_LOSS`.

But the true synthetic generator was a distinct unmodeled cause.

Therefore:

`UNIQUE MATCH WITHIN THE MODEL != PROOF THAT REALITY CONTAINS NO UNMODELED EQUIVALENT CAUSE`.

This is a fundamental open-world limitation.

## New distinction

Three terminal diagnostic states are now required:

1. `IDENTIFIED_WITHIN_MODEL`
   One modeled class remains compatible.

2. `AMBIGUOUS_WITHIN_MODEL`
   Multiple modeled classes remain compatible under current observations.

3. `MODEL_CONTRADICTED`
   No modeled class remains compatible.

A fourth meta-warning may accompany state 1:

`OPEN_WORLD_NOVELTY NOT EXCLUDED`.

## Architectural consequence

A self-diagnostic system should not be designed as a closed classifier that must always emit a known fault label.

It needs an explicit escape hatch for:
- contradictory evidence;
- novel failures;
- sensor/model drift;
- model version mismatch.

## Pattern-history consequence

Longitudinal pattern learning may help discover repeated unknown clusters, but repetition alone does not establish a cause.

A repeated `MODEL_CONTRADICTED` signature may justify:
- preserving the pattern;
- assigning a provisional cluster id;
- requesting richer evidence;
- later creating a new candidate fault class after investigation.

It should not silently become a canonical disease label.

## Boundary

This is a deterministic toy model.
Real unknown-fault detection with noisy data requires stronger statistical and causal treatment.
