# THOTH — RR-Z DECAY VACCINE FIRST RUN

Date: 2026-10-07
Status: VACCINE 1 FIRST RUN / WITNESS-LOCAL
Protocol freeze: RESEARCH_RR_Z_DECAY_VACCINE_PROTOCOL_FREEZE.md
Script: rr_z_decay_vaccine_witness.py
Human Action Required: NONE

## 0. Executive summary

The first robustness vaccine was applied to the certified RR-Z witness using confidence decay toward the uniform prior:

```text
Decay_gamma(b) = prior + gamma_Z * (b - prior)
```

Result:

```text
The witness survives throughout gamma_Z in [0.5, 1.0].
The local H=1 LOW -> H=2 CLAMP pattern breaks only near gamma_Z ~= 0.178571.
```

This is stronger than the initial hand-threshold intuition, but it is still only a witness-local test, not a global robustness-volume theorem.

---

## 1. Frozen witness

```text
diag_low = 0.40
diag_clamp = 0.80
R = 1.0
L = 0.2
lambda_D = 1.0
D_CLAMP = 0.50
D_LOW = fixed 0.0
```

At `gamma_Z = 1`, the earlier open-region proof had:

```text
H=1: LOW wins by 0.020000
H=2: CLAMP wins by 0.460000
```

---

## 2. Decay table

```text
gamma_Z   H1 action   H2 action   H2 CLAMP margin over next-best
1.000000  LOW         CLAMP       0.460000
0.950000  LOW         CLAMP       0.432000
0.900000  LOW         CLAMP       0.404000
0.850000  LOW         CLAMP       0.376000
0.800000  LOW         CLAMP       0.348000
0.750000  LOW         CLAMP       0.320000
0.700000  LOW         CLAMP       0.292000
0.650000  LOW         CLAMP       0.264000
0.600000  LOW         CLAMP       0.236000
0.550000  LOW         CLAMP       0.208000
0.500000  LOW         CLAMP       0.180000
0.400000  LOW         CLAMP       0.124000
0.300000  LOW         CLAMP       0.068000
0.200000  LOW         CLAMP       0.012000
0.180000  LOW         CLAMP       0.000800
0.150000  LOW         LOW        -0.016000
0.100000  LOW         LOW        -0.020000
0.000000  LOW         LOW        -0.020000
```

Approximate critical point:

```text
gamma_Z^crit ~= 0.178571428571
```

Crossing check:

```text
gamma_Z = gamma_crit - 1e-9 -> H2 = LOW
margin < 0

gamma_Z = gamma_crit + 1e-9 -> H2 = CLAMP
margin > 0
```

---

## 3. Interpretation

The hand formula was directionally useful but too simple because the Bellman comparison includes both the decayed CLAMP record and the decayed LOW record, and continuation can choose among ACT, LOW, CLAMP, and STOP.

The correct threshold is therefore obtained from:

```text
Q_H2(CLAMP; gamma_Z) - max_{a != CLAMP} Q_H2(a; gamma_Z) = 0
```

At the certified witness, the phase split is:

```text
gamma_Z > ~0.178571  -> H1 LOW, H2 CLAMP

gamma_Z < ~0.178571  -> H1 LOW, H2 LOW
```

At the boundary itself, the actions are tie-sensitive and should not be treated as a stable claim.

---

## 4. What this vaccine supports

Supported:

```text
The RR-Z witness is robust to substantial confidence decay.
It survives every gamma_Z value in the requested [0.5, 1.0] interval.
The first breakdown threshold is well below 0.5 in this witness-local model.
```

Not claimed:

```text
No global gamma_Z robustness volume is claimed.
No record-noise g_Z vaccine has been tested yet.
No same-specimen RR-B-Z vaccine has been tested yet.
No empirical NDT realism is claimed.
No claim is made that gamma_crit is universal across parameters.
```

---

## 5. Next vaccine

Next clean vaccine:

```text
Record noise / operational garbling g_Z
```

The correct form should again compare Bellman values directly rather than rely on a one-line threshold formula.
