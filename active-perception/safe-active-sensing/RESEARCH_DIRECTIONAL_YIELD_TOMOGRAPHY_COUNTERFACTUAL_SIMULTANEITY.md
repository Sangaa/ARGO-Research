# THOTH — DIRECTIONAL YIELD TOMOGRAPHY AND THE COUNTERFACTUAL-SIMULTANEITY OBSTRUCTION

Date: 2026-10-06
Status: EXACT TRANSLATED-J2 TOY RESULT + PHYSICAL OBSTRUCTION
Originality: NOT CLAIMED
Parent: RESEARCH_THREE_POST_CLOSURE_HOLES_THERMODYNAMIC_FILTERING_TENSOR.md

## 0. Why combine holes 2 and 3 first

Tensorial yield geometry gives many directional probes.

Evolving-state filtering asks whether the material is still the same hidden state after each probe.

The combination exposes a precise issue:

a yield surface is mathematically defined at ONE material state,
but sequential physical probing can change that state.

So a set of measured directional yield points may fail to belong to one common latent yield surface unless probing is sufficiently non-perturbing, the state is reset, or replicate specimens are used.

Call this notebook shorthand:

COUNTERFACTUAL SIMULTANEITY PROBLEM.

No originality claim; experimental yield-surface tracing literature explicitly worries about probe-induced state change.

---

## 1. Translated J2 toy model

Work in the five-dimensional Euclidean space of deviatoric stress tensors.

Let:
- s be deviatoric stress;
- alpha be hidden backstress / center translation;
- R be yield radius.

Yield surface:

||s-alpha|| = R.

Assume initial stress s=0 lies strictly inside:

||alpha|| < R.

Probe radially along unit direction d:

s(lambda)=lambda d,
lambda>=0.

First positive yield solves:

||lambda d-alpha||^2=R^2.

Thus:

lambda^2 - 2 lambda (d·alpha) + ||alpha||^2-R^2=0.

Define:

a_d=d·alpha,
c=R^2-||alpha||^2 >0.

Then the first positive threshold is:

lambda_+(d)
=
a_d + sqrt(a_d^2+c).

For the opposite direction:

lambda_+(-d)
=
-a_d + sqrt(a_d^2+c).

---

## 2. Exact antipodal identities

Subtract:

lambda_+(d)-lambda_+(-d)=2 a_d.

Therefore:

d·alpha
=
[lambda_+(d)-lambda_+(-d)]/2.

Multiply:

lambda_+(d) lambda_+(-d)
=
c
=
R^2-||alpha||^2.

So every antipodal threshold pair gives:

PROJECTION:
d·alpha = half the threshold difference.

GLOBAL INVARIANT:
lambda(d) lambda(-d) = R^2-||alpha||^2,
independent of d.

This is the exact tensorial analogue of the scalar positive/negative threshold geometry.

---

## 3. Ideal tomography

Choose five linearly independent unit directions d_1,...,d_5 spanning deviatoric stress space.

If all ten antipodal thresholds are measured on the SAME unchanged hidden state alpha, then:

d_i·alpha

is known for i=1,...,5.

Solve the resulting linear system to reconstruct alpha.

Then use:

c=lambda(d_i)lambda(-d_i)

and:

R^2=c+||alpha||^2

to reconstruct R.

Thus, in the ideal translated-sphere model:

five independent antipodal direction pairs are sufficient for exact noiseless recovery of the five-component backstress and yield radius.

With an orthonormal basis:

alpha_i=[lambda(e_i)-lambda(-e_i)]/2,

and every pair should satisfy the same product c.

The repeated product is also a model-consistency check.

---

## 4. The hidden assumption

The tomography theorem assumes all thresholds are counterfactual queries to ONE frozen alpha.

But a real sequential yield probe reaches the onset of plastic flow.

If it overshoots, or if the experimental yield definition requires finite plastic strain, the internal state changes:

alpha_0
-> alpha_1
-> alpha_2
-> ...

Then measured thresholds are actually:

lambda(d_1;alpha_0),
lambda(d_2;alpha_1),
lambda(d_3;alpha_2),
...

They are not samples of one support/radial function.

Naively fitting them to one surface mixes:
- geometry of one state;
- evolution between states.

This is exactly the interaction between HOLE 2 and HOLE 3.

---

## 5. A falsifiable coherence test

For a frozen translated J2 sphere:

lambda(d)lambda(-d)=c

must be direction-independent.

If antipodal products drift systematically across probe order, candidate explanations include:
- alpha or R evolved during probing;
- yield surface is not a translated sphere;
- anisotropy/distortion;
- measurement noise / threshold-definition bias.

So product constancy is a cheap diagnostic, not a proof of frozen state.

A designed probe order can help distinguish drift from angular geometry:
repeat one reference direction between other probes.

If the reference threshold changes with sequence position, the specimen state is evolving.

This is standard experimental logic; no novelty claim.

---

## 6. Experimental literature collision

Yield-surface tracing literature explicitly recognizes the problem.

Experimental programs:
- load in many probing directions;
- stop as close as possible to yield onset;
- unload to a center point;
- try to avoid additional plastic loading that would alter the material state.

Some studies use multiple nominally identical specimens to study subsequent yield surfaces precisely because sequential probing can alter state.

Recent sequential tension/compression-torsion work models accumulated backstress and path dependence across directional probes.

Thus:

COUNTERFACTUAL SIMULTANEITY
is a useful THOTH label for a known physical experimental difficulty,
not a new phenomenon.

---

## 7. Filtering formulation

Let x_k contain:

x_k=(alpha_k,R_k,other internal variables).

At probe k choose direction d_k and loading protocol u_k.

Observation y_k may include:
- detected yield threshold;
- elastic trajectory;
- plastic strain onset;
- force/displacement history.

Controlled transition:

x_{k+1} ~ P(.|x_k,u_k,y_k)

or, in a deterministic constitutive model:

x_{k+1}=F(x_k,u_k).

Observation model:

y_k ~ P(.|x_k,u_k).

Then inference is over the evolving state path:

P(x_0:k | y_0:k,u_0:k).

If the scientific target is the initial surface, use smoothing for x_0.
If the target is the current surface, filter x_k.
If both matter, maintain their joint posterior.

---

## 8. Information-order consequence

The experiment associated with direction d is not a fixed channel E_d unless the material state is frozen.

More honestly it is state-indexed:

E_d^{x}.

After executing d:

x -> x',

so the next available channel is:

E_{d'}^{x'},

not E_{d'}^{x}.

Therefore pairwise Blackwell comparison among directional probes at one frozen x is a COUNTERFACTUAL comparison unless those probes can be executed without changing x.

This sharpens the earlier ACCESS-GEOMETRY idea:

some information channels are mathematically definable at x
but cannot all be physically sampled on one specimen while remaining at x.

---

## 9. The real information-damage frontier

The important frontier is not automatically Landauer:

D_pl >= kT Delta I.

Instead, for a specified constitutive + observation + noise model, study the reachable tradeoff among:

- posterior uncertainty about alpha_0 / current alpha_k;
- cumulative plastic dissipation;
- probe count/time;
- state drift;
- future directional access.

Finite measurement resolution matters:
if detecting yield requires finite overshoot, then better threshold precision may require more state disturbance.

THAT tradeoff can be material- and protocol-specific even when no universal Landauer-style bound exists.

---

## 10. H269 — ANTIPODAL THRESHOLD DIFFERENCE TOMOGRAPHS BACKSTRESS PROJECTIONS

For the translated J2 sphere:

d·alpha = [lambda(d)-lambda(-d)]/2.

## 11. H270 — ANTIPODAL THRESHOLD PRODUCT IS A FROZEN-SPHERE INVARIANT

lambda(d)lambda(-d)=R^2-||alpha||^2.

## 12. H271 — TENSOR TOMOGRAPHY ASSUMES COUNTERFACTUAL SIMULTANEITY

Directional thresholds reconstruct one yield surface only if they correspond to one common latent material state.

## 13. H272 — SEQUENTIAL PROBING TURNS SURFACE IDENTIFICATION INTO DYNAMIC STATE ESTIMATION

Once probing evolves alpha/R/internal variables, the correct object is a controlled filtering/smoothing problem.

## 14. H273 — BLACKWELL COMPARISON OF DIRECTIONAL PROBES IS STATE-INDEXED

The information channel for a loading direction depends on the material state at which that direction is probed.

---

## 15. Next

Do not jump to full constitutive mechanics yet.

Next theoretical knot:

FINITE-RESOLUTION ONSET DETECTION.

Construct the smallest model in which:
- threshold precision is finite;
- crossing yield changes alpha;
- information about alpha_0 increases;
- cumulative state disturbance can be computed.

Ask whether a nontrivial information-disturbance lower frontier appears from measurement resolution and constitutive evolution.

Only after that compare its scaling with stochastic-thermodynamic bounds.

Human Action Required: NONE.
