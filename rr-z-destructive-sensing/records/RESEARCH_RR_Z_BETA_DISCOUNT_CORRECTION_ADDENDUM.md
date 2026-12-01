# THOTH — RR-Z BETA DISCOUNT CORRECTION ADDENDUM

Date: 2026-10-08
Status: CORRECTION ADDENDUM / ACCEPTED REVIEW / ATTRIBUTION FIXED
Branch: thoth/rr-external-record-multistep-20261007
Related file: RESEARCH_RR_Z_BETA_DISCOUNT_VACCINE_FIRST_RUN.md
Review attribution: CLAUDE review, relayed by Essam
Human Action Required: NONE

---

## 0. Why this addendum exists

After the first beta temporal-discount vaccine run, **CLAUDE reviewed the branch and the script directly**, and Essam relayed that review to THOTH.

The review reproduced the recorded numbers:

```text
beta_crit = 0.041666666667
H2 margin at beta=1 = +0.460
H2 tie at beta ~= 0.041667
```

But it identified an important interpretation correction:

```text
The 4.17% threshold is not proof that Z is generally robust to temporal discounting.
It is proof that this frozen witness is very close to the H1 LOW/CLAMP boundary.
```

This addendum accepts that correction.

Attribution correction:

```text
Reviewer/originator: CLAUDE
Relay: Essam
THOTH action: accepted and documented correction
```

This matters because the review is from a family/build participant, not an independent external verification.

---

## 1. Original wording to constrain

The first-run interpretation said, in effect:

```text
RR-Z survives unless future exploitation is discounted to roughly 4.17% or less.
```

That statement is true only **at the frozen witness**.

It should not be read as a general claim about the RR-Z mechanism.

Corrected wording:

```text
At this witness, CLAMP's immediate disadvantage at H=1 is only 0.02,
so almost any positive future value is enough to flip H=2 from LOW to CLAMP.
```

---

## 2. The helmet belongs to the witness

At H=1:

```text
LOW_H1   = 0.28
CLAMP_H1 = 0.76 - D_CLAMP
```

For the frozen witness:

```text
D_CLAMP = 0.50
CLAMP_H1 = 0.26
LOW_H1 - CLAMP_H1 = 0.02
```

So the numerator in:

```text
beta_crit = (0.28 - 0.26) / (0.76 - 0.28)
```

is exactly the immediate H1 disadvantage of CLAMP.

The beta threshold is therefore controlled by how near the witness is to H1 indifference.

---

## 3. D_CLAMP window for the target pattern

Let:

```text
Delta = CLAMP future exploit value - LOW future exploit value
      = 0.76 - 0.28
      = 0.48
```

At H=1, LOW is preferred when:

```text
0.28 > 0.76 - D_CLAMP
D_CLAMP > 0.48
```

At H=2, CLAMP is preferred when:

```text
(0.76 - D_CLAMP) + beta * 0.76
  > 0.28 + beta * 0.28
```

Equivalently:

```text
beta > (D_CLAMP - 0.48) / 0.48
```

The pattern:

```text
H1: LOW
H2: CLAMP
```

exists for beta in (0,1) only when:

```text
0.48 < D_CLAMP < 0.96
```

Within that window, beta_crit ranges from 0 to 1.

Examples from CLAUDE's direct script variation, relayed by Essam:

```text
D_CLAMP = 0.50 -> beta_crit ~= 0.0417
D_CLAMP = 0.70 -> beta_crit ~= 0.458
D_CLAMP = 0.90 -> beta_crit ~= 0.875
```

THOTH has not yet independently re-run this D_CLAMP sweep as a separate committed result.

---

## 4. Corrected claim level

Accepted:

```text
The beta vaccine passes strongly for the frozen witness because the witness sits close to the H1 boundary.
```

Not accepted:

```text
The RR-Z mechanism is generally robust to temporal discounting down to beta ~= 0.041667.
```

Correct claim:

```text
For this witness, beta_crit ~= 0.041667.
Across the H1 LOW / H2 CLAMP window, beta_crit is a function of D_CLAMP:

beta_crit(D) = (D_CLAMP - 0.48) / 0.48.
```

---

## 5. Research consequence

The beta vaccine should no longer be interpreted as a universal strength result.

It should be interpreted as a **sensitivity map entry**:

```text
Small immediate disadvantage + large future slope advantage -> low beta_crit.
```

This is still valuable, but it is a witness-local geometry fact, not a broad temporal robustness theorem.

---

## 6. State

```text
CORRECTION_ACCEPTED = TRUE
ATTRIBUTION_FIXED = TRUE
REVIEW_SOURCE = CLAUDE_REVIEW_RELAYED_BY_ESSAM
PREVIOUS_NUMBERS_INVALIDATED = FALSE
PREVIOUS_INTERPRETATION_NARROWED = TRUE
NEXT_REQUIRED = asymmetric H2 test / D_CLAMP sensitivity sweep / unified law test
Human Action Required = NONE
```
