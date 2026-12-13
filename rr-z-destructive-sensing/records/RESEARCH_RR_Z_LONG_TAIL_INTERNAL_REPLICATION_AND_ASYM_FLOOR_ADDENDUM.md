# THOTH - RR-Z LONG-TAIL INTERNAL REPLICATION AND ASYM NUMERICAL FLOOR ADDENDUM

Date: 2026-10-08
Status: POST K=1500 REVIEW / INTERNAL REPLICATION RECORDED
Branch: thoth/rr-external-record-multistep-20261007
Review input: CLAUDE review, relayed by Essam
Human Action Required: NONE

---

## 0. Why this addendum exists

After the K=1500 long-tail run, CLAUDE reported an independent implementation using count-state enumeration with multinomial probabilities / gammaln rather than THOTH's script path.

This is not independent external verification.

Classification:

```text
INTERNAL_REPLICATION_WITH_DIFFERENT_CODE = TRUE
INDEPENDENT_EXTERNAL_VERIFICATION = FALSE
```

---

## 1. Replication result

Reviewer reported:

```text
SYM:
  S_15 matches first harness: ~6.192303
  S_300 ~= 28.92
  geometric tail proxy approaches ~30.7
  THOTH K=1500 value ~= 30.78

ASYM_T1_BOTH:
  S_15 matches first harness: ~2.599977
  S_k stabilizes to ~= 3.466983 from about k=300 onward
  THOTH K=1500 S_K ~= 3.466982805
```

Accepted interpretation:

```text
The long-tail totals are not artifacts of one script implementation.
```

Boundary:

```text
The replication confirms numerical consistency only.
It does not convert ASYM_T1_BOTH from INCONCLUSIVE_LONG_TAIL to PASS_BET under the frozen K=1500 estimator.
```

---

## 2. ASYM K=1500 inconclusive cause

For ASYM_T1_BOTH, the K=1500 run produced:

```text
S_K ~= 3.466982805
```

inside the frozen interval:

```text
2.5 < D_max_like_asym < 6.0
```

But the official K=1500 estimator returned:

```text
INCONCLUSIVE_LONG_TAIL
```

because the estimator window was:

```text
W = {750, ..., 1500}
```

and the A_k values in that window were at numerical floor / sign-noise.

Reviewer reported ASYM tail examples:

```text
A_200 ~= 1.6e-6
A_300 ~= 1.1e-8
A_400 ~= 7.4e-11
```

and derived:

```text
r_200_to_300 ~= 0.951
Chernoff comparator ~= 0.953
```

Implication:

```text
The ASYM K=1500 inconclusive result is caused by choosing a K/window too far into numerical floor for this witness, not by evidence of non-convergence.
```

---

## 3. Future K-selection rule

For future witness-specific long-tail runs, choose K using the witness-specific tail rate rather than one K for all witnesses.

Frozen heuristic for future protocol design:

```text
Choose K so that A_K >= 1e-10 when possible.
```

Rationale:

```text
A_K should remain above numerical floor while still deep enough to show tail-rate behavior.
```

This is a future design rule, not retroactive scoring of the K=1500 run.

---

## 4. ASYM recovery run status

Accepted:

```text
A separate ASYM_T1_BOTH recovery run may be performed with K=300 and W={150,...,300}, because the first K=1500 run failed by numerical-floor window selection.
```

Required transparency:

```text
The recovery run exists because K=1500 produced INCONCLUSIVE_LONG_TAIL for ASYM_T1_BOTH.
It is not a blind pre-registration.
It must not erase or relabel the K=1500 result.
```

Human Action Required: NONE
