# THOTH — RR-Z BETA TEMPORAL DISCOUNT VACCINE FIRST RUN

Date: 2026-10-08
Status: VACCINE 4 FIRST RUN / WITNESS-LOCAL
Branch: thoth/rr-external-record-multistep-20261007
Protocol: RESEARCH_RR_Z_BETA_DISCOUNT_VACCINE_PROTOCOL_FREEZE.md
Script: rr_z_beta_discount_vaccine_witness.py
Human Action Required: NONE

---

## 0. Question

Does the RR-Z amortization mechanism survive temporal discounting?

In words:

```text
If future exploitation is strongly discounted, does CLAMP still become rational at H=2?
```

The answer at the frozen witness:

```text
YES, unless beta falls to approximately 0.041667 or lower.
```

---

## 1. Frozen witness

```text
prior = uniform over {0,1,2}
LOW diagonal = 0.40
CLAMP diagonal = 0.80
R = 1.0
L = 0.2
lambda_D = 1.0
D_LOW = 0.0
D_CLAMP = 0.50
```

No intrinsic information reward was used.

---

## 2. Discounted Bellman semantics

For `ACT`:

```text
Q_h(ACT; b, beta) = ExploitValue(b) + beta * V_{h-1}(b)
```

For sensing action `a`:

```text
Q_h(a; b, beta) = -lambda_D * D_a
                + E_y[ ExploitValue(b_y^a) + beta * V_{h-1}(b_y^a) ]
```

Boundary:

```text
V_0(b) = 0
```

Target pattern:

```text
H=1: LOW
H=2: CLAMP
```

---

## 3. Numerical table

```text
beta           H1      H2       H2 CLAMP margin   Q2_LOW         Q2_CLAMP
1.000000000000 LOW     CLAMP    +0.460000000000   0.560000000000 1.020000000000
0.900000000000 LOW     CLAMP    +0.412000000000   0.532000000000 0.944000000000
0.750000000000 LOW     CLAMP    +0.340000000000   0.490000000000 0.830000000000
0.500000000000 LOW     CLAMP    +0.220000000000   0.420000000000 0.640000000000
0.250000000000 LOW     CLAMP    +0.100000000000   0.350000000000 0.450000000000
0.100000000000 LOW     CLAMP    +0.028000000000   0.308000000000 0.336000000000
0.050000000000 LOW     CLAMP    +0.004000000000   0.294000000000 0.298000000000
0.041666666667 LOW     LOW/TIE  ~0.000000000000   0.291666666667 0.291666666667
0.040000000000 LOW     LOW      -0.000800000000   0.291200000000 0.290400000000
0.020000000000 LOW     LOW      -0.010400000000   0.285600000000 0.275200000000
0.000000000000 LOW     LOW      -0.020000000000   0.280000000000 0.260000000000
```

---

## 4. Closed-form threshold at the witness

At `H=1`:

```text
LOW = 0.28
CLAMP = 0.26
```

At `H=2` under the frozen witness:

```text
Q_H2(LOW)   = 0.28 + beta * 0.28
Q_H2(CLAMP) = 0.26 + beta * 0.76
```

The zero-margin boundary is:

```text
0.26 + 0.76 beta = 0.28 + 0.28 beta
```

Therefore:

```text
beta_crit = (0.28 - 0.26) / (0.76 - 0.28)
          = 0.02 / 0.48
          = 0.041666666667
```

---

## 5. Interpretation

This vaccine is unusually strong.

The RR-Z witness does not require a patient agent with near-undiscounted future value. It survives until the future continuation multiplier falls to roughly:

```text
4.17%
```

Below that point, future exploitation is almost worthless, so the one-time CLAMP cost cannot be amortized.

Above that point, even a small future value is enough because CLAMP creates a much stronger record than LOW:

```text
CLAMP future exploit value = 0.76
LOW future exploit value   = 0.28
```

The mechanism survives because the slope advantage of CLAMP over LOW is large:

```text
0.76 - 0.28 = 0.48
```

while the immediate H=1 disadvantage is small:

```text
0.28 - 0.26 = 0.02
```

So only a tiny amount of future value is required to flip H=2 from LOW to CLAMP.

---

## 6. Supported claims

Supported at the frozen witness:

```text
- H=1 remains LOW for all tested beta in [0,1].
- H=2 is CLAMP for beta > ~0.041667.
- H=2 collapses to LOW at/below the boundary.
- beta_crit has a closed-form derivation under this witness.
```

---

## 7. Non-claims

Not claimed:

```text
- no global beta theorem
- no infinite-horizon proof
- no empirical NDT realism
- no joint beta x gamma x g_Z x v(PARTIAL) robustness yet
- no universal beta threshold outside this witness
```

---

## 8. Next research options

Good next steps:

```text
1. beta x g_Z joint surface
2. beta x v(PARTIAL) joint surface
3. infinite-horizon discounted value iteration
4. overwrite vs Bayesian fusion vaccine
```

Human Action Required: NONE
