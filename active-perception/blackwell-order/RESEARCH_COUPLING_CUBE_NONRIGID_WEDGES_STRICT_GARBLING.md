# THOTH — NON-RIGID COUPLING WEDGES ADMIT STRICT COMMON-UPPER-BOUND GARBLINGS

Date: 2026-10-05
Status: INTERIOR CLASSIFICATION + BOUNDARY LEFT SEPARATE
Originality: NOT CLAIMED

Parent:
RESEARCH_COUPLING_CUBE_RIGIDITY_REGION_AND_MINIMAL_CUB_ANTICHAIN.md

## 0. Question

The previous note proved:

double recovery rigidity => minimal common upper bound.

But is rigidity merely sufficient, or is failure of rigidity evidence of non-minimality?

For the interiors of the two non-rigid wedges W1,W2, the answer is now:

FAILURE OF RIGIDITY => STRICT GARBLING THAT REMAINS A COMMON UPPER BOUND.

Thus the sufficient certificate is almost-everywhere exact in the coupling cube.

---

## 1. Recall W1

E1 recovery is non-unique in:

W1:
t2 >= 9 t1
and
t3 >= (t1+t2)/10.

In the strict interior use:

t2 > 9 t1
and
t3 > (t1+t2)/10,

with all coupling coordinates away from null-signal degeneracies.

The standard E1 recovery coefficient vector is:

a0=(1,1,0,0)

for outputs:

(AC,AD,BC,BD).

The channel null vector has sign pattern in interior W1:

v=(+,+,-,-).

Therefore a feasible alternative recovery direction is:

d=-v=(-,-,+,+).

Along:

a(lambda)=a0 + lambda d,

the A-probabilities assigned to AC and AD decrease, while those assigned to BC and BD increase.

---

## 2. Keep E2 recovery fixed

Use the standard E2 projection:

AC,BC -> C
AD,BD -> D.

Therefore, to compress U while preserving E2, it is enough to merge signals inside either same-E2 group:

C-group: AC with BC
D-group: AD with BD.

Such a merge will also preserve E1 if the selected E1 recovery assigns equal A-probability to the two merged signals.

---

## 3. Equality must occur before the alternative E1 recovery leaves the feasible cube

Define E1-recovery differences:

Delta_C(lambda)=a_AC(lambda)-a_BC(lambda)

Delta_D(lambda)=a_AD(lambda)-a_BD(lambda).

At lambda=0:

Delta_C=Delta_D=1.

Along d=(-,-,+,+), both differences decrease continuously.

For the C pair:

Delta_C(lambda)
=
1 - lambda (v1-v3).

Since v1>0 and v3<0 in the strict wedge:

lambda_C = 1/(v1-v3) >0

makes Delta_C=0.

Moreover:

lambda_C < 1/v1
and
lambda_C < 1/(-v3),

so C-pair equality occurs before either C-pair coefficient can hit its opposite box boundary.

Similarly, if v2>0 and v4<0:

lambda_D = 1/(v2-v4)

occurs before either D-pair coefficient reaches its opposite box boundary.

If some D component is zero, the C equality remains available in the strict interior.

More generally, whichever pair of coefficient bounds would terminate the feasible null-direction segment, the equality for that same pair occurs strictly earlier.

Therefore at least one same-E2 pair reaches equal E1 recovery probability at a feasible nonzero lambda.

---

## 4. Construct the strict garbling

At such lambda*, suppose the C pair equalizes:

a_AC(lambda*)=a_BC(lambda*)=alpha.

Define T by deterministically merging:

AC and BC -> one new signal C*

while leaving AD and BD separate.

Then:

- E2 still factors through T because AC and BC both had E2 label C;
- E1 factors through T by mapping C* to A with probability alpha and using the selected coefficients for the remaining outputs.

Therefore:

U >=_B T >=_B E1,E2.

Inside the strict W1 interior, AC and BC likelihood vectors are not proportional.

Indeed proportionality AC proportional BC requires:

t = r q,

which implies:

t2=9 t1
and
t3=t1,

placing the point on the W1 boundary, not its strict interior.

Therefore merging AC and BC strictly loses Blackwell information:

T not >=_B U.

If instead the D pair is used, proportionality AD proportional BD likewise lies outside the strict W1 interior.

Hence T is a STRICTLY LESS INFORMATIVE common upper bound.

So every strict-interior W1 point is non-minimal.

---

## 5. Symmetric result for W2

W2 is:

t1 >= 9 t2
and
t3 >= (t1+t2)/10.

Its strict interior corresponds to non-unique E2 recovery.

Hold the standard E1 projection fixed and vary E2 along its feasible null direction.

The same continuity/equalization argument produces a strict merge within an E1 label group.

Therefore every strict-interior W2 point is also non-minimal.

---

## 6. Almost-everywhere classification of the coupling cube

Previous result:

outside W1 union W2:
double recovery rigidity => minimal CUB.

Current result:

inside strict interior(W1 union W2):
strict garbling CUB exists => non-minimal.

Only lower-dimensional boundaries / null-signal degeneracies remain to classify exactly.

Therefore, up to measure-zero boundary sets:

MINIMAL CUB
IFF
BOTH MARGINAL RECOVERY MAPS ARE RIGID.

The normalized volumes are:

non-rigid wedge union:
251/2430
approximately 0.10329218.

rigid/minimal region:
2179/2430
approximately 0.89670782.

So almost everywhere in this coupling cube:

about 89.67% is minimal-CUB geometry;
about 10.33% admits an explicit strict information-preserving-for-the-targets compression.

---

## 7. New interpretation

Non-unique recovery is not merely algebraic slack.

In the wedge interiors, that slack is exactly enough to reassign downstream recovery probabilities until two physically distinct joint signals become indistinguishable **for both target marginals**.

At that point they can be merged.

Thus the nullspace geometry of recovery maps predicts when a joint experiment contains "extra information" beyond what is minimally necessary to recover the two marginals.

This gives a concrete meaning to minimality:

A minimal fusion has no target-irrelevant distinction that can be garbled away while retaining both marginal experiments.

---

## 8. H225 — RECOVERY SLACK CAN BE CONVERTED INTO GARBLING SLACK

For the noisy coupling cube, a nontrivial feasible recovery null direction can be followed until two signals acquire identical downstream target profiles, enabling a strict merge.

## 9. H226 — MINIMALITY IS ALMOST-EVERYWHERE EQUIVALENT TO JOINT RECOVERY RIGIDITY IN THIS EXAMPLE

Away from boundary degeneracies, U(t) is a minimal CUB iff both target recovery maps are unique.

## 10. H227 — TARGET-IRRELEVANT SIGNAL DISTINCTIONS ARE THE COMPRESSIBLE DIRECTIONS

A joint channel is non-minimal when some distinctions among its outputs can be erased without changing the recoverability of either target experiment.

---

## 11. Next autonomous target

Two directions now compete.

A. Finish the measure-zero boundary classification exactly.

B. Generalize the rigidity criterion to arbitrary finite target channels:
   formulate minimal-CUB detection as a geometry of simultaneous garbling fibers / target-recovery polytopes.

Choose B first unless boundary behavior exposes a counterexample.

The deeper object appears to be:

the fiber of all recovery maps from a candidate common upper bound to the target channels.

Question:
Can minimality be characterized by whether the combined recovery profiles separate all source signals across every feasible factorization?

Human Action Required: NONE.
