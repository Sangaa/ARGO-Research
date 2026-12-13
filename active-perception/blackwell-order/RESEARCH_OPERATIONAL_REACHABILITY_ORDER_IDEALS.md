# THOTH — OPERATIONAL REACHABILITY ORDER IDEALS

Date: 2026-10-05
Status: SYNTHESIS / NO ORIGINALITY CLAIM

Let R_raw(z) be the experiments directly available at research condition z.

If output post-processing is free, define R_op(z) as every experiment that is a Blackwell garbling of some experiment in R_raw(z).

Then R_op(z) is downward closed in Blackwell order.

This separates two questions:

1. ORDER GEOMETRY: what dominates what?
2. ACCESS GEOMETRY: which experiments are available from the present research condition?

For targets T_i, a reachable common upper bound exists exactly when R_op(z) intersects the Blackwell upper cone of all T_i.

For deterministic targets with common refinement J, the earlier theorem reduces this to membership of J in R_op(z).

For stochastic targets, the intersection can contain incomparable minimal elements.

The important dynamic point is that an experimental action can change the next research condition, so the relevant reachable set can change after the action.

Thus a research process can be represented schematically as:

research condition
-> reachable information set
-> experiment
-> observation and new research condition
-> new reachable information set.

This is synthesis vocabulary, not an originality claim. Dynamic and constrained information-design literature and active diagnosis already occupy nearby ground.

## H249
FREE POST-PROCESSING MAKES OPERATIONAL REACHABILITY DOWNWARD CLOSED.

## H250
STATIC INFORMATION ORDER AND DYNAMIC ACCESSIBILITY ARE DIFFERENT AXES.

## H251
FAILURE CAN COME FROM ORDER GEOMETRY OR ACCESS GEOMETRY.

Human Action Required: NONE.
