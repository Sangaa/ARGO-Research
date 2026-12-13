# THOTH - RR-Z SYMMETRY INTERPOLATION METRIC SHARPENING ADDENDUM

Date: 2026-10-08
Status: PRE-RUN METRIC SHARPENING / ACCEPTED REVIEW
Branch: thoth/rr-external-record-multistep-20261007
Related protocol: RESEARCH_RR_Z_SYMMETRY_INTERPOLATION_PROTOCOL_FREEZE.md
Review input: CLAUDE review, relayed by Essam
Human Action Required: NONE

---

## 0. Why this addendum exists

The previous symmetry interpolation protocol used the criterion:

```text
G_LOW(t) > EPS_G for every tested t > 0
EPS_G = 1e-6
```

The review identified a numerical trap:

```text
If G_LOW(t) grows linearly from zero, e.g. G_LOW(t) ~= c*t,
then for very small t the value may fall below EPS_G even though the symmetric point is isolated.
```

Example:

```text
c ~= 0.1
t = 1e-6
G_LOW(t) ~= 1e-7 < 1e-6
```

That would make the original criterion falsely look like a local stable neighborhood.

This addendum accepts the correction and replaces the decisive small-t criterion.

---

## 1. Revised small-t diagnostic

The scientific distinction is:

```text
isolated symmetry point:
  G_LOW(t) ~= c*t with c > 0 near t = 0

stable neighborhood:
  G_LOW(t) = 0, within numerical noise, over a nontrivial interval 0 < t <= t_star
```

Therefore the run must record:

```text
s_LOW(t)   = G_LOW(t) / t
s_CLAMP(t) = G_CLAMP(t) / t
```

for small positive grid points.

Primary small-t grid:

```text
t in {1e-6, 1e-5, 1e-4, 1e-3}
```

---

## 2. Revised thresholds

Keep the previous larger-scale threshold for ordinary break reporting:

```text
EPS_G = 1e-6
```

But do not use it as the sole isolation criterion at tiny t.

Add a near-noise threshold:

```text
EPS_ZERO = 1e-12
```

Use it to detect exact/near-exact zero behavior in the small-t region.

---

## 3. Classification rules

### 3.1 Isolated-direction classification

Classify the selected interpolation direction as isolated if:

```text
G_LOW(t) > EPS_ZERO
and s_LOW(t) = G_LOW(t) / t is positive and reasonably stable
across t in {1e-6, 1e-5, 1e-4, 1e-3}.
```

Operational stability check:

```text
max(s_LOW_small) / min(s_LOW_small) <= 10
```

where the min is taken over positive slopes above EPS_ZERO/t.

This ratio threshold is deliberately loose. It is meant to distinguish a genuine first-order slope from numerical dust, not prove differentiability.

### 3.2 Stable-neighborhood classification

Classify a local stable neighborhood only if:

```text
abs(G_LOW(t)) <= EPS_ZERO
and abs(G_CLAMP(t)) <= EPS_ZERO
```

for all tested small positive t up to at least one nontrivial t_star.

For the current grid, a minimal support for this classification requires:

```text
t_star >= 1e-4
```

If G remains near zero only at 1e-6 but grows by 1e-5 or 1e-4, do not call that a stable neighborhood.

### 3.3 Ambiguous classification

Classify ambiguous if:

```text
- small-t G values are above EPS_ZERO but slopes vary wildly,
- signs oscillate,
- values are dominated by numerical precision,
- or the pattern-validity gates fail in a way that prevents meaningful beta-shift interpretation.
```

---

## 4. Interpolation arms

The first protocol moved LOW and CLAMP together:

```text
P_LOW(t)   = (1-t) P_LOW_sym   + t P_LOW_asym
P_CLAMP(t) = (1-t) P_CLAMP_sym + t P_CLAMP_asym
```

But `G_LOW` can depend on CLAMP because `V1_full` after LOW may choose CLAMP.

Therefore add a second arm:

```text
LOW_ONLY arm:
  P_LOW(t)   = (1-t) P_LOW_sym + t P_LOW_asym
  P_CLAMP(t) = P_CLAMP_sym
```

The original arm is retained as:

```text
BOTH arm:
  P_LOW(t)   = (1-t) P_LOW_sym   + t P_LOW_asym
  P_CLAMP(t) = (1-t) P_CLAMP_sym + t P_CLAMP_asym
```

Interpretation:

```text
If G_LOW grows in LOW_ONLY, LOW asymmetry alone is sufficient.
If G_LOW grows only in BOTH, the effect depends on the continuation action set, especially CLAMP availability/shape.
```

Future optional extension:

```text
CLAMP_ONLY arm:
  P_LOW(t)   = P_LOW_sym
  P_CLAMP(t) = (1-t) P_CLAMP_sym + t P_CLAMP_asym
```

This is optional for the first run, not required.

---

## 5. Revised pre-run hypothesis

Replace the old hypothesis:

```text
G_LOW(t) > EPS_G for every tested t > 0
```

with:

```text
For the selected asymmetric direction, the symmetric witness is expected to be isolated in the small-t slope sense:
G_LOW(t) / t should remain positive and roughly stable over t in {1e-6, 1e-5, 1e-4, 1e-3},
for at least the BOTH arm, and possibly for LOW_ONLY.
```

Expected outcome before running:

```text
BOTH arm: isolated-direction classification likely
LOW_ONLY arm: open diagnostic; no strong claim beyond measurement
```

---

## 6. D_max implication retained with caution

If the isolated-direction classification holds only for BOTH but not LOW_ONLY, later D_max runs should preserve that distinction.

If LOW_ONLY also shows isolation, then the symmetric witness may be a fragile point even under low-channel perturbation alone.

In either case, D_max_like should be measured side by side on:

```text
- symmetric witness
- valid asymmetric witness
```

not only on the symmetric witness.

---

## 7. Claim level

Accepted now:

```text
The previous EPS_G-only criterion was too blunt for tiny t.
Slope-based small-t diagnostics are required before interpreting local stability.
LOW_ONLY arm is required to separate LOW-channel perturbation from joint continuation effects.
```

Not yet claimed:

```text
- no P(t) result yet
- no proof of isolation
- no stable-neighborhood conclusion
- no D_max consequence until measured
```

Human Action Required: NONE
