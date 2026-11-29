# THOTH — NOISY COUPLING CUBE IN POSTERIOR GEOMETRY

Date: 2026-10-05
Status: EXACT MAPPING / NO ORIGINALITY CLAIM

## Setup

Use the uniform prior on the three states.

For coupling vector t=(t1,t2,t3) in [0,0.1]^3, the four joint signal likelihood columns are:

AC=(t1,t2,t3)

AD=(0.9-t1,0.1-t2,0.1-t3)

BC=(0.1-t1,0.9-t2,0.1-t3)

BD=(t1,t2,0.8+t3).

Let S=t1+t2+t3.

## Signal masses

Under the uniform prior:

P(AC)=S/3

P(AD)=P(BC)=(1.1-S)/3

P(BD)=(0.8+S)/3.

So total coincidence S controls the four signal masses.

The direction of t inside the cube controls where the posterior support points lie.

This separates two coupling effects:

TOTAL COINCIDENCE -> signal masses

RELATIVE COUPLING COMPOSITION -> posterior locations.

## Posterior support

For any non-null signal, posterior belief is its likelihood column normalized by its column sum.

Thus:

b_AC = (t1,t2,t3)/S.

b_AD =
(0.9-t1,0.1-t2,0.1-t3)/(1.1-S).

b_BC =
(0.1-t1,0.9-t2,0.1-t3)/(1.1-S).

b_BD =
(t1,t2,0.8+t3)/(0.8+S).

Their weighted barycenter is always the uniform prior.

## Target posterior points

For E1:

A posterior = (9,1,1)/11
B posterior = (1,9,9)/19.

For E2:

C posterior = (1,9,1)/11
D posterior = (9,1,9)/19.

The exceptional minimal segment L1 from the exact cube classification is:

t=(a,9a,a).

Therefore:

b_AC=(1,9,1)/11,

exactly the E2-C posterior.

Likewise L2:

t=(9a,a,a)

gives:

b_AC=(9,1,1)/11,

exactly the E1-A posterior.

This gives a clean posterior interpretation of the proportional-column exception:

on L1 or L2, one joint-signal posterior lands exactly on a target posterior, so the apparent extra split is a duplicate posterior label and can be quotiented without information loss.

## Diagonal coupling

For t1=t2=t3=t>0:

b_AC=(1/3,1/3,1/3),

the prior itself.

Thus the one-parameter U_t family studied earlier inserts a prior-posterior signal whose mass is t while moving the other three posterior support points so that the overall mean remains fixed.

At t=0 the prior signal is null.
At t=0.1 the AD and BC posteriors reach state-simplex vertices for states 1 and 2.

So the earlier continuum of minimal CUBs is a literal continuous deformation of posterior mass/support inside the belief simplex.

## Geometric meaning of the non-rigid wedges

W1:
t2 >= 9 t1
and
10 t3 >= t1+t2.

Because normalization preserves ratios, this is equivalently a cone condition on b_AC:

b2 >= 9 b1
and
10 b3 >= b1+b2.

W2 is the symmetric cone near state 1.

The exceptional rays L1,L2 are the exact target-posterior rays inside those cones.

Thus the matrix wedge classification has a direct belief-simplex image.

## Research consequence

The coupling cube is no longer best viewed as a cube of arbitrary matrix coefficients.

It maps to a family of Bayes-plausible posterior laws.

Its non-lattice/minimal-CUB structure is geometry of posterior distributions under convex order, while the physical coupling mechanism selects which posterior law is realized.

This is the correct abstract layer for the Blackwell part of the research.

## H252
COUPLING HAS A MASS COORDINATE S AND A POSTERIOR-DIRECTION COORDINATE t/S.

## H253
THE EXCEPTIONAL MINIMAL SEGMENTS ARE EXACT POSTERIOR-DUPLICATION RAYS.

## H254
THE COUPLING ANTICHAIN IS A DEFORMATION OF BAYES-PLAUSIBLE POSTERIOR LAWS, NOT MERELY MATRIX SLACK.

Human Action Required: NONE.
