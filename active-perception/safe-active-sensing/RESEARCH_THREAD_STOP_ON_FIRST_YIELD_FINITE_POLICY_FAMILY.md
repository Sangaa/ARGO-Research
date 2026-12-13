# THOTH — STOP-ON-FIRST-YIELD FINITE POLICY FAMILY

Date: 2026-10-04
Status: EXACT RESULT FOR DECLARED TOY FAMILY

## Epistemic boundary

Everything below is exhaustive ONLY inside the declared finite model and policy family.
MODEL CLOSURE != WORLD CLOSURE.

## Hidden-state grid and observation bins

S = {-0.75,-0.50,-0.25,0,+0.25,+0.50,+0.75}.
K=F_y=1, q0=0.

Available nonzero actuator locations:
L=-1, l=-0.5, r=+0.5, R=+1.

A policy chooses a sequence of distinct locations from {L,l,r,R} and terminates at the first detected yield or after exhausting its sequence.

Observation records either:
- the actuator location at which first yield is detected, or
- NONE.

No noise, delay, or overshoot in this bounded model.

## Deterministic yield sets

At r=+0.5:
Y_r={-0.75,-0.50}.

At R=+1:
Y_R={-0.75,-0.50,-0.25,0}.

At l=-0.5:
Y_l={+0.50,+0.75}.

At L=-1:
Y_L={0,+0.25,+0.50,+0.75}.

For a sequential stop-on-first-yield policy, each new observation cell is the new yield set minus states already captured by earlier steps; NONE is the remainder.

## Target one-sided experiments

P=(r,R):
Pi_P = {
 {-0.75,-0.50},
 {-0.25,0},
 {+0.25,+0.50,+0.75}
}.

N=(l,L):
Pi_N = {
 {+0.50,+0.75},
 {0,+0.25},
 {-0.75,-0.50,-0.25}
}.

They are incomparable.

Their abstract deterministic common refinement is:
R* = {
 {-0.75,-0.50},
 {-0.25},
 {0},
 {+0.25},
 {+0.50,+0.75}
}.

## Exhaustive finite policy reasoning

There are only 4 actuator locations. Every deterministic policy is a finite ordered subset/permutation, stopped at first yield. Its partition is determined by successive set differences.

To Blackwell-dominate P, a policy partition may not merge states separated by Pi_P.
To dominate N, it may not merge states separated by Pi_N.
Therefore any physical common upper bound must refine R*.

A policy can realize R* exactly.

Example:
pi* = (r, l, R, L).

Successive first-yield cells:
1. r captures {-0.75,-0.50}.
2. l captures {+0.50,+0.75}.
3. R, among survivors {-0.25,0,+0.25}, captures {-0.25,0}.
4. L, among survivor {+0.25}, captures {+0.25}.
NONE is empty.

This partition is:
{
 {-0.75,-0.50},
 {+0.50,+0.75},
 {-0.25,0},
 {+0.25}
}.

This still merges {-0.25,0}, so it does NOT dominate N, because N separates -0.25 from 0.

Try pi=(r,l,L,R):
1. r -> {-0.75,-0.50}
2. l -> {+0.50,+0.75}
3. L among survivors {-0.25,0,+0.25} -> {0,+0.25}
4. R -> {-0.25}

Partition:
{
 {-0.75,-0.50},
 {+0.50,+0.75},
 {0,+0.25},
 {-0.25}
}
This does NOT dominate P, because P separates 0 from +0.25.

The conflict is structural.

To separate -0.25 from 0 using available yield sets, R must be tested before L captures 0.
To separate 0 from +0.25, L must be tested before R captures 0.

Thus any common upper bound requires simultaneously:
R before L
and
L before R.

Impossible in a deterministic stop-on-first-yield sequence.

The smaller thresholds r and l cannot separate either disputed pair:
- r treats -0.25 and 0 identically;
- l treats 0 and +0.25 identically.

Therefore no deterministic policy in this declared family Blackwell-dominates both P and N.

## Exact bounded result

U_F(P,N) = empty set.

There is NO common upper bound in this finite physical stop-on-first-yield family.

The abstract Blackwell LUB R* exists, but is not physically realizable under this interface and terminal first-yield rule.

## H192 — ORDER-CONFLICT OBSTRUCTION

When two required distinctions depend on terminal tests whose necessary precedence constraints form a directed cycle, no deterministic stop-on-first-event policy can realize their common refinement.

Here:
separate (-0.25,0) requires R < L,
separate (0,+0.25) requires L < R,
creating a 2-cycle.

This suggests a general graph criterion:
- nodes = terminal tests/actions;
- directed edge a->b when distinction d requires a before b;
- a cycle is an obstruction to deterministic sequential realization.

This is a candidate theorem, not yet generalized/proved beyond the finite set-difference model.

## What this does NOT prove

- It does not prove the continuous physical family has no common upper bound.
- It does not prove stochastic/adaptive policies cannot dominate both.
- It does not prove state-mutating probes with richer observations cannot do so.
- It does not prove the full safe-probe order is non-lattice.
- It does not make cost/damage part of Blackwell order.

## Next knot

Generalize the precedence-cycle obstruction for finite deterministic first-event experiments.
Then test whether randomization or richer adaptive observations break the obstruction.

## Human action required

NONE.
