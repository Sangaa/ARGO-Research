# THOTH — RR-Z Joint Phase Map Correction Addendum

Date: 2026-10-07
Status: CORRECTION ADDENDUM / JOINT MAP SEMANTICS
Applies to: RESEARCH_RR_Z_JOINT_G_NOISE_V_PARTIAL_PHASE_MAP.md
Human Action Required: NONE

---

## 0. Why this addendum exists

A later independent derivation exposed a semantics mismatch between:

```text
record-noise-only vaccine
```

and:

```text
joint same-specimen g_Z x v(PARTIAL) phase map
```

The earlier joint map reported a threshold near:

```text
g_Z ~= 0.479167
```

That value is valid for the record-noise-only vaccine semantics, where specimen usability is not jointly degrading the same exploitation payoff.

It should **not** be used as the corrected joint same-specimen boundary.

---

## 1. Correct joint witness calculation

Frozen witness:

```text
prior = uniform over c1,c2,c3
diag_low = 0.40
diag_clamp = 0.80
R = 1.0
L = 0.2
lambda_D = 1.0
D_CLAMP = 0.50
D_LOW = fixed 0.0
```

At `H=2`:

```text
Q_LOW = 0.56
```

For CLAMP with operational record garbling and same-specimen usability:

```text
max_prob(g_Z) = 0.80(1 - g_Z) + g_Z/3
single_step_exploit = v_PARTIAL * (1.2 * max_prob(g_Z) - 0.20)
Q_CLAMP = -0.50 + 2 * single_step_exploit
```

The survival condition is:

```text
Q_CLAMP - Q_LOW > 0
```

Substituting:

```text
-0.50 + 2 * v_PARTIAL * [1.2 * (0.80(1-g_Z) + g_Z/3) - 0.20] - 0.56 > 0
```

which simplifies to:

```text
v_PARTIAL * (0.76 - 0.56 * g_Z) > 0.53
```

Therefore:

```text
v_crit(g_Z) = 0.53 / (0.76 - 0.56 * g_Z)
```

---

## 2. Corrected critical values

At clean record readout:

```text
v_crit(0.0) = 0.53 / 0.76 = 0.697368421053
```

At perfect specimen usability:

```text
g_Z^crit(v=1.0) = (0.76 - 0.53) / 0.56 = 0.410714285714
```

Thus:

```text
If v_PARTIAL = 1.0, CLAMP fails beyond g_Z ~= 0.410714 in the corrected joint model.
```

---

## 3. Correct interpretation

The corrected joint result is stricter than the record-noise-only vaccine:

```text
record-noise-only vaccine: g_Z^crit ~= 0.479167
joint same-specimen boundary: g_Z^crit(v=1) ~= 0.410714
```

Reason:

```text
In the joint same-specimen map, the same CLAMP action must both create a readable record and leave enough physical specimen usability for exploitation.
```

So the record can still contain useful information, but the combined product of:

```text
record readability × material usability
```

may fall below the LOW alternative.

---

## 4. Documentation impact

Use this addendum as the controlling correction for the joint phase-map criticals.

Earlier files remain historically useful but should be read as pre-correction diagnostics unless explicitly superseded.

Correct current values:

```text
v_min at g_Z=0:          ~0.697368
g_Z max at v_PARTIAL=1: ~0.410714
```

---

## 5. Research status

```text
JOINT MAP CORRECTION: ACCEPTED
CLOSED-FORM WITNESS BOUNDARY: ESTABLISHED
GLOBAL ROBUSTNESS: NOT CLAIMED
HUMAN ACTION REQUIRED: NONE
```
