# THOTH — FINITE-RESOLUTION YIELD ONSET: MORE INFORMATION CAN MEAN LESS PLASTIC OVERSHOOT

Date: 2026-10-06
Status: EXACT SCALAR COUNTERMODEL / THERMODYNAMIC WARNING
Originality: NOT CLAIMED
Parents:
- RESEARCH_THREE_POST_CLOSURE_HOLES_THERMODYNAMIC_FILTERING_TENSOR.md
- RESEARCH_DIRECTIONAL_YIELD_TOMOGRAPHY_COUNTERFACTUAL_SIMULTANEITY.md

## 0. Purpose

Test the intuitive claim:

MORE INFORMATION ABOUT YIELD STATE
MUST REQUIRE
MORE PLASTIC DISSIPATION.

A minimal finite-resolution threshold model shows the opposite can occur.

This further kills any universal Landauer-like lower bound written only in terms of specimen plastic dissipation.

---

## 1. Model

Unknown scalar yield threshold:

theta ~ Uniform(0,L).

Probe q upward on a regular grid:

q_k = k delta,

with:

delta=L/N.

Assume:
- response below theta is perfectly elastic and causes zero plastic dissipation;
- first grid point q_k >= theta is detected perfectly;
- the probe stops immediately at that first crossing;
- plastic disturbance is proportional to overshoot:

D_pl = C (q_k-theta),

with C>0.

This is a deliberately ideal toy model.

---

## 2. Information gained

The first crossing identifies which one of N equal threshold bins contains theta.

Before probing:

H(theta-bin)=log_2 N.

After the crossing bin is known:

H(theta-bin | observation)=0.

So discrete information gain is:

I=log_2 N
=log_2(L/delta).

Equivalently:

delta=L 2^{-I}.

---

## 3. Expected plastic overshoot

Conditional on the crossing bin, theta is uniform across that bin.

Therefore overshoot:

r=q_k-theta

is Uniform(0,delta).

Hence:

E[r]=delta/2.

So:

E[D_pl]
=
C delta/2
=
(C L/2) 2^{-I}.

Thus:

MORE RESOLUTION
=>
MORE INFORMATION
AND
LESS EXPECTED PLASTIC OVERSHOOT.

Specifically:

E[D_pl] decays exponentially with acquired bin information I.

---

## 4. Consequence

There cannot be a universal specimen-only inequality of the form:

D_pl >= positive_constant * I

for information acquisition.

This toy model gives the opposite scaling.

The reason is not a violation of information thermodynamics.

The model hides the cost of:
- finer actuator resolution;
- more loading increments;
- sensor operation;
- controller/computation;
- memory/reset;
- time;
- elastic hysteresis/viscoelasticity if present;
- thermal noise;
- finite detection signal.

Landauer constrains physical information processing under specified thermodynamic operations. It does not say every bit learned about a specimen must be paid for by plastic work in that specimen.

---

## 5. The cost moved elsewhere

Sequential scanning to resolution delta uses roughly O(N) candidate increments in the worst case.

For a uniform threshold, expected first-crossing index is approximately:

E[k]=(N+1)/2.

Since:

N=2^I,

expected probe-step count grows approximately exponentially:

E[k] ~ 2^{I-1}.

So the toy model exhibits:

plastic overshoot cost:
~ 2^{-I}

while

step/time/control burden:
~ 2^{+I}.

If every measurement/control step has even a small nonzero apparatus dissipation epsilon, expected apparatus cost scales approximately:

D_app ~ epsilon 2^{I-1}.

Then high precision can reduce specimen damage while increasing external operational dissipation.

This is exactly why TOTAL thermodynamic accounting matters.

---

## 6. Product-like toy relation

Using the asymptotic expressions:

E[D_pl] ~ (C L/2) 2^{-I}

and

E[k] ~ 2^{I-1},

their product is approximately:

E[D_pl] E[k] ~ C L/4.

This is NOT a fundamental law.

It is a property of this regular-grid scan toy model.

But it exposes a useful possibility:

information may shift cost between
SPECIMEN DISTURBANCE
and
EXTERNAL RESOURCES
rather than monotonically increasing both.

---

## 7. What makes a genuine disturbance floor appear?

The zero-disturbance limit delta->0 relies on idealizations.

A nonzero specimen-disturbance floor can arise if yield detection itself requires a finite plastic signal.

For example, suppose the detector cannot reliably declare yield until accumulated plastic displacement/strain reaches at least eta_min.

Then even with arbitrarily fine command resolution, the protocol may require:

plastic excursion >= eta_min

before the event is observable.

The resulting damage floor is then set by:
- sensor noise;
- yield definition;
- constitutive response;
- detection confidence;
- loading protocol.

It is an OBSERVATION-INTERFACE bound.

It is not automatically a Landauer bound.

---

## 8. Link to real yield-surface tracing

Experimental yield-surface tracing literature explicitly tries to stop at yield onset and unload precisely because additional plastic loading changes the state being mapped.

The need for a finite experimental yield definition and adequate signal-to-noise means real probes cannot implement the ideal zero-overshoot limit exactly.

Thus the correct empirical question is:

HOW DOES YIELD-DETECTION CONFIDENCE SCALE WITH THE MINIMUM STATE PERTURBATION REQUIRED TO PRODUCE A DETECTABLE SIGNAL?

That is sharper than:
"how many bits per joule of plastic dissipation?"

---

## 9. H274 — INFORMATION AND SPECIMEN DAMAGE NEED NOT BE MONOTONE TOGETHER

A finer threshold scan can simultaneously increase information and decrease plastic overshoot.

## 10. H275 — INFORMATION COST CAN MIGRATE BETWEEN SUBSYSTEMS

Reducing specimen disturbance may increase time, actuator precision, measurement count, controller effort, or apparatus dissipation.

## 11. H276 — A NONZERO DAMAGE FLOOR REQUIRES A PHYSICAL OBSERVATION INTERFACE

Without noise/detection constraints, ideal onset localization can approach zero plastic overshoot.

## 12. H277 — LANDAUER IS NOT THE DEFAULT EXPLANATION FOR A YIELD-DETECTION DISTURBANCE FLOOR

Any finite floor must first be derived from the coupled constitutive, sensor, noise and thermodynamic model.

---

## 13. Next

The first hole is now much narrower.

The next model should introduce:
- noisy onset detection;
- a finite plastic signal needed for specified confidence;
- evolving backstress after crossing.

Then ask for a Pareto frontier among:

posterior error,
plastic state disturbance,
number of measurements,
and total dissipated work.

Do not assume its shape.

Human Action Required: NONE.
