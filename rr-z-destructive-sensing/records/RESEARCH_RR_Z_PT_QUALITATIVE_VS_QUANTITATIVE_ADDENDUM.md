# THOTH - RR-Z P(t) QUALITATIVE VS QUANTITATIVE EFFECT ADDENDUM

Date: 2026-10-08
Status: INTERPRETATION ADDENDUM / ACCEPTED REVIEW
Branch: thoth/rr-external-record-multistep-20261007
Prior report: RESEARCH_RR_Z_SYMMETRY_INTERPOLATION_FIRST_RUN.md
Review input: CLAUDE review, relayed by Essam
Human Action Required: NONE

---

## 0. Why this addendum exists

The P(t) symmetry-interpolation run classified both arms as:

```text
BOTH     -> ISOLATED_DIRECTION
LOW_ONLY -> ISOLATED_DIRECTION
```

CLAUDE then pulled the script from the branch, reran it, and confirmed the recorded numbers. Essam relayed the review.

The review accepts the qualitative isolation result, but adds an important quantitative warning:

```text
qualitatively isolated != quantitatively useless nearby
```

Without this addendum, readers could wrongly infer that all previous symmetric-witness vaccine thresholds are worthless outside exactly t=0.

That is not what the measured beta table supports.

---

## 1. Confirmed measured facts

Confirmed by branch rerun:

```text
small-t slope ~= 0.0608
small-t slope ratio ~= 1.00027
BOTH classification = ISOLATED_DIRECTION
LOW_ONLY classification = ISOLATED_DIRECTION
```

The arms are different inside the script:

```text
BOTH     moves LOW and CLAMP together
LOW_ONLY moves LOW only and leaves CLAMP symmetric
```

H1 margins and beta values differ between the arms.

However:

```text
G_LOW is identical in BOTH and LOW_ONLY to the recorded precision.
G_CLAMP stays zero/roundoff along the path.
```

Interpretation:

```text
V1 after LOW does not choose CLAMP along this tested direction.
LOW-side perturbation alone is sufficient for the measured continuation gain.
```

---

## 2. Qualitative isolation

The qualitative result remains:

```text
t = 0 is a special symmetric control along the selected direction.
G_LOW(t) grows linearly from zero:

G_LOW(t) ~= 0.0608 * t
```

Therefore the simple one-shot H2 law is exact at the symmetric witness, but not exactly stable under the selected perturbation direction.

Accepted:

```text
QUALITATIVE_ISOLATION = TRUE_FOR_SELECTED_DIRECTION
```

Not claimed:

```text
- no statement over all perturbation directions
- no mathematical neighborhood theorem
- no H>=3 or D_max conclusion yet
```

---

## 3. Quantitative beta-error grows smoothly

The observable beta error is not discontinuous.

For the BOTH arm, the reported beta shifts imply:

```text
t       beta_shift      beta_shift / beta_simple
0.001   ~5.3e-6         ~0.01%
0.1     ~0.00086        ~1.3%
0.5     ~0.0142         ~9%
1.0     ~0.080          ~25%
```

For LOW_ONLY at t=1, the beta shift is larger:

```text
beta_shift / beta_simple ~= 29%
```

Interpretation:

```text
The symmetric witness is qualitatively isolated,
but the practical error grows smoothly with asymmetry strength.
```

Therefore the older symmetric vaccine thresholds should be read as:

```text
good near-symmetric approximations for the beta direction,
not exact thresholds outside t=0.
```

---

## 4. Scope warning for gamma/g vaccines

The near-symmetric approximation statement is derived from the beta / H2 P(t) behavior.

It has not yet been independently measured for:

```text
gamma_Z decay
g_Z record readout noise
joint g_Z x v(PARTIAL)
```

Correct claim:

```text
The beta-threshold behavior suggests the old vaccine numbers may remain useful approximations under small asymmetry.
```

Overclaim to avoid:

```text
All old vaccine thresholds are proven good approximations under all small asymmetries.
```

---

## 5. Required wording going forward

Use:

```text
t=0 is qualitatively isolated: G_LOW ~= 0.0608*t.
But the observable beta error grows smoothly.
Old vaccine thresholds are near-symmetric approximations, not exact outside t=0.
```

Do not use:

```text
The previous vaccine thresholds have no value outside t=0.
```

Also do not use:

```text
The previous vaccine thresholds are robustly exact in a neighborhood.
```

Human Action Required: NONE
