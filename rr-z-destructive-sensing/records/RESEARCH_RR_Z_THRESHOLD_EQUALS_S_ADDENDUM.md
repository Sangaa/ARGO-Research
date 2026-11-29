# THOTH - RR-Z THRESHOLD EQUALS S_H ADDENDUM

Date: 2026-10-08
Status: POST H>=3 RUN ADDENDUM / BOUNDED EQUALITY OBSERVED
Branch: thoth/rr-external-record-multistep-20261007
Related report: RESEARCH_RR_Z_H_GE3_DMAX_FIRST_RUN.md
Review input: CLAUDE review, relayed by Essam
Human Action Required: NONE

---

## 0. Why this addendum exists

The first H>=3 / Dmax report correctly recorded Bellman thresholds and fixed-policy S_beta partial sums.

CLAUDE then reran the harness and pointed out a stronger pattern:

```text
At D_LOW = 0, for H = 1..6,
Bellman first-action CLAMP threshold equals the fixed-policy partial sum S_{H-1}.
```

This is stronger than saying S_H is merely an upper-bound-style diagnostic.

This addendum accepts that bounded observation.

---

## 1. Observed equality

For the first H>=3 run, define:

```text
S_{H-1} = sum_{k=0..H-1} A_k
```

where:

```text
A_k = U_C(k) - U_L(k+1)
```

Observed at D_LOW = 0:

```text
threshold_H == S_{H-1}
```

for:

```text
H = 1..6
witnesses = SYM and ASYM_T1_BOTH
```

Examples:

```text
SYM H6 threshold        = 2.676672
SYM S through 6 terms   = 2.676672

ASYM H6 threshold       = 1.565417
ASYM S through 6 terms  = 1.565417
```

---

## 2. Interpretation

Within the measured H<=6 range and D_LOW=0:

```text
At the CLAMP-first threshold, Bellman behaves as if the relevant comparison is exactly:

pi_C = CLAMP first, then LOW continuation
pi_L = LOW-only / free accumulation baseline
```

The reviewer interpretation is accepted:

```text
At these thresholds, Bellman chooses between pi_C and pi_L,
with no third policy improving the first-action threshold.
```

This matches the diagnostic result that repeated CLAMP disappears near the H6 threshold in the bounded run.

---

## 3. Boundary of this claim

Accepted:

```text
threshold_H == S_{H-1} for H=1..6, D_LOW=0, SYM and ASYM_T1_BOTH, as measured.
```

Not accepted yet:

```text
- no proof for all H
- no proof for D_LOW > 0
- no proof for all asymmetric directions
- no infinite-horizon theorem
- no claim that repeated CLAMP cannot reappear beyond H=6
```

---

## 4. Required wording going forward

Use:

```text
For D_LOW=0 and H<=6, the measured Bellman threshold equals S_{H-1} in both witnesses.
```

Do not use:

```text
S_beta is only a loose upper-bound diagnostic in the measured threshold regime.
```

Also do not overstate as:

```text
S_beta equals Bellman threshold for all horizons and all costs.
```

Human Action Required: NONE
