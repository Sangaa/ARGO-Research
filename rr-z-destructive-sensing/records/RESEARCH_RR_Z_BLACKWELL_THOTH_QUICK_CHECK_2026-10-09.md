# THOTH - RR-Z Blackwell Garbling Quick Check

Date: 2026-10-09
Status: THOTH QUICK CHECK / PENDING HERMUZ REVERIFY
Branch: thoth/rr-external-record-multistep-20261007
Human Action Required: NONE

---

## 0. Purpose

CLAUDE reported that LOW is a Blackwell garbling of CLAMP in both current RR-Z witnesses.

This note records THOTH's quick check only.

Boundary:

```text
THOTH_QUICK_CHECK != HERMUZ_VERIFICATION
BLACKWELL_SIGN_RESULT != DMAX_MAGNITUDE_RESULT
```

---

## 1. Method

Use the row-stochastic channel convention:

```text
LOW = CLAMP @ G
```

Solve:

```text
G = solve(CLAMP, LOW)
```

If `G` has nonnegative entries and rows sum to 1, then LOW can be obtained by adding a stochastic post-processing step after CLAMP.

---

## 2. SYM result

For:

```text
LOW diag = 0.40, off = 0.30
CLAMP diag = 0.80, off = 0.10
```

THOTH computed:

```text
G =
[[0.42857143, 0.28571429, 0.28571429],
 [0.28571429, 0.42857143, 0.28571429],
 [0.28571429, 0.28571429, 0.42857143]]
```

Check:

```text
min(G) = 0.28571428571428564
row sums = [1.0, 1.0, 1.0]
max reconstruction error ||CLAMP@G - LOW||_max ~= 5.55e-17
```

Result:

```text
SYM: LOW is a Blackwell garbling of CLAMP under this convention.
```

---

## 3. ASYM_T1_BOTH result

THOTH computed:

```text
G =
[[0.50650725, 0.32557971, 0.16791304],
 [0.13766667, 0.56833333, 0.29400000],
 [0.26592754, 0.07920290, 0.65486957]]
```

Check:

```text
min(G) = 0.07920289855072463
row sums = [1.0, 1.0, 1.0]
max reconstruction error ||CLAMP@G - LOW||_max ~= 5.55e-17
```

Result:

```text
ASYM_T1_BOTH: LOW is a Blackwell garbling of CLAMP under this convention.
```

---

## 4. Interpretation

If HERMUZ re-verifies this, then:

```text
A_k >= 0
```

is not a numerical discovery for these witnesses. It follows from Blackwell informativeness ordering.

Remaining substantive RR-Z content:

```text
sum_k A_k versus D_CLAMP
finite-horizon/bounded-amortization magnitude
record/specimen separation variants gamma_Z, g_Z, v(PARTIAL)
```

---

## 5. Next action

```text
HERMUZ should independently re-run the garbling check before this is treated as verified.
```

Human Action Required: NONE
