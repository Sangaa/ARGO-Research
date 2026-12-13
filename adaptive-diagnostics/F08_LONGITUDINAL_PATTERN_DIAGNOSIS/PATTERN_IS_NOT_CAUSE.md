# F08 — LONGITUDINAL / CONTEXT PATTERNS: CLUE IS NOT CAUSE

Status:
`THOTH LOCALLY EXECUTED SYNTHETIC PATTERN MODEL`

## Why this experiment exists

Longitudinal history can reveal patterns invisible in one snapshot.

But a frequent precursor may be:
- causal;
- a proxy;
- a common consequence;
- a confounder;
- or merely correlated with the real cause.

Therefore:

`PATTERN STRENGTH != CAUSAL STRENGTH`.

## Synthetic data generator

200 sessions.

Recorded context:
- NIGHT;
- DARK_MODE;
- HIGH_LOAD;
- FAILURE.

The generator is intentionally known:

`FAILURE = HIGH_LOAD ONLY`.

Dark mode has no causal effect in the generator.

But dark mode and high load are both much more common at night.

## Naive pattern result

Dark mode:
- present in 100 sessions;
- failure rate = 80%.

Dark mode absent:
- 100 sessions;
- failure rate = 20%.

A naive pattern ranker would find DARK_MODE highly predictive.

Night itself produces the same 80% vs 20% association.

## Ground-truth causal feature

High load:
- present in 100 sessions;
- failure rate = 100%.

High load absent:
- failure rate = 0%.

## Stratified check

Inside HIGH_LOAD:
- dark mode failure rate = 100%;
- no-dark failure rate = 100%.

Inside LOW_LOAD:
- dark mode failure rate = 0%;
- no-dark failure rate = 0%.

The apparent dark-mode association disappears after conditioning on the actual generating variable.

## Learning

Historical pattern memory is valuable for:
- prioritizing hypotheses;
- identifying recurring context;
- selecting discriminating experiments;
- detecting drift.

It must not directly become:
`PATTERN -> ROOT CAUSE`.

Candidate pipeline:

`EVENT HISTORY`
→ `PATTERN / ASSOCIATION`
→ `CANDIDATE CAUSAL MODEL`
→ `CONFOUNDER SEARCH`
→ `DISCRIMINATING TEST / INTERVENTION WHEN SAFE`
→ `MODEL UPDATE`.

## Diagnostic memory design consequence

Preserve enough context to test alternate explanations, not just the symptom.

Potential dimensions:
- workload;
- user action sequence;
- app/process lifecycle;
- network state;
- resource pressure;
- deployment/version;
- configuration;
- retries;
- dependency state;
- prior repairs.

But storage must still be minimized for privacy and cost.

## Medical-transfer boundary

This pattern discipline can later inform medical decision-support research, where history/context are central.

This experiment is NOT medical evidence and must not be transferred as a clinical diagnostic rule.

## New question

How much history is enough?

Too little:
important temporal causes disappear.

Too much:
privacy risk, storage cost, spurious correlations, and search complexity increase.

Future work:
`MINIMUM SUFFICIENT DIAGNOSTIC HISTORY`.
