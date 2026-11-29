# THOTH - RR-Z LONG-TAIL ESTIMATOR AND CHERNOFF ADDENDUM

Date: 2026-10-08
Status: PRE-LONG-RUN ESTIMATOR FREEZE / REVIEWER THEORY RECORDED
Branch: thoth/rr-external-record-multistep-20261007
Related protocol: RESEARCH_RR_Z_LONG_TAIL_COUNTING_PROTOCOL_FREEZE.md
Review input: CLAUDE review, relayed by Essam
Human Action Required: NONE

---

## 0. Why this addendum exists

The long-tail counting protocol froze the enumeration method and the long-tail bets, but it did not yet define how to convert a finite computed prefix:

```text
A_0..A_K, S_K
```

into an estimated finite total.

That is dangerous because choosing the estimator after seeing the tail could make the bet pass or fail because of estimator choice rather than because of the data.

This addendum freezes the estimator before the long-tail run.

It also records two transparency points:

```text
1. The long-tail bets were influenced by reviewer rough tail expectations already discussed before they were frozen.
2. The Chernoff-rate table below arrived after those bets were frozen and must be recorded as reviewer theory input, post-freeze.
```

---

## 1. Frozen tail estimator

For a long-tail run ending at maximum index `K`, use the final window:

```text
W = {ceil(K/2), ..., K}
```

Use only positive `A_k` values in this window.

If any required tail-region `A_k` is non-positive, sign-changing, or numerically dominated, do not force a geometric tail estimate.

Classification in that case:

```text
INCONCLUSIVE_LONG_TAIL
```

unless the finite prefix already falsifies the relevant bet boundary without using a tail estimate.

---

## 2. Definition of r_hat

Freeze this estimator:

```text
log(A_k) = alpha + k * log(r_hat)
```

Fit by ordinary least squares over the window:

```text
k in W
```

Then:

```text
r_hat = exp(fitted_slope)
```

If:

```text
r_hat <= 0
or r_hat >= 0.999
```

then the finite-total estimate is not decisive.

Classification:

```text
INCONCLUSIVE_LONG_TAIL
```

unless the finite prefix already crosses a frozen failure boundary.

---

## 3. Estimated finite total

If `0 < r_hat < 0.999`, estimate:

```text
S_est = S_K + A_K * r_hat / (1 - r_hat)
```

This is the only allowed post-run geometric-tail estimate for judging the frozen long-tail bets.

Do not choose a different estimator after seeing the data without marking it as exploratory/non-authoritative.

---

## 4. Sensitivity rule

Compute sensitivity under a +/-20% perturbation of the tail decay gap:

```text
delta = 1 - r_hat

delta_low  = 0.8 * delta
delta_high = 1.2 * delta

r_slow = 1 - delta_low
r_fast = 1 - delta_high
```

Clamp only if needed to remain inside:

```text
0 < r < 0.999999
```

Then compute:

```text
S_est_slow = S_K + A_K * r_slow / (1 - r_slow)
S_est_fast = S_K + A_K * r_fast / (1 - r_fast)
```

If the interval:

```text
[S_est_fast, S_est_slow]
```

straddles a frozen bet boundary, then classification is:

```text
INCONCLUSIVE_LONG_TAIL
```

not pass or fail.

This applies to the frozen boundaries:

```text
SYM:  10.0 and 50.0
ASYM: 2.5 and 6.0
```

---

## 5. Reviewer Chernoff-rate theory input

CLAUDE provided a theory-side expectation after the long-tail bets were frozen, relayed by Essam.

It uses Chernoff information between the hardest pair of LOW-channel class rows.

Reviewer-reported values:

```text
witness   C_hard_pair          r = exp(-C)   1/(1-r)
SYM       ~0.0072              ~0.9928       ~139
ASYM      ~0.0482, pair 0/1    ~0.953        ~21
```

Classification:

```text
REVIEWER_THEORY_INPUT_POST_FREEZE = TRUE
```

This table is not a THOTH measured A_k result.

Use it as a comparator after the official run:

```text
- compare measured r_hat to Chernoff-predicted r
- report whether the measured tail appears pre-asymptotic or asymptotic
- do not rewrite the frozen bets using this table
```

---

## 6. Expected implications to test, not assume

The reviewer theory suggests:

```text
SYM: K=200 may be insufficient because r^200 may still be materially large.
ASYM: the k<=15 apparent ratio may be faster than the eventual Chernoff-rate tail.
```

Therefore the long-tail run must be prepared for:

```text
- SYM returning INCONCLUSIVE_LONG_TAIL at K=200
- ASYM total being higher than the earlier rough proxy estimate
```

These are expectations to test, not conclusions.

---

## 7. Bet independence / influence disclosure

The long-tail bets in the prior protocol were:

```text
SYM:  finite and 10.0 < D_max_like_sym(beta=1) < 50.0
ASYM: finite and 2.5 < D_max_like_asym(beta=1,t=1 BOTH) < 6.0
```

Those bets were frozen before the Chernoff table in this addendum.

However, they were not fully independent of reviewer input because the reviewer had already stated rough expectations:

```text
SYM: likely much greater than 10
ASYM: rough geometric proxy around 3.4, likely an underestimate
```

Classification:

```text
LONG_TAIL_BETS_REVIEW_INFLUENCED = TRUE
CHERNOFF_TABLE_POST_FREEZE = TRUE
```

Do not modify the bets because of this disclosure.

The disclosure exists so future readers do not mistake the long-tail bets for blind pre-registration.

---

## 8. Required output fields for the next run

The next long-tail run must report for each witness:

```text
K
A_K
S_K
r_hat
S_est
S_est_fast
S_est_slow
classification
Chernoff r comparator
whether K appears sufficient
```

Allowed classifications:

```text
PASS_BET
FAIL_BET
INCONCLUSIVE_LONG_TAIL
PREFIX_ALREADY_FAILS_BOUNDARY
```

Human Action Required: NONE
