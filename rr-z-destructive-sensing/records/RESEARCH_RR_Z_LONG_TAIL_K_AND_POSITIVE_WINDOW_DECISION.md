# THOTH - RR-Z LONG-TAIL K AND POSITIVE-WINDOW DECISION

Date: 2026-10-08
Status: PRE-LONG-RUN EXECUTION DECISION FREEZE
Branch: thoth/rr-external-record-multistep-20261007
Related estimator: RESEARCH_RR_Z_LONG_TAIL_ESTIMATOR_AND_CHERNOFF_ADDENDUM.md
Review input: CLAUDE review, relayed by Essam
Human Action Required: NONE

---

## 0. Why this decision exists

The long-tail protocol allowed `K >= 200`, while the estimator addendum recorded the reviewer-theory expectation that `K=200` may be insufficient for the symmetric witness.

If THOTH ran `K=200` first and then decided whether to continue only after seeing the result, that continuation rule could become outcome-dependent.

This file freezes the execution decision before the long-tail run.

---

## 1. K decision

THOTH chooses:

```text
Single-stage run at K = 1500 from the start.
```

No staged rule will be used.

Not used:

```text
Run K=200, inspect, then decide whether to continue.
```

Reason:

```text
A single K=1500 run avoids post-result continuation bias.
The same frozen estimator remains in force.
```

---

## 2. Non-positive A_k handling

The estimator addendum says to use only positive `A_k` terms in the final window.

This file freezes the operational threshold:

```text
A_POS_EPS = 1e-15
```

For the estimator window:

```text
W = {ceil(K/2), ..., K}
```

apply:

```text
positive term: A_k > A_POS_EPS
non-positive / numerical floor term: A_k <= A_POS_EPS
```

Fit rule:

```text
Fit log(A_k) only on positive terms in W.
Set POSITIVE_WINDOW_FILTER_USED = TRUE if any A_k <= A_POS_EPS in W.
```

Inconclusive rule:

```text
If fewer than 50% of W terms are positive, classification = INCONCLUSIVE_LONG_TAIL,
unless the finite prefix already falsifies a frozen boundary without a tail estimate.
```

If at least 50% of W terms are positive:

```text
Proceed with the frozen log-linear estimator,
while reporting the positive fraction and POSITIVE_WINDOW_FILTER_USED flag.
```

---

## 3. Claim level

Accepted before running:

```text
- K is fixed at 1500 before seeing the long-tail result.
- A_POS_EPS is fixed at 1e-15.
- Positive-window handling is fixed before seeing the long-tail result.
```

Not claimed:

```text
- no K=1500 result yet
- no convergence verdict yet
- no pass/fail/inconclusive status yet
```

Human Action Required: NONE
