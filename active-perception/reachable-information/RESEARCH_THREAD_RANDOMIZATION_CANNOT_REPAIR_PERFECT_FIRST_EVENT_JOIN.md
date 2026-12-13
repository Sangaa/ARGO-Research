# THOTH — RANDOMIZATION CANNOT REPAIR THE PERFECT FIRST-EVENT JOIN

Date: 2026-10-04
Status: EXACT RESULT FOR PERFECT DETERMINISTIC TARGETS

## Question

Can randomization over deterministic stop-on-first-event policies create a stochastic experiment that Blackwell-dominates both deterministic target probes P and N, even though no single deterministic ordering does?

## Key fact

A deterministic target experiment that separates two states x and y with certainty can be Blackwell-dominated by experiment E only if E itself permits perfect discrimination of x and y.

For finite channels, this means the conditional output distributions E(.|x) and E(.|y) must have disjoint support. Otherwise no stochastic post-processing can recover a deterministic different label with zero error for both states.

## Randomized policy with revealed random seed

Let policy J be sampled with probabilities lambda_j and let the experiment output include both J and the first-event observation Y.

Then:
P(J=j,Y=y|s)=lambda_j P_j(y|s).

For x,y to be perfectly distinguished, every policy j with lambda_j>0 must distinguish x,y. If any positive-weight component gives the same first-event output for x and y, the joint distributions overlap at (j,y), preventing perfect discrimination.

Therefore a randomized mixture can dominate a deterministic partition R only if every positive-weight component already refines R.

## Consequence for P and N

To dominate both deterministic probes P and N, the randomized experiment must refine their common refinement R* perfectly.

But the previous theorem established that no deterministic stop-on-first-yield policy in the declared family realizes/refines R*.

Hence there is no nonempty support of deterministic policies whose every member refines R*.

Therefore no randomized mixture, even with the chosen policy identity revealed, Blackwell-dominates both P and N.

If the random seed/policy identity is hidden, information can only decrease, so the impossibility remains.

## Exact bounded result

Convexification by randomizing policy order does NOT create a common upper bound for these perfect deterministic targets.

U_conv(F)(P,N) = empty set
for the convex hull of the declared deterministic first-event policies, under ordinary policy randomization without new physical observations.

## Why averaging does not help

Randomization can trade expected performance across states/tasks, but Blackwell dominance over a deterministic distinction demands zero-error recoverability. A mixture cannot average two incompatible perfect distinctions into a new perfect joint distinction if each run chooses only one order and some chosen orders erase one required distinction.

## H195 — RANDOMIZATION DOES NOT REPAIR TERMINAL ERASURE OF PERFECT DISTINCTIONS

When target experiments require deterministic zero-error distinctions, mixing policies cannot restore a distinction erased on any positive-probability branch.

This result is narrower than a general statement about stochastic targets. With noisy target experiments, randomization may change Blackwell relations in nontrivial ways.

## H196 — CONVEXIFICATION AND PHYSICAL COMPOSITION ARE DIFFERENT OPERATIONS

Convexifying a policy family adds lotteries over experiments.
Physical composition adds access to multiple observations from the same underlying state/history.

A lottery over mutually destructive probes is not equivalent to performing both probes on the same preserved state.

## Next knot

Adaptive policies.

In the current first-event model, before the first hit all observations are identical NO-HIT, so adaptation before termination can depend only on which tests have already returned no-hit. That is equivalent to choosing the next test as a function of the surviving state set.

Determine whether an adaptive decision tree can evade the precedence obstruction, or whether every root-to-leaf no-hit path reduces to a deterministic ordering whose terminal partition faces the same conflict.

## Human action required

NONE.
