# THOTH - RR-Z LONG-TAIL COUNTING K=1500 FIRST RUN

Date: 2026-10-08
Status: FIRST LONG-TAIL RUN / K=1500 SINGLE STAGE
Branch: thoth/rr-external-record-multistep-20261007
Script: rr_z_long_tail_counting_k1500.py
Human Action Required: NONE

---

## 0. Scope

This run follows the frozen decisions:

```text
K = 1500 single-stage run
A_POS_EPS = 1e-15
Estimator window W = {ceil(K/2), ..., K} = {750, ..., 1500}
```

The run compares:

```text
SYM
ASYM_T1_BOTH
```

using the frozen estimator:

```text
log(A_k) = alpha + k*log(r_hat)
S_est = S_K + A_K*r_hat/(1-r_hat)
```

---

## 1. SYM result

Selected values:

```text
k      A_k                  S_k
0      4.800000000000e-01   0.480000000000
1      4.800000000000e-01   0.960000000000
4      4.235520000000e-01   2.268672000000
5      4.080000000000e-01   2.676672000000
6      3.945216000000e-01   3.071193600000
8      3.736510272000e-01   3.830657107200
9      3.627558950400e-01   4.193413002240
15     3.128890646207e-01   6.192303327553
25     2.554764495827e-01   8.986825368855
50     1.719740019044e-01   14.164265875272
100    9.498873202364e-02   20.528906639306
200    3.627562723552e-02   26.517203826348
500    2.968135384705e-03   30.405919628193
750    4.142168547789e-04   30.727439808423
1000   6.020498618398e-05   30.773043296517
1500   1.356903806427e-06   30.780735880747
```

Estimator:

```text
positive_fraction = 1.0
POSITIVE_WINDOW_FILTER_USED = False
r_hat = 0.992405398540
Chernoff comparator r ~= 0.9928
S_K = 30.780735880747
S_est = 30.780913190731
S_est_fast = 30.780883412917
S_est_slow = 30.780957857453
sensitivity interval = [30.780883412917, 30.780957857453]
```

Frozen bet:

```text
10.0 < D_max_like_sym(beta=1) < 50.0
```

Classification:

```text
PASS_BET
```

Reason:

```text
S_est lies inside the frozen interval, and the +/-20% decay-gap sensitivity interval does not straddle either frozen boundary.
```

---

## 2. ASYM_T1_BOTH result

Selected values:

```text
k      A_k                  S_k
0      3.800000000000e-01   0.380000000000
1      3.030400000000e-01   0.683040000000
4      1.920500358400e-01   1.383781075840
5      1.816360834304e-01   1.565417159270
6      1.539817039455e-01   1.719398863216
8      1.262577487943e-01   1.983668793243
9      1.160270881834e-01   2.099695881426
15     6.949196398325e-02   2.599977271221
25     3.093435525787e-02   3.035807924500
50     5.442738848606e-03   3.377751295821
100    3.010770065797e-04   3.461586275635
200    1.607993588948e-06   3.466951866920
500    4.583000645653e-13   3.466982805645
750   -1.552091788426e-13   3.466982805627
1000  -2.098321516542e-13   3.466982805584
1500  -2.873257187730e-13   3.466982805465
```

Estimator window behavior:

```text
W = {750, ..., 1500}
positive_fraction = 0.0
POSITIVE_WINDOW_FILTER_USED = True
```

Frozen bet:

```text
2.5 < D_max_like_asym(beta=1,t=1 BOTH) < 6.0
```

The finite prefix at K=1500 is inside the frozen interval:

```text
S_K = 3.466982805465
```

But the official frozen estimator cannot produce an authoritative geometric tail estimate because fewer than 50% of W terms are positive above A_POS_EPS.

Classification:

```text
INCONCLUSIVE_LONG_TAIL
```

Reason:

```text
The result is numerically stabilized inside the frozen interval, but the frozen estimator's positivity rule prevents PASS_BET classification.
```

---

## 3. Interpretation

Accepted:

```text
- SYM passes the frozen long-tail bet under the frozen estimator.
- SYM measured r_hat closely matches the reviewer Chernoff-rate comparator.
- ASYM_T1_BOTH stabilizes numerically around S ~= 3.466982805, inside the frozen interval.
- ASYM_T1_BOTH is nevertheless officially INCONCLUSIVE_LONG_TAIL because the estimator window lies in numerical floor territory.
```

Not claimed:

```text
- no ASYM PASS_BET under the frozen rules
- no all-H Bellman theorem
- no infinite-horizon proof independent of estimator
- no proof that numerical floor cannot hide a tiny signed tail
```

---

## 4. Claim level

```text
SYM: PASS_BET
ASYM_T1_BOTH: INCONCLUSIVE_LONG_TAIL under frozen estimator
```

Human Action Required: NONE
