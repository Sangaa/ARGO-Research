# THOTH — H298 PRECOMPUTATION PREDICTIONS AND NOISE MONOTONICITY

Date: 2026-10-06
Status: PRE-REGISTERED EXPECTATIONS / NO NUMERICAL RUN YET
Originality: NONE CLAIMED
Parent: RESEARCH_H298_HAZARD_OPTION_VALUE_BELLMAN_HARDENING.md
Human Action Required: NONE

## Purpose

Freeze expectations before solving the finite H=1,2,3 POMDP so later results are not rationalized after seeing them.

---

## 1. Four proposed predictions: audit before computation

### P1 — Greedy EIG myopia

Plausible, but not guaranteed.

A short-horizon information-greedy policy can prefer HIGH-SENSE or CLAMP while a longer-horizon Bellman policy prefers LOW-SENSE because LOW preserves future experiment access.

However "LOW dominates a wide central region" depends on:
- its actual observation kernel;
- hazard rates;
- damage weights;
- terminal utility;
- horizon.

PRECOMPUTATION STATUS: PLAUSIBLE / TEST.

### P2 — Failure-as-sensor inversion near hazard probability 1/2

Partly plausible, but P(H=1)=1/2 alone is not enough.

Binary-event entropy H(H) is maximal at 1/2, but mutual information is:

I(C;H)=H(H)-H(H|C).

If H is nearly independent of C, a 50/50 failure event carries almost zero information.

The real condition is:
- branch probability not too extreme;
- AND failure probability varies strongly across hidden classes.

PRECOMPUTATION STATUS: REFINED / TEST.

### P3 — Archipelago action regions

Possible, not predicted as a theorem.

Corners need not be CLAMP-dominated. If the target is already almost known and reward is information minus damage, CLAMP can have near-zero information value and positive damage, making it unattractive.

A CLAMP-dominated corner requires some terminal/control utility beyond pure information, or a class-specific event that remains valuable there.

Disconnected action regions are possible because of state-dependent hazard and continuation value, but must be observed rather than assumed.

PRECOMPUTATION STATUS: OPEN / NO SHAPE ASSUMPTION.

### P4 — H=2 to H=3 "phase transition" and exponential LOW expansion

Too strong.

Longer horizon can increase the value of preserving the specimen, but:
- the growth need not be exponential;
- LOW area need not expand monotonically;
- extra horizon can also make risky HIGH-SENSE attractive because there is time to exploit its outcome;
- finite-horizon policy regions can move nonmonotonically.

PRECOMPUTATION STATUS: REJECT "EXPONENTIAL/PHASE TRANSITION" WORDING; TEST WEAKER HORIZON EFFECT.

---

# 2. Main question: what should increasing HIGH-SENSE noise do?

There are two different noise models.

## Model N1 — only the analog HIGH-SENSE readout is noisier

Keep:
- the physical transition kernel fixed;
- accidental-clamp probabilities fixed;
- the yield/failure event H perfectly observed.

Increase only analog sensor noise sigma_H.

Then the analog channel is a garbling of the lower-noise channel.

For ordinary Bayesian decision value, more informative signals cannot have lower value because the agent can always discard extra information.

Therefore the HIGH-SENSE Q-value should weakly decrease as its analog readout is degraded, all else equal.

Expected consequence:

the HIGH-SENSE optimal-action region should tend to shrink, not expand.

But it need not vanish because H itself may remain informative.

At sigma_H -> infinity:

analog readout -> useless,

but HIGH-SENSE can reduce to an active binary failure/no-failure experiment.

So residual HIGH islands/bands can survive if:

I(C;H) - expected damage/access loss

remains competitive.

### Important topology note

A nested shrinking optimal region can split into disconnected islands while shrinking.

Thus:
- total HIGH region can decrease;
- number of connected components can temporarily increase.

"More islands" is topologically possible without noise ever increasing the value of HIGH-SENSE.

---

## Model N2 — noise also corrupts detection of H

If increasing noise degrades both:
- analog signal;
- confidence in whether accidental yield occurred,

then both information channels of HIGH-SENSE degrade.

If the physical hazard/damage remains unchanged, HIGH-SENSE becomes progressively less attractive while retaining its risk.

In a sufficiently noisy limit it is likely to be dominated by LOW or CLAMP, subject to reward design.

This is the clean route to an effectively binary LOW-vs-CLAMP simplex.

---

# 3. Why nonconcavity alone does not imply noise creates more HIGH-SENSE territory

Noise can alter region geometry, but "more noise -> more nonconcavity -> more HIGH islands" is not a safe causal chain.

If the noisy HIGH channel is literally a garbling of the clean HIGH channel with the same transition/cost kernel, the information available from HIGH has only decreased in the Blackwell sense.

Any apparent increase in HIGH's optimal region would signal one of:
- the transition kernel changed with noise;
- failure observability changed in a non-garbling way;
- reward accounting changed;
- discretization/numerical artifact;
- dynamic coupling produced a comparison not captured by the assumed monotonicity conditions.

This makes monotonicity itself a useful implementation check.

---

# 4. Pre-registered prediction

For the first toy, use N1 deliberately:
- sigma_H changes only analog observation quality;
- physical hazard fixed;
- H observed exactly.

Prediction:

1. As sigma_H rises, total HIGH-SENSE action area weakly tends to shrink.
2. HIGH does NOT necessarily disappear at high sigma_H because failure/no-failure remains an information channel.
3. Surviving HIGH regions should concentrate where H is discriminative across classes, not merely where P(H=1) is 1/2.
4. Connected-component count may be nonmonotone even if total HIGH area shrinks.
5. LOW-vs-CLAMP binary behavior should emerge only if the H channel is also weak or its information is outweighed by damage/future-access loss.

Then run N2 separately:
corrupt H detection too.

Prediction:
HIGH should collapse much more decisively.

---

# 5. Diagnostic quantities to record

For every belief-grid point and horizon:

- chosen action;
- Q_LOW, Q_HIGH, Q_CLAMP;
- immediate I(C;Y);
- I(C;H) contribution for HIGH;
- expected damage;
- probability of state alteration;
- continuation value;
- Bellman gap between best and second-best action;
- current material-memory measure;
- finite-horizon future-access value.

Across sigma_H:
- fraction of simplex assigned to each action;
- number of connected components of HIGH region;
- whether HIGH regions are nested as noise increases;
- locations where monotonicity fails.

A monotonicity failure should be treated as a debugging/theory event, not beautified.

---

## H305 — GARBLING HIGH-SENSE SHOULD NOT MAKE HIGH-SENSE MORE VALUABLE WHEN PHYSICS AND COSTS ARE FIXED

This is the key pre-run sanity check.

## H306 — FAILURE PROBABILITY 1/2 IS NOT SUFFICIENT FOR FAILURE-AS-SENSOR VALUE

Need class-discriminative hazard, not merely maximal binary entropy.

## H307 — REGION AREA AND REGION TOPOLOGY ARE DIFFERENT

A shrinking action region can fragment into more connected components.

## H308 — HIGH-SENSE CAN SURVIVE INFINITE ANALOG NOISE THROUGH AN EXACT FAILURE CHANNEL

If H remains observable and class-informative.

No numerical result claimed yet.

Human Action Required: NONE.
