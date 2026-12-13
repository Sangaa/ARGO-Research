# THOTH - RR-Z D_MAX A0/C_LOW SCALING FORM FREEZE

Date: 2026-10-08
Status: POST-HOC FORM FREEZE / NOT YET TESTED
Branch: thoth/rr-external-record-multistep-20261007
Review input: CLAUDE review, relayed by Essam
Human Action Required: NONE

---

## 0. Why this file exists

The prior Chernoff scaling hypothesis stated that `1/C_LOW` may be a first-order organizing proxy for `D_max_like`.

That wording was not sufficiently falsifiable.

A reviewer then proposed a sharper post-hoc form derived from the two already-measured witnesses:

```text
D_max_like ~= kappa * A0 / C_LOW
```

This file freezes that sharper form before any multi-channel scaling test.

Classification:

```text
REVIEWER_DERIVED_POST_HOC_FORM = TRUE
TESTED_ON_CURRENT_TWO_POINTS_ONLY = TRUE
NOT_YET_TESTED_PROSPECTIVELY = TRUE
```

---

## 1. Definitions

Use:

```text
A0 = U_C(0) - U_L(1)
```

where:

```text
U_C(0) = expected exploit value after one CLAMP observation
U_L(1) = expected exploit value after one LOW observation
```

and:

```text
C_LOW = Chernoff information of the hardest class pair under the LOW channel.
```

Define:

```text
kappa = D_max_like * C_LOW / A0
```

---

## 2. Current two-point evidence

Reviewer-derived table from already-existing branch numbers:

```text
witness        A0      C_LOW     A0/C_LOW   D_max_like   kappa
SYM            0.48    0.00721   66.6       30.78        0.462
ASYM_T1_BOTH   0.38    0.0482    7.89       3.467        0.440
```

Interpretation:

```text
kappa is close across the two witnesses, differing by about 5%.
```

Boundary:

```text
This is not evidence of a law by itself.
The form was inferred from the same two points it explains.
```

---

## 3. Frozen testable hypothesis

Prospective hypothesis:

```text
D_max_like ~= kappa * A0 / C_LOW
```

with approximately stable kappa.

Frozen acceptance band for the next multi-channel test:

```text
kappa in [0.33, 0.58]
```

Equivalent reading:

```text
The total value of destructive CLAMP is approximately:
initial speed advantage / learning speed of the free LOW channel,
up to a kappa factor in the frozen range.
```

---

## 4. Required future test design

Before running any new scaling test, freeze at least:

```text
5 LOW channels
```

Requirements:

```text
- Keep the CLAMP matrix fixed across all tested channels.
- Vary only the LOW channel.
- Choose LOW channels so C_LOW spans more than 10x.
- Compute A0 and C_LOW before running long-tail D_max measurement.
- Run the same declared D_max estimator family for all channels.
- Report kappa = D_max_like * C_LOW / A0 for every channel.
```

---

## 5. Failure conditions

The simple A0/C_LOW form fails if any of the following happen:

```text
- Any prospective channel has kappa outside [0.33, 0.58].
- kappa changes monotonically/systematically with C_LOW.
- D_max_like ordering is not explained by A0/C_LOW better than by raw LOW diagonal strength.
- Long-tail estimation becomes inconclusive for enough channels that the hypothesis cannot be scored.
```

If kappa drifts systematically, likely implication:

```text
The polynomial prefactor or other finite-horizon structure in A_k matters and cannot be ignored.
```

---

## 6. Claim boundary

Accepted now:

```text
- The sharper A0/C_LOW form is worth testing.
- The current two points are consistent with kappa around 0.44-0.46.
- The form is now falsifiable for a future multi-channel test.
```

Not accepted now:

```text
- no law is established
- no prospective test has passed
- no claim from only two points
- no claim that kappa is universal outside this RR-Z witness family
```

Human Action Required: NONE
