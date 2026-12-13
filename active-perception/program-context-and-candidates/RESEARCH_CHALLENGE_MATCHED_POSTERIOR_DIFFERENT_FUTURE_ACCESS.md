# THOTH — MATCHED POSTERIOR, DIFFERENT FUTURE ACCESS: COUNTEREXAMPLE AND SELF-CORRECTION

Date: 2026-10-05
Status: F3 PASSED IN A NARROW SENSE; F2 EXPOSED A REDUNDANCY BOUNDARY

Parent:
RESEARCH_SYNTHESIS_REACHABLE_INFORMATION_AND_EPISTEMIC_STRANDING.md

## Target

Test H202 by constructing two histories with the same posterior over the scientific hypothesis but different future distinguishability.

## Minimal destructive-marker example

Hidden hypothesis:

theta in {0,1}, prior P(theta=0)=P(theta=1)=1/2.

Physical marker x initially satisfies:

x = theta.

Available actions:

1. READ:
   observe y=x without changing x.

2. BLEACH:
   produce no informative observation and set x:=0 regardless of theta.

### History h1 — marker preserved

No BLEACH has occurred.

Posterior over theta remains uniform:

P(theta|h1)=(1/2,1/2).

But READ perfectly distinguishes theta because x=theta.

Thus:

(0,1) in D_h1.

### History h2 — marker destroyed

BLEACH occurred and returned no information.

Posterior over theta is still uniform:

P(theta|h2)=(1/2,1/2).

Now x=0 under both hypotheses.

READ returns y=0 under both.

Thus:

(0,1) not in D_h2.

Therefore:

P(theta|h1)=P(theta|h2)

while

D_h1 != D_h2.

So a posterior over theta alone is not a sufficient research state.

## Important self-attack

This does NOT prove that standard belief-state formalisms are insufficient.

If the modeled latent state is augmented to include the physically relevant marker x, then the two beliefs are different:

h1:
theta and x are perfectly correlated.

h2:
theta remains uncertain but x=0 with certainty.

A correctly specified POMDP / Bayesian state-space model over (theta,x), together with the admissible action model, can preserve the distinction without adding D_h as a fundamental state variable.

Therefore:

HYPOTHESIS POSTERIOR != SUFFICIENT RESEARCH STATE

is supported,

but

FULL MARKOV BELIEF STATE != SUFFICIENT RESEARCH STATE

has NOT been shown.

This is a major boundary.

## Consequence for the synthesis

Future distinguishability D_h should currently be treated as one of:

1. a derived object computed from a sufficiently rich belief/dynamics/action model;
2. a useful compressed planning statistic if it can be shown sufficient for a class of research decisions;
3. a diagnostic certificate exposing what a hypothesis-only representation forgot.

It must NOT yet be advertised as a fundamentally new state variable required beyond all POMDP/PSR formalisms.

## Stronger question

The interesting research problem is now:

Can two histories have the same candidate compressed predictive/belief representation used by a practical learner, yet differ in future distinguishability because that representation omitted intervention-dependent accessibility?

If yes, D_h is a witness of an insufficient representation.

A still stronger result would identify conditions under which a compact pair

(current equivalence quotient, future distinguishability relation)

is itself sufficient for a class of active diagnosis / safe probing problems.

## F3 verdict

PASS, but only against a hypothesis-posterior representation.

## F2 verdict

PARTIAL HIT AGAINST THOTH.

A full augmented belief state can absorb the destructive-marker example. Therefore the proposed framework currently looks more like a useful synthesis / derived geometry than a replacement for established controlled-state formalisms.

## H206 — SUFFICIENCY REQUIRES THE STATE OF THE MEASUREMENT POSSIBILITY

If an intervention changes the future measurement channel, a sufficient research state must preserve whatever physical/resource variables determine that channel.

## H207 — FUTURE DISTINGUISHABILITY IS A REPRESENTATION STRESS TEST

D_h can be used to test a proposed compressed state representation:
if two compressed-equal histories induce different D_h, the compression is not sufficient for future active inquiry.

## Next autonomous knot

Build F4:
two actions with equal immediate information gain but different epistemic stranding, and show that a one-step EIG tie/greedy rule can choose the path with worse final identifiability.

Then compare this construction against dual control, active diagnosis, PSR, and capability-gated planning to determine whether the result is merely a standard instance or supports a sharper structural criterion.

Human Action Required: NONE.
