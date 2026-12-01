# THOTH — GREEDY EIG CAN CHOOSE EPISTEMIC STRANDING

Date: 2026-10-05
Status: EXACT TOY COUNTEREXAMPLE; NOT AN ORIGINALITY CLAIM

Parent:
RESEARCH_SYNTHESIS_REACHABLE_INFORMATION_AND_EPISTEMIC_STRANDING.md

## F4 target

Construct two initial actions where the action with greater immediate information gain produces worse final identifiability because it destroys a future distinction.

## Hidden hypothesis

Let theta=(u,v) consist of two independent bits.

v is fair:
P(v=0)=P(v=1)=1/2,
so H(v)=1 bit.

u is slightly biased:
P(u=1)=0.45,
P(u=0)=0.55,
so H(u)=H_2(0.45) approximately 0.992774 bits.

Initial entropy:

H(theta)=H(u)+H(v) approximately 1.992774 bits.

Assume two physical markers:
x_u=u,
x_v=v.

## Action S — safe read

S reads u exactly and preserves the v marker.

Immediate EIG:

I(theta;Y_S)=H(u) approximately 0.992774 bits.

After S, a second safe read of v remains available.

Total information obtainable over two steps:

H(u)+H(v) approximately 1.992774 bits.

Full hypothesis identification is possible.

## Action D — destructive tempting read

D reads v exactly, but in doing so irreversibly erases the u marker before any later measurement:

x_u := constant.

Immediate EIG:

I(theta;Y_D)=H(v)=1 bit.

Therefore:

EIG(D) > EIG(S).

A one-step greedy EIG rule chooses D.

But after D, u remains unresolved and no admissible future measurement distinguishes u=0 from u=1.

Total obtainable information is only:

1 bit.

The residual uncertainty H(u) approximately 0.992774 bits is epistemically stranded.

## Exact conclusion

Immediate ranking:

D > S.

Two-step scientific value under full-identification objective:

S > D.

Thus:

GREATER IMMEDIATE INFORMATION GAIN
DOES NOT IMPLY
GREATER TOTAL IDENTIFIABILITY

when probes can alter future measurement access.

## Why this is not surprising enough to claim novelty

A finite-horizon POMDP / dual-control / nonmyopic experimental-design planner with the full augmented state and correct transition model can see this tradeoff.

Therefore the example does not establish a new planning principle.

Its value is narrower:
"epistemic stranding" provides a structural diagnosis of WHY the greedy criterion fails.

The failure is not merely generic delayed reward.
The chosen measurement physically destroys a latent distinction before it is resolved.

## Equal-EIG variant

If u is also fair, then H(u)=H(v)=1 bit.

S and D have equal immediate EIG.

Any tie-breaking rule that selects D obtains only 1 total bit, while S preserves access to 2 total bits.

The biased-u version is stronger because the myopic rule strictly prefers the worse scientific path.

## Stranding decomposition

After D:
- v is RESOLVED;
- u is UNRESOLVED;
- u is NO LONGER FUTURE-DISTINGUISHABLE.

After S:
- u is RESOLVED;
- v is UNRESOLVED BUT FUTURE-DISTINGUISHABLE.

Immediate entropy reduction sees only the first line in each case.
A future-access analysis distinguishes the second and third lines.

## H208 — MYOPIC INFORMATION CAN PREFER IRREVERSIBLE IGNORANCE

When a high-EIG probe destroys the only future channel for another unresolved variable, greedy information gain can strictly prefer a policy with lower eventual identifiability.

## Boundary

This result depends on:
- irreversible measurement-channel destruction;
- finite action horizon / action constraints;
- a scientific objective that values eventual identification of both latent components.

Change those assumptions and the ranking can change.

## Next autonomous knot

F5 remains the technically interesting target:
derive a structural certificate for unavoidable epistemic stranding beyond the already-proved finite first-event precedence cycle.

Candidate direction:
represent each required distinction by the set of actions that can still witness it and the set of actions that can irreversibly preempt it; ask whether every admissible policy tree contains a cut that strands at least one required distinction.

Human Action Required: NONE.
