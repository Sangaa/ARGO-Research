# THOTH - RR-Z H>=3 / DMAX FIRST OFFICIAL RUN

Date: 2026-10-08
Status: FIRST OFFICIAL RUN / BOUNDED HORIZON + FIXED-POLICY SUM
Branch: thoth/rr-external-record-multistep-20261007
Script: rr_z_h_ge3_dmax_harness.py
Human Action Required: NONE

---

## 0. Scope

This is the first official THOTH H>=3 / Dmax run after the protocol corrections.

Witnesses:

```text
SYM            = original symmetric witness
ASYM_T1_BOTH   = P_LOW=LOW_ASYM, P_CLAMP=CLAMP_ASYM, uniform prior
```

D_LOW cases:

```text
D_LOW = 0.00
D_LOW = 0.05
```

The `D_LOW=0.05` case is a bounded positive-cost probe. It is not a universal D_LOW sweep.

Outputs:

```text
- Bellman first-action CLAMP thresholds for H=1..6
- fixed-policy A_k and S_beta through k=15
- delayed-CLAMP policy diagnostics
- repeated-CLAMP after initial CLAMP diagnostics
- stale joint-map script supersede notice
```

---

## 1. Review exposure boundary

For ASYM_T1_BOTH at beta=1, reviewer-seen early thresholds had already been recorded before this official run:

```text
H2 = 0.683
H3 = 0.972
H4 = 1.192
H5 = 1.384
```

The official run reproduces that shape, but the early H<=5 threshold shape is no longer fully independent.

Still independent in this run:

```text
- official A_k sequence
- S_beta partial sums
- D_LOW=0.05 probe
- delayed/repeated CLAMP diagnostics
- stale joint-map supersede
```

---

## 2. Bellman first-action CLAMP thresholds

Threshold means the largest `D_CLAMP` at which the first action can still be CLAMP.

```text
witness        D_LOW   H1        H2        H3        H4        H5        H6
SYM            0.00    0.480000  0.960000  1.411200  1.845120  2.268672  2.676672
SYM            0.05    0.530000  1.010000  1.490000  1.970000  2.422840  2.856760
ASYM_T1_BOTH   0.00    0.380000  0.683040  0.972221  1.191731  1.383781  1.565417
ASYM_T1_BOTH   0.05    0.430000  0.783040  1.086080  1.352905  1.556501  1.735797
```

Interpretation:

```text
- Symmetric witness accumulates a larger CLAMP-first threshold quickly.
- Asymmetric witness still grows, but with a smaller speed-advantage ceiling trajectory.
- D_LOW=0.05 raises early thresholds because LOW is no longer free.
```

---

## 3. Fixed-policy A_k / S_beta results

Definition used by the harness:

```text
A_k = U_C(k) - U_L(k+1)
```

where:

```text
U_C(k)   = expected exploit value after one CLAMP then k LOW observations
U_L(k+1) = expected exploit value after k+1 LOW observations
```

Partial sum:

```text
S_beta(beta=1, K) = sum_{k=0..K} A_k
```

### 3.1 SYM selected rows

```text
k   A_k             S_beta
0   0.480000000000  0.480000000000
1   0.480000000000  0.960000000000
4   0.423552000000  2.268672000000
5   0.408000000000  2.676672000000
6   0.394521600000  3.071193600000
8   0.373651027200  3.830657107200
9   0.362755895040  4.193413002240
15  0.312889064621  6.192303327553
```

SYM bet status:

```text
Frozen sharper SYM bin: 1.0 <= D_max_like_sym < 3.0
Result: FAILS as fixed-policy S_beta benchmark by k=6 / H7, because S_beta ~= 3.071 > 3.0.
```

### 3.2 ASYM_T1_BOTH selected rows

```text
k   A_k             S_beta
0   0.380000000000  0.380000000000
1   0.303040000000  0.683040000000
4   0.192050035840  1.383781075840
5   0.181636083430  1.565417159270
6   0.153981703945  1.719398863216
8   0.126257748794  1.983668793243
9   0.116027088183  2.099695881426
15  0.069491963983  2.599977271221
```

ASYM bet status:

```text
Frozen ASYM_T1_BOTH bin: 0.5 <= D_max_like_asym < 2.0
Result: FAILS as fixed-policy S_beta benchmark by k=9 / H10, because S_beta ~= 2.0997 > 2.0.
```

---

## 4. Repeated and delayed CLAMP diagnostics

Policy diagnostics were checked at:

```text
H = 6
D_CLAMP = 0.5 nominal
D_CLAMP ~= H6 threshold - 1e-5
```

### 4.1 SYM

```text
D_LOW=0.00, D_CLAMP=0.5:
  repeated CLAMP after initial CLAMP: NO
  delayed CLAMP after LOW^n: YES for n=1..4

D_LOW=0.00, near H6 threshold:
  repeated CLAMP after initial CLAMP: NO
  delayed CLAMP after LOW^n: NO for n=1..4

D_LOW=0.05, D_CLAMP=0.5:
  repeated CLAMP after initial CLAMP: NO
  delayed CLAMP after LOW^n: YES for n=1..4

D_LOW=0.05, near H6 threshold:
  repeated CLAMP after initial CLAMP: NO
  delayed CLAMP after LOW^n: NO for n=1..4
```

### 4.2 ASYM_T1_BOTH

```text
D_LOW=0.00, D_CLAMP=0.5:
  repeated CLAMP after initial CLAMP: YES, 7 detected nodes
  delayed CLAMP after LOW^n: YES for n=1..4

D_LOW=0.00, near H6 threshold:
  repeated CLAMP after initial CLAMP: NO
  delayed CLAMP after LOW^n: NO for n=1..4

D_LOW=0.05, D_CLAMP=0.5:
  repeated CLAMP after initial CLAMP: YES, 2 detected nodes
  delayed CLAMP after LOW^n: YES for n=1..4

D_LOW=0.05, near H6 threshold:
  repeated CLAMP after initial CLAMP: NO
  delayed CLAMP after LOW^n: NO for n=1..4
```

Interpretation:

```text
The S_beta fixed-policy benchmark is cleanest near the H6 threshold, where repeated CLAMP was not detected.
At nominal D_CLAMP=0.5, ASYM_T1_BOTH can choose repeated CLAMP after initial CLAMP, so the fixed-policy S_beta benchmark is incomplete there as an upper-bound diagnostic.
```

---

## 5. Bet outcomes

### 5.1 Symmetric bet

```text
Frozen sharper SYM bet: 1.0 <= D_max_like_sym < 3.0
Outcome: FAILED as fixed-policy S_beta benchmark.
Reason: S_beta exceeds 3.0 by k=6 / H7.
```

### 5.2 Asymmetric bet

```text
Frozen ASYM bet: 0.5 <= D_max_like_asym < 2.0
Outcome: FAILED as fixed-policy S_beta benchmark.
Reason: S_beta exceeds 2.0 by k=9 / H10.
```

### 5.3 Coarse finite upper bet

The run does not prove infinite-horizon convergence or divergence.

But through k=15:

```text
S_beta_sym(k=15)  ~= 6.1923
S_beta_asym(k=15) ~= 2.6000
```

So both sharper bins were too low.

---

## 6. Claim level

Accepted:

```text
- H<=6 Bellman first-action thresholds recorded for SYM and ASYM_T1_BOTH.
- Fixed-policy S_beta partial sums falsify both sharper numeric D_max bins.
- ASYM_T1_BOTH has repeated CLAMP after initial CLAMP at nominal D_CLAMP=0.5.
- Near the H6 threshold, repeated CLAMP was not detected in this bounded harness.
- Delayed CLAMP exists at nominal D_CLAMP=0.5 for both witnesses.
```

Not claimed:

```text
- no infinite-horizon proof
- no global theorem
- no exhaustive D_LOW sweep
- no proof that repeated CLAMP cannot appear beyond H=6
- no claim that stale joint-map source script was found and directly patched
```

Human Action Required: NONE
