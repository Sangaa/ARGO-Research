# THOTH - RR-Z SYMMETRY INTERPOLATION P(t) FIRST RUN

Date: 2026-10-08
Status: FIRST RUN / ISOLATED-DIRECTION RESULT
Branch: thoth/rr-external-record-multistep-20261007
Protocol: RESEARCH_RR_Z_SYMMETRY_INTERPOLATION_PROTOCOL_FREEZE.md
Metric sharpening: RESEARCH_RR_Z_SYMMETRY_INTERPOLATION_METRIC_SHARPENING_ADDENDUM.md
Script: rr_z_symmetry_interpolation_pt.py
Human Action Required: NONE

---

## 0. Question

The run tests whether the symmetric witness is:

```text
stable neighborhood
```

or:

```text
special isolated point along the selected asymmetric direction
```

The decisive small-t metric is not absolute `G > EPS_G`.

The decisive small-t metric is:

```text
s_LOW(t) = G_LOW(t) / t
```

with:

```text
EPS_ZERO = 1e-12
small_t = {1e-6, 1e-5, 1e-4, 1e-3}
```

---

## 1. Interpolation arms

Two arms were run:

```text
BOTH:
  P_LOW(t)   = (1-t) P_LOW_sym   + t P_LOW_asym
  P_CLAMP(t) = (1-t) P_CLAMP_sym + t P_CLAMP_asym

LOW_ONLY:
  P_LOW(t)   = (1-t) P_LOW_sym + t P_LOW_asym
  P_CLAMP(t) = P_CLAMP_sym
```

Reason:

```text
G_LOW can depend on CLAMP because V1_full after LOW may choose CLAMP.
```

So `LOW_ONLY` checks whether LOW perturbation alone is enough.

---

## 2. Arm classification

```text
BOTH     -> ISOLATED_DIRECTION
LOW_ONLY -> ISOLATED_DIRECTION
```

Small-t slope range:

```text
BOTH:
  min s_LOW = 0.060800016133
  max s_LOW = 0.060816160000
  max/min   = 1.000265524059

LOW_ONLY:
  min s_LOW = 0.060800016133
  max s_LOW = 0.060816160000
  max/min   = 1.000265524059
```

This passes the loose slope-stability criterion:

```text
max(s_LOW_small) / min(s_LOW_small) <= 10
```

---

## 3. Results table

```text
             arm                t            G_LOW          G_CLAMP            s_LOW          s_CLAMP          H1_best        H1_margin      beta_simple       beta_exact       beta_shift    pattern_valid
            BOTH 0.000000000000e+00 0.000000000000e+00 0.000000000000e+00              nan              nan              LOW   0.020000000000   0.041666666667   0.041666666667 0.000000000000e+00             True
            BOTH 1.000000000000e-06 6.080001613284e-08 0.000000000000e+00   0.060800016133 0.000000000000e+00              LOW   0.020000100000   0.041666883681   0.041666888958 5.277808433346e-09             True
            BOTH 1.000000000000e-05 6.080016159427e-07 0.000000000000e+00   0.060800161594 1.110223024625e-11              LOW   0.020001000000   0.041668836810   0.041668889591 5.278084370952e-08             True
            BOTH   0.000100000000 6.080161599975e-06 0.000000000000e+00   0.060801616000 1.110223024625e-12              LOW   0.020010000000   0.041688368508   0.041688896592 5.280843938457e-07             True
            BOTH   0.001000000000 6.081615999992e-05 0.000000000000e+00   0.060816160000 1.110223024625e-13              LOW   0.020100000000   0.041883725776   0.041889034237 5.308460530068e-06             True
            BOTH   0.010000000000   0.000609616000 0.000000000000e+00   0.060961600000 0.000000000000e+00              LOW   0.021000000000   0.043841336117   0.043897203419 5.586730179395e-05             True
            BOTH   0.050000000000   0.003080400000 0.000000000000e+00   0.061608000000 0.000000000000e+00              LOW   0.025000000000   0.052631578947   0.052975125424   0.000343546477             True
            BOTH   0.100000000000   0.006241600000 0.000000000000e+00   0.062416000000 1.110223024625e-15              LOW   0.030000000000   0.063829787234   0.064688855232   0.000859067997             True
            BOTH   0.250000000000   0.016210000000 0.000000000000e+00   0.064840000000 0.000000000000e+00              LOW   0.045000000000   0.098901098901   0.102554752843   0.003653653942             True
            BOTH   0.500000000000   0.034440000000 0.000000000000e+00   0.068880000000 0.000000000000e+00              LOW   0.070000000000   0.162790697674   0.176964303772   0.014173606097             True
            BOTH   0.750000000000   0.054690000000 0.000000000000e+00   0.072920000000 0.000000000000e+00              LOW   0.095000000000   0.234567901235   0.271188376010   0.036620474775             True
            BOTH   1.000000000000   0.076960000000 0.000000000000e+00   0.076960000000 0.000000000000e+00              LOW   0.120000000000   0.315789473684   0.395987328405   0.080197854721             True
        LOW_ONLY 0.000000000000e+00 0.000000000000e+00 0.000000000000e+00              nan              nan              LOW   0.020000000000   0.041666666667   0.041666666667 0.000000000000e+00             True
        LOW_ONLY 1.000000000000e-06 6.080001613284e-08 0.000000000000e+00   0.060800016133 1.110223024625e-10              LOW   0.020000136000   0.041666961806   0.041666967083 5.277818716787e-09             True
        LOW_ONLY 1.000000000000e-05 6.080016159427e-07 0.000000000000e+00   0.060800161594 1.110223024625e-11              LOW   0.020001360000   0.041669618064   0.041669670846 5.278187289320e-08             True
        LOW_ONLY   0.000100000000 6.080161599975e-06 0.000000000000e+00   0.060801616000 1.110223024625e-12              LOW   0.020013600000   0.041696181392   0.041696709579 5.281873245236e-07             True
        LOW_ONLY   0.001000000000 6.081615999992e-05 0.000000000000e+00   0.060816160000 0.000000000000e+00              LOW   0.020136000000   0.041961889202   0.041967207968 5.318766222388e-06             True
        LOW_ONLY   0.010000000000   0.000609616000 0.000000000000e+00   0.060961600000 1.110223024625e-14              LOW   0.021360000000   0.044626441584   0.044683352178 5.691059339225e-05             True
        LOW_ONLY   0.050000000000   0.003080400000 0.000000000000e+00   0.061608000000 0.000000000000e+00              LOW   0.026800000000   0.056635672020   0.057006770192   0.000371098172             True
        LOW_ONLY   0.100000000000   0.006241600000 0.000000000000e+00   0.062416000000 1.110223024625e-15              LOW   0.033600000000   0.072041166381   0.073018334556   0.000977168175             True
        LOW_ONLY   0.250000000000   0.016210000000 0.000000000000e+00   0.064840000000 0.000000000000e+00              LOW   0.054000000000   0.121076233184   0.125642755764   0.004566522581             True
        LOW_ONLY   0.500000000000   0.034440000000 0.000000000000e+00   0.068880000000 0.000000000000e+00              LOW   0.088000000000   0.213592233010   0.233075537663   0.019483304653             True
        LOW_ONLY   0.750000000000   0.054690000000 0.000000000000e+00   0.072920000000 0.000000000000e+00              LOW   0.122000000000   0.322751322751   0.377346818843   0.054595496091             True
        LOW_ONLY   1.000000000000   0.076960000000 0.000000000000e+00   0.076960000000 0.000000000000e+00              LOW   0.156000000000   0.453488372093   0.584182144997   0.130693772904             True
```

---

## 4. Interpretation

The symmetric point is not supported as a stable neighborhood along the selected direction.

Instead, the selected direction behaves like an isolated point:

```text
G_LOW(t) ~= c * t
c ~= 0.0608
```

for small `t`.

Because BOTH and LOW_ONLY agree in the small-t slope, the effect is not caused by moving CLAMP at the same time.

Interpretation:

```text
LOW perturbation alone is sufficient to create positive continuation value for LOW.
```

So the result is not:

```text
LOW prepares for asymmetric CLAMP only.
```

It is:

```text
Breaking LOW symmetry alone makes repeated/free LOW informative already in the H2 continuation metric.
```

---

## 5. Claim update

Accepted for this selected interpolation direction:

```text
- t=0 behaves like an isolated symmetric control, not a measured stable neighborhood.
- BOTH and LOW_ONLY arms both classify as ISOLATED_DIRECTION.
- LOW-side perturbation is sufficient for the observed small-t continuation gain.
- Pattern validity gates remain satisfied across the tested grid.
```

Not claimed:

```text
- no statement across all asymmetric directions
- no proof of mathematical isolation in a neighborhood, only tested-grid/slope evidence
- no D_max measurement yet
- no H>=3 result yet
```

---

## 6. Research consequence

The earlier symmetric RR-Z vaccine witnesses remain mathematically consistent, but they appear to sit on a special symmetry control rather than a representative local neighborhood along this direction.

The next D_max and H>=3 work should therefore measure at least two witnesses side by side:

```text
1. original symmetric witness
2. valid asymmetric witness
```

Human Action Required: NONE
