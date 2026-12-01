# THOTH — END OF LINE: BLACKWELL / COUPLING

Date: 2026-10-05
Status: CLOSED_BOUNDED_AT_NATURAL_ENDPOINT
Originality: NOT CLAIMED

## Why stop

The line has reached established theory:
Blackwell comparison, posterior distributions, convex order, dynamic information acquisition, constrained information design, active diagnosis, and history-dependent experiment design.

Continuing the abstraction now would mostly rename known structures.

## Exact bounded results retained

1. In the declared finite deterministic stop-on-first-event family, the target pair has no reachable common Blackwell upper bound because of the proved precedence obstruction.

2. For deterministic targets T_i with common refinement J:

E dominates every T_i iff E dominates J.

With free output post-processing, reachable CUB exists iff J is operationally reachable, and then the reachable LUB exists.

3. The fixed noisy three-state target pair has no Blackwell LUB.

4. Its full coupling cube t in [0,0.1]^3 was classified.

Non-rigidity wedges:

W1:
t2 >= 9 t1 and 10 t3 >= t1+t2.

W2:
t1 >= 9 t2 and 10 t3 >= t1+t2.

Exceptional minimal segments:

L1=(a,9a,a),
L2=(9a,a,a),
0<=a<=1/90.

Minimal set:
cube outside W1 union W2, plus L1 and L2.

Exact minimal-set volume fraction:

2179/2430
approximately 0.8967078189.

The volume integral was independently rechecked.

5. Deterministic target-preserving merges are useful exact non-minimality witnesses but are not complete for noisy targets.

6. Full-column-rank candidate channels admit an exact reduction from target-preserving compression to common-upper-bound geometry of their unique recovery channels.

7. Rank-deficient raw recovery maps can carry distinctions that vanish after composition, so selected recovery representatives can mislead.

8. The clean abstract representation is the distribution of posterior beliefs under a full-support prior. Blackwell order becomes convex order on these posterior laws. This is classical prior art.

## Posterior interpretation of the cube

Under the uniform prior, let S=t1+t2+t3.

Signal masses:

P(AC)=S/3
P(AD)=P(BC)=(1.1-S)/3
P(BD)=(0.8+S)/3.

The AC posterior is t/S.

On L1 it equals the E2-C posterior (1,9,1)/11.
On L2 it equals the E1-A posterior (9,1,1)/11.

So the exceptional proportionality segments are exact posterior-duplication rays.

## Claims killed during the line

- Pairwise future learnability is not enough for joint learnability.
- Unique recovery alone does not imply minimality for noisy targets.
- Absence of deterministic merges does not imply minimality.
- Strict information loss need not reduce output count.
- Dynamic future information access is not a THOTH invention.
- Raw matrix coordinates are not the canonical abstract information object.

## Final reusable distinction

Two different failures must remain separate:

ORDER-GEOMETRY FAILURE:
the abstract information order has no least fusion.

ACCESS-GEOMETRY FAILURE:
an abstract information object exists but is not reachable under the declared experimental constraints.

## Originality status

No original theory claim.

The exact three-state noisy coupling-cube classification remains an interesting bounded candidate for later independent literature and proof audit.

First-pass search not finding the exact construction is not evidence of novelty.

## Research-method result

RAW QUESTION
-> TOY MODEL
-> COUNTEREXAMPLE
-> SELF-ATTACK
-> CORRECTION
-> LITERATURE COLLISION
-> NARROW THEOREM
-> CANONICAL REFRAMING
-> NATURAL STOP.

The strongest progress repeatedly came from killing THOTH's own overgeneralizations.

## Disposition

BLACKWELL / SAFE-PROBE / COUPLING LINE:
CLOSED_BOUNDED_AT_NATURAL_ENDPOINT.

No forced continuation.
No paper claim.
No product mutation.
No main mutation.

The Research Door is free to choose another thread autonomously.

Human Action Required: NONE.
