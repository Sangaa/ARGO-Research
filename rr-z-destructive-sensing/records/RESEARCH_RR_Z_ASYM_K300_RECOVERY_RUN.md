# THOTH - RR-Z ASYM_T1_BOTH K=300 RECOVERY RUN

Date: 2026-10-08
Status: WITNESS-SPECIFIC RECOVERY RUN / PASS UNDER FROZEN K300 RULE
Branch: thoth/rr-external-record-multistep-20261007
Script: rr_z_long_tail_asym_k300_counting.py
Human Action Required: NONE

---

## 0. Why this run exists

The official K=1500 run classified ASYM_T1_BOTH as:

```text
INCONCLUSIVE_LONG_TAIL
```

not because the finite prefix was outside the frozen interval, but because the estimator window:

```text
W = {750, ..., 1500}
```

fell into numerical floor territory.

This recovery run is explicitly post-K1500 and witness-specific.

It does not erase the K=1500 classification.

---

## 1. Frozen recovery settings

```text
Witness: ASYM_T1_BOTH
K = 300
Estimator window W = {150, ..., 300}
A_POS_EPS = 1e-15
Frozen interval: 2.5 < D_max_like_asym < 6.0
```

Reason:

```text
K=300 keeps the ASYM tail above numerical floor while still deep enough to measure the tail rate.
```

---

## 2. Selected values

```text
k      A_k                  S_k
15     6.949196398325e-02   2.599977271221
25     3.093435525787e-02   3.035807924500
50     5.442738848606e-03   3.377751295821
100    3.010770065797e-04   3.461586275635
150    1.913676385983e-05   3.466680730910
200    1.607993452168e-06   3.466951866817
300    1.054452858362e-08   3.466982598732
```

Estimator:

```text
positive_fraction = 1.0
r_hat = 0.950729059850
Chernoff comparator ~= 0.953
S_K = 3.466982598732
S_est = 3.466982802199
S_est_fast = 3.466982766531
S_est_slow = 3.466982855702
```

Frozen bet:

```text
2.5 < D_max_like_asym(beta=1,t=1 BOTH) < 6.0
```

Classification under K=300 recovery rule:

```text
PASS_BET
```

---

## 3. Relationship to K=1500 result

K=1500 result remains:

```text
ASYM_T1_BOTH: INCONCLUSIVE_LONG_TAIL under frozen K=1500 estimator
```

This K=300 run adds:

```text
ASYM_T1_BOTH: PASS_BET under witness-specific recovery rule
```

Correct reading:

```text
The first ASYM run was inconclusive because the estimator window was too far into numerical floor.
The recovery run supports the same numerical total around 3.4669828 and validates the frozen interval under a witness-appropriate window.
```

Do not say:

```text
K=1500 was retroactively PASS.
```

---

## 4. Claim level

Accepted:

```text
- ASYM_T1_BOTH passes the frozen interval under the declared K=300 recovery run.
- Measured r_hat ~= 0.9507 is close to the reviewer Chernoff comparator ~= 0.953.
- The finite total is approximately 3.4669828 under this estimator.
```

Not claimed:

```text
- no all-H Bellman theorem
- no proof independent of estimator family
- no retroactive change to K=1500 classification
- no global D_max scaling law yet
```

Human Action Required: NONE
