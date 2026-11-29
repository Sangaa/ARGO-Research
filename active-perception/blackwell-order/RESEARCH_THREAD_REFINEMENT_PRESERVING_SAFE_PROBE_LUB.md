# THOTH — REFINEMENT-PRESERVING FINITE SAFE-PROBE LUB

Date: 2026-10-04
Status: EXACT DETERMINISTIC RESULT

## Purpose

Repair the first finite model, whose hidden-state grid was too coarse and accidentally made each one-sided probe full-information.

## Model

Hidden state:
p0 in {-0.75,-0.50,-0.25,0,+0.25,+0.50,+0.75}.

Normalized K=F_y=1.
Initial q=0.
Actuator/onset locations use q=+0.5,+1 for positive sweep and q=-0.5,-1 for negative sweep.
Observation is first yield-onset bin/location or NONE.
Ideal stop on detected yield; no noise/delay/overshoot yet.

## Positive probe partition P

Yield at +0.5 when p0 <= -0.5:
A={-0.75,-0.50}.

Yield at +1 after surviving +0.5:
B={-0.25,0}.

No positive yield by +1:
C={+0.25,+0.50,+0.75}.

Thus
Pi_P = {A,B,C}.

## Negative probe partition N

No negative yield by -1:
D={-0.75,-0.50,-0.25}.

Yield at -1 after surviving -0.5:
E={0,+0.25}.

Yield at -0.5:
F={+0.50,+0.75}.

Thus
Pi_N = {D,E,F}.

Neither partition refines the other, so P and N are Blackwell-incomparable deterministic experiments.

## Common refinement

The meet of their state blocks / joint observational refinement is the set of nonempty intersections:

A∩D = {-0.75,-0.50}
B∩D = {-0.25}
B∩E = {0}
C∩E = {+0.25}
C∩F = {+0.50,+0.75}.

Call this partition R:
R = {
 {-0.75,-0.50},
 {-0.25},
 {0},
 {+0.25},
 {+0.50,+0.75}
}.

For deterministic experiments ordered by Blackwell informativeness, this common refinement is the least experiment more informative than both P and N, up to relabeling of outputs.

## Physical sequential realization

A stop-on-yield bidirectional policy can realize exactly R.

PN:
- sweep positive first;
- if positive yield occurs, stop;
- if no positive yield by +1, reverse and sweep negative.

Outcomes:
- {-0.75,-0.50}: positive yield at +0.5;
- {-0.25,0}: positive yield at +1, which would appear to lump these two and therefore PN AS DEFINED WITH IMMEDIATE STOP cannot realize R.

This exposes an important physical constraint: the mathematical common refinement assumes access to BOTH experiment outcomes on the same unchanged hidden state. A destructive/terminal first-yield policy cannot necessarily compose P and N after the first positive yield.

Therefore the abstract deterministic LUB R exists in the unrestricted experiment lattice, but its physical realizability by the declared stop-on-yield policy family is NOT automatic.

## Key result

P and N preserve the intended incomparability.

Their abstract Blackwell LUB is R.

But the current physically admissible stop-on-yield sequential family does not yet contain an obvious realization of R, because first yield terminates the probe before the complementary direction can be observed for states that yielded early.

This is precisely the distinction the research needed:

ABSTRACT BLACKWELL LUB != PHYSICALLY REALIZABLE LUB.

## New hypothesis H190 — COMPOSITION REQUIRES STATE-PRESERVING ACCESS

The common refinement of two experiments is physically realizable by sequential probing only when the first probe leaves enough state and access intact for the second probe to supply its complementary distinction, or when an equivalent nondestructive policy exists.

If the first informative event mutates/terminates the state, mathematical information composition can exceed physically available composition.

## Next theorem target

Define the admissible stop-on-first-yield family exactly and determine whether ANY policy in that family Blackwell-dominates both P and N.

Possible outcomes:
1. no common upper bound inside the physical family;
2. one or more common upper bounds but no least one;
3. a physically realizable LUB via an adaptive path not yet considered.

This must be solved before adding cost scalarization or Active Inference.

## Human action required

NONE.
