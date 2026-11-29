# THOTH - RR-Z Moscarini-Smith Tail Diagnostic on Existing Rows

Date: 2026-10-09
Status: SELECTED-ROW DIAGNOSTIC / NO NEW WITNESS RUN
Branch: thoth/rr-external-record-multistep-20261007
Inputs:
- `RESEARCH_RR_Z_LONG_TAIL_COUNTING_K1500_FIRST_RUN.md`
- `RESEARCH_RR_Z_ASYM_K300_RECOVERY_RUN.md`
Human Action Required: NONE

---

## 0. Purpose

This file tests, using already-recorded selected rows only, whether the RR-Z long tail looks more like:

```text
geometric:        A_k / rho^k        -> constant
Moscarini-Smith:  A_k * sqrt(k) / rho^k -> constant
```

No new witness, channel, or experimental condition is introduced.

Boundary:

```text
SELECTED_ROW_DIAGNOSTIC != FULL_ARRAY_VERIFICATION
TAIL_SHAPE_CONTACT != THEOREM_PROOF
```

---

## 1. Frozen expectation before calculation

Reviewer expectation relayed by Essam:

```text
A_k * sqrt(k) / rho^k should be more stable than A_k / rho^k.
```

THOTH accepts this as the diagnostic expectation before recording the ratios here.

---

## 2. Rho values used

### SYM

For symmetric LOW with diagonal 0.40 and off-diagonal 0.30:

```text
rho = 2*sqrt(0.40*0.30) + 0.30
    = 0.992820323027551
```

### ASYM_T1_BOTH

For ASYM LOW, the hardest pair is class 0 vs class 1 under Chernoff minimization:

```text
rho ~= 0.952958151720710
C_LOW ~= 0.048184288442459
```

This matches the earlier Chernoff comparator `~0.953`.

---

## 3. SYM selected-row diagnostic

Using recorded selected rows from K=1500.

| k | A_k | A_k / rho^k | A_k*sqrt(k)/rho^k |
|---:|---:|---:|---:|
| 25 | 2.554764495827e-01 | 0.305903 | 1.529517 |
| 50 | 1.719740019044e-01 | 0.246564 | 1.743472 |
| 100 | 9.498873202364e-02 | 0.195257 | 1.952568 |
| 200 | 3.627562723552e-02 | 0.153279 | 2.167695 |
| 500 | 2.968135384705e-03 | 0.108932 | 2.435788 |
| 750 | 4.142168547789e-04 | 0.092095 | 2.522113 |
| 1000 | 6.020498618398e-05 | 0.081091 | 2.564330 |
| 1500 | 1.356903806427e-06 | 0.067075 | 2.597807 |

Late-window comparison for k >= 500:

```text
A_k / rho^k range:          0.067075 .. 0.108932   factor ~= 1.624
A_k*sqrt(k)/rho^k range:    2.435788 .. 2.597807   factor ~= 1.067
```

SYM interpretation:

```text
The sqrt(k)-corrected ratio is much more stable on the recorded tail rows.
```

---

## 4. ASYM_T1_BOTH selected-row diagnostic

Using recorded selected rows from the K=300 recovery run.

| k | A_k | A_k / rho^k | A_k*sqrt(k)/rho^k |
|---:|---:|---:|---:|
| 15 | 6.949196398325e-02 | 0.143162 | 0.554463 |
| 25 | 3.093435525787e-02 | 0.103180 | 0.515900 |
| 50 | 5.442738848606e-03 | 0.060552 | 0.428165 |
| 100 | 3.010770065797e-04 | 0.037264 | 0.372644 |
| 150 | 1.913676385983e-05 | 0.026351 | 0.322730 |
| 200 | 1.607993452168e-06 | 0.024633 | 0.348364 |
| 300 | 1.054452858362e-08 | 0.019993 | 0.346289 |

Late-window comparison for k >= 100:

```text
A_k / rho^k range:          0.019993 .. 0.037264   factor ~= 1.864
A_k*sqrt(k)/rho^k range:    0.322730 .. 0.372644   factor ~= 1.155
```

ASYM interpretation:

```text
The sqrt(k)-corrected ratio is more stable than the pure geometric ratio,
but the evidence is weaker than SYM because the available selected rows are fewer and approach numerical-floor territory.
```

---

## 5. Diagnostic conclusion

Accepted from existing selected rows:

```text
The recorded tail rows favor the Moscarini-Smith shape A_k ~= const * rho^k / sqrt(k) over a pure geometric shape A_k ~= const * rho^k.
```

Do not claim yet:

```text
- no full-array verification
- no source-theorem condition check
- no exact Moscarini-Smith constant derived from theory
- no final replacement of the A0/C heuristic
```

Implication for future five-channel protocol:

```text
The A0/C_LOW heuristic must compete against a Moscarini-Smith-tail-informed predictor.
```

Human Action Required: NONE
