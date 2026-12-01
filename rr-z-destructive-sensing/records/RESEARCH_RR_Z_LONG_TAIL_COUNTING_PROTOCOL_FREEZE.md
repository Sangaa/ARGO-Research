# THOTH - RR-Z LONG-TAIL COUNTING PROTOCOL FREEZE

Date: 2026-10-08
Status: PROTOCOL FREEZE / PRE-LONG-RUN
Branch: thoth/rr-external-record-multistep-20261007
Related report: RESEARCH_RR_Z_H_GE3_DMAX_FIRST_RUN.md
Review input: CLAUDE review, relayed by Essam
Human Action Required: NONE

---

## 0. Purpose

The first official H>=3 / Dmax run measured fixed-policy A_k and S_beta only through:

```text
k = 15
```

That was enough to falsify the narrower numeric bins:

```text
SYM sharper bin: 1.0 <= D_max_like_sym < 3.0
ASYM bin:        0.5 <= D_max_like_asym < 2.0
```

But it did not answer the deeper conjecture:

```text
Is the infinite-horizon speed-advantage sum finite?
```

This file freezes the next long-tail counting plan and pre-run bets before executing any k-long enumeration.

---

## 1. Counting strategy

For repeated LOW observations, posterior state depends on observation counts, not observation order.

For three classes, count states are triples:

```text
(n0, n1, n2)
where n0 + n1 + n2 = k
```

Number of count states is O(k^2), not 3^k.

Use multinomial probabilities to compute:

```text
U_L(k) = expected exploit value after k LOW observations
U_C(k) = expected exploit value after one CLAMP and then k LOW observations
A_k    = U_C(k) - U_L(k+1)
S_K    = sum_{k=0..K} A_k
```

Run target:

```text
K >= 200
```

If runtime is cheap, extend beyond 200.

---

## 2. Required outputs

For each witness:

```text
SYM
ASYM_T1_BOTH
```

record:

```text
- A_k at selected k values
- S_K at selected K values
- tail ratio proxies, e.g. A_k / A_{k-1}
- whether A_k appears to trend to 0
- whether S_K appears finite, slowly divergent, or undecidable at K
- comparison with prior frozen bets and failed short-run bins
```

---

## 3. Frozen pre-run bets

These are new long-tail bets, not rewrites of the failed short-run bins.

### 3.1 SYM long-tail bet

The symmetric witness is expected to have a finite speed-advantage sum, but much larger than the previous sharper bin.

Frozen bet:

```text
D_max_like_sym(beta=1) is finite.
10.0 < D_max_like_sym(beta=1) < 50.0.
```

Reasoning before run:

```text
- S_K already reached ~6.19 by k=15.
- Symmetric plateaus and slow decay make the old <3 bin far too low.
- Identifiable repeated evidence should eventually drive A_k toward 0, suggesting finiteness rather than divergence.
```

### 3.2 ASYM_T1_BOTH long-tail bet

The asymmetric witness is expected to be finite and smaller than SYM, but above the old <2 bin.

Frozen bet:

```text
D_max_like_asym(beta=1, t=1 BOTH) is finite.
2.5 < D_max_like_asym(beta=1, t=1 BOTH) < 6.0.
```

Reasoning before run:

```text
- S_K already reached ~2.60 by k=15.
- A_k is decreasing clearly in the bounded run.
- The tail may still add meaningful mass, but should be smaller than SYM due to broken symmetry and faster decay.
```

---

## 4. Failure conditions

The SYM long-tail bet fails if:

```text
- S_K appears divergent or linearly growing through large K,
- or the estimated finite total is <= 10.0,
- or the estimated finite total is >= 50.0.
```

The ASYM long-tail bet fails if:

```text
- S_K appears divergent or linearly growing through large K,
- or the estimated finite total is <= 2.5,
- or the estimated finite total is >= 6.0.
```

If the data are insufficient to classify convergence at K>=200:

```text
verdict = INCONCLUSIVE_LONG_TAIL
```

not pass or fail.

---

## 5. Relationship to threshold equality

The measured H<=6 equality:

```text
threshold_H == S_{H-1}
```

supports using S_K as more than a loose diagnostic in the measured D_LOW=0 threshold regime.

But this protocol still does not assume a theorem for all H.

The long-tail run should report whether threshold equality is being inferred, tested, or left unclaimed.

Default claim before long run:

```text
No all-H threshold equality theorem yet.
```

---

## 6. Claim level

Accepted before running:

```text
- O(k^2) count-state enumeration is the right next method.
- New long-tail bets are frozen separately from failed short-run bins.
```

Not claimed yet:

```text
- no measured K>=200 result
- no convergence proof
- no infinite-horizon D_max value
- no all-H Bellman threshold theorem
```

Human Action Required: NONE
