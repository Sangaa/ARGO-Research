# THOTH — H309 ROBUSTNESS: OPEN REGION OR KNIFE EDGE?

Date: 2026-10-06
Status: ROBUSTNESS TEST COMPLETE / BOUNDED TO FROZEN FINITE TOY
Parent run:
RESEARCH_H298_FIRST_FROZEN_FINITE_POMDP_RUN.md
@ 206c0b68bdf0157005f82ef110392f33af72563e

Reproducibility script:
h309_robustness_sweep.py
@ f7c35b759a1fcae95acdb6be2d9bb0dde71cd607

Originality: NONE CLAIMED
Human Action Required: NONE

## 0. Unit correction

The earlier table columns labelled "Immediate Net" and "Total" are NOT pure bits.

They combine:
- mutual information measured in bits;
- a weighted damage penalty lambda_D * D.

Therefore they are scalarized utility units unless damage has first been nondimensionalized and lambda_D assigned compatible units.

Keep:
- raw information gain -> bits;
- Bellman reward/value -> utility units.

This does not alter the action rankings or H309 reversal.

---

# 1. Question

Is:

CLAMP at H=1
->
HIGH at H=2

a measure-zero knife-edge, or does it persist on an open parameter region?

Parameters varied:

theta = (lambda_D, D_clamp, g, s_hazard, D_high)

where:
- lambda_D = damage weight;
- D_clamp = intentional CLAMP damage;
- g = HIGH analog garbling;
- s_hazard scales class-discriminative spread of both INTACT and PARTIAL hazard vectors around their respective means;
- D_high = damage per HIGH failure.

Baseline:

(0.8, 0.5, 0, 1, 0.45).

---

# 2. Strongest result: knife-edge hypothesis is killed analytically

At baseline:

H=1:
CLAMP - HIGH
=
0.2260198877 utility units.

H=2:
HIGH - next best
=
0.0117294152 utility units.

The H=2 margin is small but strictly positive.

All finite-horizon Q-values in this finite POMDP are continuous functions of the channel probabilities and finite cost parameters away from degenerate probability conventions; finite maxima of continuous action-value functions remain continuous.

Therefore strict inequalities persist in some neighborhood.

There is one subtlety:
baseline g=0 lies on the boundary of the admissible garbling domain g>=0.

So use an interior witness:

theta_int
=
(0.8, 0.5, 0.01, 1, 0.45).

At this point:

H=1:
CLAMP remains best.
CLAMP - HIGH
=
0.2374110855.

H=2:
HIGH remains best.
HIGH - next best
=
0.0059919742.

Both are strict and g=0.01 is interior to the admissible noise domain.

By continuity:

THERE EXISTS A FULL-DIMENSIONAL OPEN NEIGHBORHOOD AROUND theta_int
ON WHICH THE H309 REVERSAL PERSISTS.

Therefore:

H309 IS NOT A MEASURE-ZERO KNIFE EDGE IN THIS FROZEN MODEL.

This conclusion does not depend on grid density.

---

# 3. Declared 5D sweep

A deliberately broad local grid was run:

lambda_D:
0.6 ... 1.0, 9 values

D_clamp:
0.4 ... 0.6, 9 values

g:
0 ... 0.2, 5 values

s_hazard:
0.8 ... 1.2, 5 values

D_high:
0.35 ... 0.55, 5 values

Total:
10,125 parameter tuples.

Reversal tuples:
3,100.

Fraction:
0.3061728395
≈ 30.62%.

This grid fraction is NOT a measure theorem and must not be reported as "30.62% of parameter space".

It is only a robustness diagnostic for the declared grid.

But it is consistent with the analytical open-neighborhood result.

---

# 4. One-dimensional slices through baseline

Holding all other parameters at baseline:

## Clamp damage

Reversal approximately persists for:

0.47047966
<
D_clamp
<
0.78252486.

Interpretation:

- if CLAMP is too cheap, it remains optimal even at H=2;
- if CLAMP is too expensive, it stops being the H=1 greedy winner.

So H309 naturally occupies an intermediate destructive-cost band.

## Analog garbling

At baseline other parameters:

0
<=
g
<
approximately 0.02052742

supports the reversal.

This is a narrow direction.

So:

OPEN
does NOT mean
ROBUST TO LARGE ANALOG DEGRADATION.

H309 is topologically non-knife-edge but quantitatively noise-sensitive at the baseline cost setting.

## Hazard-discrimination scale

Approximately:

0.95277621
<
s_hazard
<
1.40115522

supports the reversal.

Too little hazard discrimination:
HIGH loses too much diagnostic value and CLAMP remains H=2 winner.

Too much hazard discrimination:
HIGH becomes so informative that it already defeats CLAMP at H=1, so there is no reversal because HIGH wins both horizons.

This is an important structural pattern:

H309 requires HIGH to be
INFORMATIVE ENOUGH TO WIN WITH CONTINUATION,
BUT NOT SO INFORMATIVE THAT IT WINS MYOPICALLY.

## HIGH failure damage

Approximately:

0
<=
D_high
<
0.47682440

at baseline other parameters.

Above that, HIGH's expected damage overwhelms its H=2 option-value advantage.

## Damage weight lambda_D

At baseline other parameters, the reversal persists from lambda_D=0 through a substantial interval and loses its H=1 CLAMP condition around:

lambda_D
≈
1.62189050.

The important point is not the endpoint number; it is that H309 is not confined to a tiny lambda_D interval.

---

# 5. The real geometry of H309

The reversal is a BAND BETWEEN TWO FAILURE MODES.

Failure mode A — CLAMP too attractive:

Q_CLAMP^(H=2)
>=
Q_HIGH^(H=2).

Then no horizon reversal occurs because CLAMP wins both.

Failure mode B — HIGH too attractive immediately:

Q_HIGH^(H=1)
>=
Q_CLAMP^(H=1).

Then again no reversal occurs because HIGH wins both.

H309 lives between them:

Q_CLAMP^(1) > Q_HIGH^(1)

AND

Q_HIGH^(2) > Q_CLAMP^(2), Q_LOW^(2), Q_STOP^(2).

So the phenomenon is not "option value always favors gentle sensing".

It is:

A MEDIUM-RISK / MEDIUM-INFORMATION ACTION CAN BE SUBOPTIMAL MYOPICALLY
YET OPTIMAL DYNAMICALLY
WHEN ITS CONTINUATION ADVANTAGE EXCEEDS ITS IMMEDIATE DEFICIT.

---

# 6. Noise sensitivity has a useful explanation

At baseline:

H=2 reversal margin
=
0.0117294.

This is much smaller than the H=1 CLAMP margin:

0.2260199.

Therefore only modest analog garbling is needed to erase the H=2 advantage.

At D_clamp=0.5, the critical g is approximately:

g_crit
=
0.02052742.

But increasing CLAMP damage widens the noise tolerance.

Coarse scan examples with other parameters fixed:

D_clamp = 0.48 -> reversal survives to g about 0.006
D_clamp = 0.50 -> about 0.020
D_clamp = 0.55 -> about 0.055
D_clamp = 0.60 -> about 0.090
D_clamp = 0.70 -> about 0.160
D_clamp = 0.75 -> about 0.195

These are grid approximations, not exact boundaries.

Thus H309 forms a wedge/sheet in joint cost-noise space rather than a single threshold in g.

---

# 7. What survived falsification?

### H309-A — OPEN-REGION REVERSAL

SUPPORTED / PROVED WITHIN THE FINITE TOY BY STRICT INTERIOR WITNESS + CONTINUITY.

There exists a nonempty full-dimensional open region of admissible parameters in which:

argmax Q_H=1 = CLAMP

while:

argmax Q_H=2 = HIGH.

### H309-B — BROAD ROBUSTNESS TO ANALOG NOISE

NOT SUPPORTED AT THE BASELINE COST SETTING.

The reversal is locally open but sensitive along g.

### H309-C — OPTION VALUE NECESSARILY FAVORS LOW-SENSE

FALSE.

The first run already killed this.

The winning preserving action can be HIGH.

---

# 8. Next attack

Do not polish H309 into a grand claim.

Next falsification targets:

1. Replace finite-symbol analog garbling by an explicit Gaussian observation model.
2. Check whether the open-region reversal survives numerical integration / quadrature.
3. Search for the opposite horizon effect:
   can H=2 or H=3 make a MORE destructive action optimal because its information can be exploited over remaining steps?
4. Vary hazard discrimination independently from mean hazard to separate:
   diagnostic value
   from
   physical risk.
5. Replace scalarized information-minus-damage reward with constrained formulations:
   maximize information subject to expected-damage budget,
   and compare whether H309 is scalarization-dependent.

Bounded conclusion:

THE KNIFE-EDGE HYPOTHESIS IS DEAD IN THE FROZEN FINITE TOY.

THE GENERAL PHYSICAL CLAIM IS NOT ESTABLISHED.

Human Action Required: NONE.
