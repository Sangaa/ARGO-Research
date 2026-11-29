# THOTH — FINITE SAFE-PROBE LUB: FIRST COMPUTATION

Date: 2026-10-04
Status: COMPUTED / BOUNDED RESULT
Branch: thoth/open-research-active-perception-20261001

## Question

Does the first declared finite yield-onset-only safe-probe family possess a Blackwell least upper bound (LUB) for the positive and negative directional probes?

## Frozen toy model

- hidden initial state: p0 in {-0.5, 0, +0.5}
- normalized K = F_y = 1
- initial q = 0
- actuator grid: q in {-1,-0.5,0,+0.5,+1}
- observation: first yield onset, including step/direction; otherwise NONE
- ideal stop exactly when onset is detected
- p0 is the target state
- no overshoot/noise/delay in this first computation

Yield condition before any plastic overshoot:
|q-p0| >= 1.

## Four deterministic policies

P: 0 -> +0.5 -> +1
N: 0 -> -0.5 -> -1
PN: positive sweep, then reverse and continue negative if no yield
NP: negative sweep, then reverse and continue positive if no yield

### Observations by hidden state

For P:
- p0=-0.5: yield at q=+0.5
- p0=0: yield at q=+1
- p0=+0.5: NONE

Thus P already induces three distinct outputs on this particular 3-state grid.

For N:
- p0=-0.5: NONE
- p0=0: yield at q=-1
- p0=+0.5: yield at q=-0.5

Thus N also induces three distinct outputs.

For PN and NP, all three states are likewise distinguished.

## Blackwell consequence

Because P and N each already identify every element of the three-state hidden-state grid, each is Blackwell-equivalent to the full-information identity experiment on this finite state space.

Therefore:

P ~_B N ~_B PN ~_B NP ~_B I_3.

So a Blackwell LUB EXISTS in this first finite model, and is unique up to Blackwell equivalence: the full-information class.

This means the first proposed grid is too coarse / the observation alphabet too informative to expose the intended directional incomparability.

## Important correction to the previous return-point intuition

The continuous exact-threshold result gave directional incomparability for 0<Q<2 because each one-sided probe resolves only one interval and lumps the other side.

The finite grid {-0.5,0,+0.5} with Q=1 and exact first-yield location accidentally places each state in a different positive-threshold bin and a different negative-threshold bin. Discretization has therefore collapsed the continuous incomparability.

This is not a failure of Blackwell theory. It is an experimental-design artifact.

FINITE DISCRETIZATION CAN DESTROY THE ORDER STRUCTURE ONE INTENDED TO STUDY.

## New hypothesis H189 — DISCRETIZATION MUST PRESERVE THE DISTINGUISHABILITY RELATION

A finite approximation intended to test an information-order theorem must preserve the relevant equivalence classes of the continuous experiment. A grid that assigns one hidden state per observable threshold bin can spuriously turn a partial experiment into a full-information experiment.

## Consequence for next model

Do NOT use {-0.5,0,+0.5}, delta-q=0.5 as the decisive LUB model.

The next finite model must contain multiple hidden states inside at least one unresolved one-sided region / observation bin, so that:
- P remains genuinely lossy;
- N remains genuinely lossy;
- P and N retain directional incomparability;
- a bidirectional sequential policy can then be tested honestly for whether it supplies a feasible common upper bound.

Two distinct questions must remain separate:

1. Unconstrained sequential family:
   if a physically admissible bidirectional policy can recover the common refinement/full state, a LUB may exist trivially.

2. Budget/damage-constrained family:
   if the common refinement is not admissible because of travel, time, state mutation, overshoot, or damage constraints, the feasible family may have multiple minimal common upper bounds or no common upper bound at all.

Do not infer non-lattice structure from cost restrictions without explicitly defining the admissible policy family.

## Next computation

Construct a refinement-preserving finite channel:
- finer hidden-state grid than threshold-resolution grid, OR
- coarser onset observation bins than hidden-state grid;
- preserve at least one lumped interval on each directional probe;
- compute exact deterministic partitions first;
- only then add finite-step overshoot/state mutation and stochastic sensor noise.

For deterministic experiments, use partition refinement directly before invoking stochastic-kernel solvers.

## Guardrails retained

INCOMPARABILITY != NO LUB.
BLACKWELL ANTICHAIN != PARETO FRONTIER.
INFORMATION ORDER != COST ORDER.
DISCRETIZATION != NEUTRAL.

## Human action required

NONE.
