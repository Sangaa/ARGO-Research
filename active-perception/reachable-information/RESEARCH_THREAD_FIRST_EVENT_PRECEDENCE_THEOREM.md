# THOTH — FIRST-EVENT PRECEDENCE OBSTRUCTION THEOREM

Date: 2026-10-04
Status: THEOREM FOR DECLARED FINITE DETERMINISTIC MODEL

## Model

Let S be a finite hidden-state set.
Each available terminal test a has a hit set H_a subseteq S.

A deterministic first-event policy is an ordered list pi=(a1,...,ak).
For hidden state s, observation is the first test ai in the list for which s in H_ai, or NONE if no test hits.

Therefore each state is labelled by its earliest hitting test.

For two states x,y, policy pi distinguishes x and y iff their earliest hitting labels differ.

## Pairwise precedence lemma

Suppose for a required distinction (x,y):
- every available test that hits x but not y belongs to X_xy;
- every available test that hits y but not x belongs to Y_xy;
- tests hitting both cannot distinguish the pair;
- tests hitting neither are irrelevant.

If the first test among X_xy union Y_xy is from X_xy or Y_xy, the pair is distinguished.
If an earlier test hits both, the pair is merged terminally and cannot later be separated.

Thus realizability of a collection of required distinctions can be represented by ordering constraints only after accounting for common-hit tests that can preempt distinctions.

## Strong two-test obstruction

For tests a,b and states x,y,z, assume:
1. a hits x and y but not z;
2. b hits y and z but not x;
3. no other available test separates x from y before b can preempt them;
4. no other available test separates y from z before a can preempt them.

To distinguish x from y, a must occur before b.
To distinguish y from z, b must occur before a.

Hence no deterministic first-event ordering can satisfy both.

Proof: immediate contradiction a<b and b<a.

## General precedence-cycle theorem

For a finite deterministic first-event system, construct a directed constraint graph G_pi whose nodes are tests. Add edge a->b when preservation of a required distinction forces a to precede b, after eliminating distinctions that have alternative separating tests not represented by that edge.

If every realization of the required distinctions induces a directed cycle of mandatory precedence constraints, then no deterministic first-event policy realizes all required distinctions.

Important qualification:
A cycle in one arbitrarily chosen set of pairwise witnesses is NOT sufficient. Alternatives can route around it. The obstruction is valid only when the cycle is unavoidable across all admissible witness choices.

Equivalently, realizability is an ordering / constraint-satisfaction problem, not merely ordinary cycle detection on a naive graph.

## Application to finite EPP toy

For pair (-0.25,0):
- +1 hits both? Under first-yield sets, +1 hits {-0.75,-0.5,-0.25,0}; -1 hits {0,0.25,0.5,0.75}.
- +1 alone does not distinguish (-0.25,0); it merges them if first.
This reveals a correction to the previous informal precedence explanation.

Recompute carefully:
To distinguish (-0.25,0), -1 must occur before +1:
- -1 hits 0 but not -0.25;
- if +1 occurs first, it hits both and terminates both identically.

To distinguish (0,+0.25), +1 must occur before -1:
- +1 hits 0 but not +0.25;
- if -1 occurs first, it hits both and terminates both identically.

Thus mandatory constraints are:
-1 < +1 for (-0.25,0)
+1 < -1 for (0,+0.25)
which form the same 2-cycle, but the direction labels in the prior note were reversed.

The no-common-upper-bound conclusion remains unchanged; the explanatory precedence directions are corrected here.

## H193 — TERMINAL OBSERVATION CREATES NONCOMMUTATIVE INFORMATION ACQUISITION

For first-event experiments, test composition is order-sensitive because an early common hit can erase distinctions that a later test could have revealed.

Thus, generally:
Information(a then b) != Information(b then a).

This is not quantum noncommutativity; it is classical path/termination dependence.

## H194 — ABSTRACT JOIN REALIZABILITY IS A SCHEDULING PROBLEM

Given target partition/refinement R and terminal tests, physical realization asks whether there exists an ordering (or adaptive decision tree) whose first-hit partition refines R.

For fixed deterministic sequences this is a finite constraint-satisfaction / scheduling problem.

## Next knot

Test randomization:
A randomized mixture over deterministic first-event policies is a stochastic experiment. Determine whether mixing orderings can Blackwell-dominate both P and N even though no deterministic ordering can.

Do not assume convexification restores the missing abstract join.

## Human action required

NONE.
