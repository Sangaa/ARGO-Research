# THOTH — RR-Z OPEN REGION PROOF AROUND WITNESS

Date: 2026-10-07
Status: TOPOLOGICAL OPEN-REGION PROOF / WITNESS-LOCAL
Parent result: RESEARCH_RR_EXTERNAL_RECORD_MULTISTEP_FIRST_RUN.md
Human Action Required: NONE

## 0. Purpose

The grid sanity sweep reported:

```text
tested = 6480
LOW_H1_TO_CLAMP_H2 = 1059
```

That is strong grid evidence, but it is not by itself a topological proof. This note closes the narrower formal claim:

```text
There exists an open neighborhood around a strict interior witness where
argmax_H1 = LOW and argmax_H2 = CLAMP.
```

This is not a broad robustness theorem. It is a local open-region certificate around the frozen baseline witness.

---

## 1. Witness theta*

Use the baseline witness from the first RR external-record multi-step run:

```text
prior = uniform over c1,c2,c3
LOW diagonal = 0.40
CLAMP diagonal = 0.80
R = 1.0
L = 0.2
lambda_D = 1.0
D_CLAMP = 0.50
D_LOW = 0.0
horizons = 1..4
```

For the symmetric 3-symbol channels, diagonal probabilities lie in the interior of the admissible interval `(1/3, 1)`:

```text
0.40 in (1/3, 1)
0.80 in (1/3, 1)
```

The task/payoff parameters are also positive interior values:

```text
R > 0, L > 0, lambda_D > 0, D_CLAMP > 0
```

`D_LOW = 0.0` is treated as a fixed model design choice in this witness, not as a varied coordinate of the open-region claim.

---

## 2. Strict margins at theta*

Baseline Q-values from the run:

```text
H=1 {'ACT': 0.200000, 'STOP': 0.000000, 'LOW': 0.280000, 'CLAMP': 0.260000}
H=2 {'ACT': 0.480000, 'STOP': 0.000000, 'LOW': 0.560000, 'CLAMP': 1.020000}
```

At `H=1`, LOW is the unique winner:

```text
epsilon_H1 = Q_H1(LOW) - max_{a != LOW} Q_H1(a)
           = 0.280000 - 0.260000
           = 0.020000 > 0
```

At `H=2`, CLAMP is the unique winner:

```text
epsilon_H2 = Q_H2(CLAMP) - max_{a != CLAMP} Q_H2(a)
           = 1.020000 - 0.560000
           = 0.460000 > 0
```

Combined strict action-ordering margin:

```text
epsilon = min(epsilon_H1, epsilon_H2)
        = 0.020000 > 0
```

So the pattern at the witness is strict:

```text
argmax Q_H1(theta*) = LOW
argmax Q_H2(theta*) = CLAMP
```

---

## 3. Continuity argument

The model is finite:

- finite class state set `C = {c1,c2,c3}`;
- finite observation alphabet;
- finite action set;
- finite horizons `H = 1,2,3,4`;
- finite policy trees at every fixed horizon.

For each fixed policy tree `pi`, the expected return `J_pi(theta)` is a finite sum/product expression in the primitive probabilities and reward parameters. Under the defined parameterization, the primitive transition/observation probabilities and rewards vary continuously with `theta`. Therefore:

```text
J_pi(theta) is continuous in theta.
```

Because the horizon is finite, the set of policy trees `Pi_H` is finite. Thus:

```text
V_H(theta) = max_{pi in Pi_H} J_pi(theta)
```

is the maximum of finitely many continuous functions, hence continuous. Likewise the action-conditioned values `Q_H(a; theta)` are continuous, since fixing the first action leaves a finite-horizon continuation problem with finitely many policy trees.

---

## 4. Open neighborhood conclusion

Define the two margin functions:

```text
m1(theta) = Q_H1(LOW; theta) - max_{a != LOW} Q_H1(a; theta)
m2(theta) = Q_H2(CLAMP; theta) - max_{a != CLAMP} Q_H2(a; theta)
```

Both are continuous as finite maxima and differences of continuous `Q` functions.

At theta*:

```text
m1(theta*) = 0.020000 > 0
m2(theta*) = 0.460000 > 0
```

By continuity, there exists an open neighborhood `U` of theta* such that:

```text
m1(theta) > 0 and m2(theta) > 0 for all theta in U.
```

Therefore:

```text
forall theta in U:
  argmax Q_H1(theta) = LOW
  and
  argmax Q_H2(theta) = CLAMP
```

This proves the local open-region claim.

---

## 5. Exact claim now certified

Certified:

```text
RR-Z-OPEN-REGION-AROUND-WITNESS = PROVED_LOCAL
```

Meaning:

```text
The LOW_H1 -> CLAMP_H2 reversal is not a single-point artifact at the baseline witness.
It persists on some nonempty open neighborhood around theta*.
```

Not certified:

```text
No explicit numerical radius r is computed.
No global robustness volume is claimed.
No empirical realism is claimed.
No record decay/noise/same-specimen extension is included in this proof.
```

---

## 6. Next vaccines

Now that the local birth certificate is sealed, the clean next perturbation tests are:

1. `Z` record decay: `Z_{t+1} = gamma_Z Z_t` or belief/confidence decay;
2. record exploitation noise: garbled action/readout from `Z`;
3. same-specimen repeated exploitation with `v(PARTIAL) > 0`;
4. overwrite vs accumulation semantics for repeated CLAMP or mixed LOW/CLAMP evidence;
5. explicit numerical lower-bound radius if needed later.
