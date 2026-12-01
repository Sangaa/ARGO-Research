# THOTH - RR-Z Moscarini-Smith Tail Local-Exponent Addendum

Date: 2026-10-09
Status: ADDENDUM TO SELECTED-ROW DIAGNOSTIC / NO NEW WITNESS RUN
Branch: thoth/rr-external-record-multistep-20261007
Parent diagnostic: `RESEARCH_RR_Z_MS_TAIL_SELECTED_ROW_DIAGNOSTIC_2026-10-09.md`
Source: CLAUDE review relayed by Essam
Human Action Required: NONE

---

## 0. Purpose

The prior selected-row diagnostic compared stability of:

```text
geometric:        A_k / rho^k
Moscarini-Smith:  A_k * sqrt(k) / rho^k
```

CLAUDE suggested a sharper diagnostic: estimate the local power-law exponent alpha in:

```text
A_k / rho^k ~= const * k^(-alpha)
```

Using two rows `(k1, r1)` and `(k2, r2)`, where:

```text
r_i = A_ki / rho^ki
```

compute:

```text
alpha = -log(r2/r1) / log(k2/k1)
```

Moscarini-Smith tail form predicts:

```text
alpha -> 0.5
```

---

## 1. Freeze / leakage note

This addendum is not a fresh blinded run.

```text
Expectation before this addendum: alpha should approach 0.5 if the Moscarini-Smith sqrt(k) correction is the right tail shape.
```

The expectation was relayed in chat before this addendum was written, but not frozen in a separate commit before calculation.

Future rule:

```text
PREDICTION_COMMIT_BEFORE_CALCULATION
```

For this addendum, claim level remains:

```text
POST-HOC ADDENDUM WITH PRE-CHAT EXPECTATION
```

not:

```text
FULLY SEALED TEST
```

---

## 2. Local exponent results from recorded selected rows

| Witness | Range | local alpha |
|---|---:|---:|
| SYM | 500 -> 1000 | 0.43 |
| SYM | 750 -> 1500 | 0.46 |
| ASYM_T1_BOTH | 100 -> 200 | 0.60 |
| ASYM_T1_BOTH | 200 -> 300 | 0.52 |

Interpretation:

```text
The local exponents move toward the Moscarini-Smith alpha = 0.5 expectation in both witnesses.
```

This is stronger than only comparing max/min ranges because it directly tests the power-law correction implied by:

```text
A_k ~= const * rho^k / sqrt(k)
```

---

## 3. ASYM k=150 anomaly note

CLAUDE also noted that the ASYM selected-row sqrt-corrected value at k=150 appears lower than neighboring rows.

Possible explanation to test later:

```text
A second class-pair mode has not fully died out yet.
```

Candidate note:

```text
The hardest pair has C ~= 0.048.
A secondary pair may have C ~= 0.073 and can still perturb the finite selected rows before the asymptotic single-pair tail dominates.
```

Claim boundary:

```text
This is an explanatory hypothesis, not yet verified from pairwise Chernoff decomposition.
```

---

## 4. Updated diagnostic conclusion

Accepted from selected rows:

```text
Both the stability diagnostic and local-exponent diagnostic support the Moscarini-Smith tail shape over a pure geometric tail on the recorded rows.
```

Still not claimed:

```text
- no full-array verification
- no theorem-condition verification from Moscarini-Smith source text
- no exact theoretical constant computed
- no replacement of five-channel protocol
```

Required protocol consequence:

```text
Any five-channel test must include a Moscarini-Smith-tail-informed competitor, not only kappa*A0/C_LOW.
```

Human Action Required: NONE
