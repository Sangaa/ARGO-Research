# F10 — ADAPTIVE EVIDENCE RETENTION

Status:
`THOTH LOCALLY EXECUTED RETENTION TOY MODEL`

## Question

Can a system preserve useful temporal evidence without retaining every detailed event indefinitely?

## Candidate pattern

`ROLLING PREHISTORY BUFFER`
→ anomaly trigger
→ `FREEZE PREHISTORY`
→ collect bounded post-trigger evidence
→ preserve a diagnostic episode.

This is similar in spirit to a flight recorder, not permanent maximal logging.

## Toy setup

- total stream = 1000 events;
- anomaly begins at event 700;
- diagnosis requires 25 events before anomaly onset;
- diagnosis requires 10 events after onset;
- detector notices anomaly 8 events late.

Test ring sizes:
20, 30, 34, 40.

## Results

Ring 20:
- retained 30 events;
- required-window coverage ~61.1%;
- earliest causal context lost.

Ring 30:
- retained 40;
- coverage ~88.9%;
- four required prehistory events lost.

Ring 34:
- retained 44;
- complete declared causal-window coverage.

Ring 40:
- retained 50;
- also complete, but keeps extra context.

For this exact model:

`MINIMUM RING = REQUIRED_PREHISTORY + DETECTOR_DELAY + 1 = 34`.

## Learning

Detection latency consumes diagnostic memory.

A system cannot recover pre-trigger evidence that its rolling buffer already discarded.

Therefore retention design depends on at least:
- how far causes can precede symptoms;
- maximum useful detector latency;
- post-event evidence needs;
- event abstraction;
- storage/privacy budget.

## Stronger design principle

`RETENTION SHOULD FOLLOW DIAGNOSTIC NEED, NOT LOGGING HABIT`.

Potential strategy:
- lightweight rolling summaries normally;
- richer bounded prehistory around high-value boundaries;
- freeze/expand around anomaly;
- retain a minimized resolved episode;
- discard unrelated detail under policy.

## Failure modes

Adaptive retention can itself fail.

### Detector never fires
Evidence remains in the rolling buffer only until eviction.

### Detector fires too late
Early causal context is lost.

### Process dies before volatile buffer persists
In-memory prehistory can disappear.

### Trigger is too sensitive
Storage explodes through false episodes.

### Trigger is too weak
Rare novel faults may leave no preserved rich evidence.

## New architectural question

Should the rolling buffer be:
- volatile;
- periodically durable;
- OS-supported;
- crash-safe journaled;
- split by evidence value?

There is no universal answer.

Write amplification, flash wear, privacy, crash semantics and diagnostic value matter.

## Boundary

The 34-event result is specific to this synthetic model.

It is not a universal retention recommendation.
