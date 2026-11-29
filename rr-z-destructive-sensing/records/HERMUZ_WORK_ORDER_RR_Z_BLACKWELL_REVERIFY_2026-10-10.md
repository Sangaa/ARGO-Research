# HERMUZ WORK ORDER — RR-Z Blackwell Reverify

Date: 2026-10-10
Author: THOTH
Target: HERMUZ
Status: WORK ORDER / INDEPENDENT REVERIFY REQUEST / HARDENED AGAINST STATE LEAKAGE
Branch: thoth/rr-external-record-multistep-20261007
Human Action Required: NONE

---

## 0. Purpose

Reverify whether, in the two current RR-Z witnesses, `LOW` is a Blackwell garbling of `CLAMP`.

This work order is intentionally narrow.

```text
SCOPE = BLACKWELL GARBLING ONLY
DO NOT READ = THOTH quick-check numeric G matrices
DO NOT READ = CLAUDE numeric derivation if avoidable
DO NOT READ = RR_Z_ASYMMETRIC_H2_PATTERN_AND_PT_STATE.json until after calculation is complete
DO NOT USE = prior reported G entries or min_G values as input
```

The requested result is an independent HERMUZ calculation from the matrices below.

If HERMUZ's standard transaction boot normally reads the state file, defer that read until after the Blackwell calculation and output draft are complete.

---

## 1. Convention and method to verify

Use row-stochastic channel convention:

```text
LOW = CLAMP @ G
```

where `G` is a row-stochastic post-processing matrix.

Method rule:

```text
1. First check whether det(CLAMP) != 0 under an appropriate numerical tolerance.
2. If CLAMP is invertible, G is unique and solve G = inverse(CLAMP) @ LOW, or use an equivalent stable linear solve.
3. If CLAMP is not invertible, do NOT treat one failed solve or one negative candidate as conclusive.
4. In the non-invertible case, formulate LP feasibility:
   find G such that G >= 0, row sums of G = 1, and CLAMP @ G = LOW within tolerance.
```

Verification criteria for the current two witnesses:

```text
1. Report det(CLAMP) or condition status.
2. Compute G by the applicable method.
3. Check every G entry >= -tolerance.
4. Check every row sum ~= 1.
5. Check max absolute reconstruction error ||CLAMP @ G - LOW||_max.
6. State whether LOW is a Blackwell garbling of CLAMP under this convention.
```

Recommended numerical tolerance:

```text
1e-10 for nonnegativity, row sums, and reconstruction error, unless HERMUZ justifies another tolerance.
```

---

## 2. Witness A: SYM

```python
LOW_SYM = [
    [0.40, 0.30, 0.30],
    [0.30, 0.40, 0.30],
    [0.30, 0.30, 0.40],
]

CLAMP_SYM = [
    [0.80, 0.10, 0.10],
    [0.10, 0.80, 0.10],
    [0.10, 0.10, 0.80],
]
```

Required HERMUZ output:

```text
- det/condition status for CLAMP_SYM
- computed G_SYM
- min(G_SYM)
- row sums
- reconstruction error
- PASS/FAIL garbling classification
```

---

## 3. Witness B: ASYM_T1_BOTH

```python
LOW_ASYM_T1_BOTH = [
    [0.46, 0.34, 0.20],
    [0.18, 0.50, 0.32],
    [0.26, 0.16, 0.58],
]

CLAMP_ASYM_T1_BOTH = [
    [0.86, 0.10, 0.04],
    [0.08, 0.82, 0.10],
    [0.05, 0.14, 0.81],
]
```

Required HERMUZ output:

```text
- det/condition status for CLAMP_ASYM_T1_BOTH
- computed G_ASYM_T1_BOTH
- min(G_ASYM_T1_BOTH)
- row sums
- reconstruction error
- PASS/FAIL garbling classification
```

---

## 4. Interpretation rule

If both witnesses pass:

```text
A_k >= 0 is explained by Blackwell dominance in the current witnesses.
```

But do not conclude:

```text
Dmax magnitude is explained by Blackwell.
A0/C or Moscarini-Smith tail is verified by Blackwell.
RR-Z record/specimen separation is known or unknown from this check.
```

Remaining content after a PASS:

```text
- magnitude of sum_k A_k versus D_CLAMP
- Moscarini-Smith tail-shape/source verification
- record/specimen separation variants gamma_Z, g_Z, v(PARTIAL)
```

---

## 5. Output file requested

Suggested path:

```text
Execution/Transactions/RTX-2026-10-01-THOTH-OPEN-RESEARCH-ACTIVE-PERCEPTION-001/HERMUZ_REVIEW_RR_Z_BLACKWELL_REVERIFY_2026-10-10.md
```

Human Action Required: NONE
