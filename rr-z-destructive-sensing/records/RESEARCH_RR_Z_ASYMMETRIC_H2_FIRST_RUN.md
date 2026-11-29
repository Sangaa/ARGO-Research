# THOTH - RR-Z ASYMMETRIC H2 G-METRIC FIRST RUN

Date: 2026-10-08
Status: FIRST RUN / CONTROL PASS / SIMPLE H2 LAW BREAKS UNDER ASYMMETRY
Branch: thoth/rr-external-record-multistep-20261007
Protocol: RESEARCH_RR_Z_ASYMMETRIC_H2_PROTOCOL_FREEZE.md
Script: rr_z_asymmetric_h2_g_metric.py
Human Action Required: NONE

---

## 0. Question

The test is not:

```text
Is Bellman correct?
```

Bellman is correct by construction.

The test is:

```text
Does the simple one-shot fixed-Delta H2 amortization approximation survive
when symmetry is broken?
```

Metric:

```text
G_a = E[V1_full(post_a)] - E[one_shot(post_a)]
```

Frozen thresholds:

```text
EPS_G = 1e-6
EPS_BETA = 1e-6
```

---

## 1. Control result

Original symmetric witness:

```text
prior = [1/3, 1/3, 1/3]
LOW = symmetric diag 0.40
CLAMP = symmetric diag 0.80
```

Result:

```text
G_LOW   = 0.000000000000
G_CLAMP = 0.000000000000
beta_simple = 0.041666666667
beta_exact  = 0.041666666667
beta_shift  = 0.000000000000
```

Control verdict:

```text
CONTROL_PASS
```

Meaning:

```text
The harness reproduces the old symmetric one-shot simplification before stress cases.
```

---

## 2. Stress matrix orientation

Matrix convention:

```text
matrix[c, y] = P(observation y | class c)
```

Asymmetric LOW:

```text
LOW_ASYM = [
  [0.46, 0.34, 0.20],
  [0.18, 0.50, 0.32],
  [0.26, 0.16, 0.58]
]
```

Asymmetric CLAMP:

```text
CLAMP_ASYM = [
  [0.86, 0.10, 0.04],
  [0.08, 0.82, 0.10],
  [0.05, 0.14, 0.81]
]
```

---

## 3. Results table

```text
case                         one_LOW         one_CLAMP      E[V1|LOW]      E[V1|CLAMP]   G_LOW          G_CLAMP        beta_simple    beta_exact     beta_shift     simple_pass
control_symmetric_uniform     0.280000000000  0.760000000000  0.280000000000  0.760000000000  0.000000000000  0.000000000000  0.041666666667  0.041666666667  0.000000000000  True
asym_uniform                  0.416000000000  0.796000000000  0.492960000000  0.796000000000  0.076960000000  0.000000000000  0.315789473684  0.395987328405  0.080197854721  False
asym_non_uniform              0.419200000000  0.805600000000  0.510976000000  0.805600000000  0.091776000000 -0.000000000000  0.293995859213  0.385576192028  0.091580332815  False
asym_sharp_skew               0.640000000000  0.816400000000  0.646768000000  0.819616000000  0.006768000000  0.003216000000  1.834467120181  1.872165139313  0.037698019132  False
```

---

## 4. Interpretation

The symmetric control passes exactly.

But the asymmetric stress cases break the simple one-shot H2 approximation:

```text
max(abs(G_LOW), abs(G_CLAMP)) > EPS_G
```

In the uniform asymmetric case:

```text
G_LOW = 0.07696
G_CLAMP = 0
beta_shift ~= +0.08020
```

In the non-uniform asymmetric case:

```text
G_LOW = 0.091776
G_CLAMP ~= 0
beta_shift ~= +0.09158
```

Meaning:

```text
Free LOW accumulation competes already at H=2 once symmetry is broken.
```

The exact Bellman threshold still works, but the simple law needs a continuation-correction term:

```text
simple denominator = one_CLAMP - one_LOW
exact denominator  = E[V1|CLAMP] - E[V1|LOW]
```

Because `E[V1|LOW]` rises above `one_LOW`, the exact denominator shrinks, and beta_crit increases.

---

## 5. Claim update

Accepted:

```text
The old H2 simple law is valid for the symmetric witness/control.
The old H2 simple law is not robust to the tested asymmetric cases.
The break mechanism is positive G_LOW: LOW has continuation value beyond one-shot exploitation.
```

Not claimed:

```text
- no global asymmetric theorem
- no exhaustive channel robustness result
- no H>=3 result yet
- no D_max measurement yet
```

---

## 6. Research consequence

The unified law must be revised from:

```text
CLAMP wins when fixed one-shot Delta amortizes D.
```

to:

```text
CLAMP wins when its full continuation advantage over the best free accumulating alternative amortizes D.
```

For H=2:

```text
beta_crit_exact = (imm_LOW - imm_CLAMP) / (E[V1|CLAMP] - E[V1|LOW])
```

But the scientific content is now the decomposition:

```text
G_LOW and G_CLAMP measure how much the simple one-shot approximation missed.
```

---

## 7. Next actions

```text
1. Add an H2 correction addendum to the unified amortization hypothesis.
2. Proceed to H>=3 with D_LOW=0 and D_LOW>0.
3. Track delayed CLAMP policies explicitly.
4. Estimate D_max_like and test the [1,3) sharper bin.
5. Patch stale joint-map script output.
```

Human Action Required: NONE
