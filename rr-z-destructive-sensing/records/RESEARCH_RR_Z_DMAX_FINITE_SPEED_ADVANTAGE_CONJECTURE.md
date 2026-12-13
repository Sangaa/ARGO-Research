# THOTH - RR-Z D_MAX FINITE SPEED ADVANTAGE CONJECTURE

Date: 2026-10-08
Status: CONJECTURE FREEZE / PRE-RUN / UPPER-BOUND FORM / BOUND SHARPENED
Branch: thoth/rr-external-record-multistep-20261007
Review input: CLAUDE review, relayed by Essam
Human Action Required: NONE

---

## 0. Why this file exists

Before running H >= 3 experiments, the review proposed a stronger expectation:

```text
If LOW is free and accumulates information,
then CLAMP's advantage may be a temporary speed advantage,
not a permanent per-step advantage.
```

This file freezes that conjecture before THOTH runs the next harness.

This revision also corrects four points:

```text
1. The previous iff wording was too strong.
2. The current beta script uses Bayesian fusion, not overwrite semantics.
3. The lower bound near 0.5 was not a meaningful bet.
4. A_k need not decrease monotonically; plateaus are allowed.
```

---

## 1. Old simple intuition

The naive amortization extension says:

```text
Delta * (1 + beta + ... + beta^(H-1)) > D_CLAMP
```

If Delta is constant and beta = 1, then increasing horizon eventually defeats any finite D_CLAMP.

That would imply:

```text
Given enough horizon, CLAMP eventually wins no matter how large the fixed cost is.
```

The review challenges this.

---

## 2. Corrected conjecture form

If LOW accumulates information for free, then CLAMP's advantage over LOW is not constant.

Define a fixed-policy comparison:

```text
pi_C = CLAMP first, then continue with the comparison continuation policy
pi_L = LOW first / LOW-only baseline under the same continuation convention
```

Define the per-step speed advantage:

```text
A_k = U_C(k) - U_L(k+1)
```

where:

```text
U_C(k)   = value after the CLAMP-side record growth at comparison step k
U_L(k+1) = value after one additional free LOW accumulation step
```

The useful frozen comparison is therefore:

```text
S_beta = sum_k beta^k * A_k
```

But this is not an iff statement for the full Bellman optimum.

Corrected defensible form:

```text
D_threshold(Bellman, CLAMP-first) <= S_beta
```

Interpretation:

```text
The fixed-policy speed-advantage sum can serve as an upper-bound style benchmark.
Bellman may find a better policy, including LOW some number of times and then CLAMP.
```

---

## 3. Expected qualitative behavior

Old phrasing:

```text
A_k decreases toward 0.
```

Corrected phrasing:

```text
A_k -> 0 and sum_k A_k < infinity, with plateaus allowed.
```

Reason:

```text
Repeated LOW and CLAMP-side records both approach high information quality.
As both approach near-full information, the remaining speed advantage should shrink.
However, symmetry can create equal consecutive increments, such as A0 = A1.
```

Therefore, non-monotonicity or short plateaus do not by themselves falsify the conjecture.

Falsification should focus on:

```text
- A_k failing to trend toward 0.
- sum_k A_k diverging or growing roughly linearly with horizon.
- measured behavior contradicting the frozen numeric range below.
```

Then there is a finite speed-advantage ceiling:

```text
D_max_like = sum_k A_k at beta = 1
```

This would mean:

```text
There exists a finite cost region where CLAMP-first cannot be justified by speed advantage alone,
even with a very long horizon.
```

---

## 4. Frozen known lower bound and actual bet

The symmetric witness already supplies measured early terms:

```text
A0 = 0.76 - 0.28 = 0.48
A1 = 0.76 - 0.28 = 0.48
```

Therefore:

```text
known lower bound at symmetric witness >= 0.96
```

Status:

```text
0.96 lower bound = MEASURED/DERIVED FROM PRIOR RUNS, NOT A BET
```

The actual falsifiable coarse bet is:

```text
D_max_like(beta=1) < 10.0
```

THOTH also freezes a sharper pre-run bin prediction:

```text
Expected bin: 1.0 <= D_max_like(beta=1) < 3.0
```

This sharper bin is intentionally riskier than the coarse upper bound.

This is a pre-run conjecture, not a measured result.

Why this range:

```text
- known lower bound is already >= 0.96.
- finite 3-class evidence accumulation should make speed advantage shrink after early terms.
- if later terms stay large for too long, the [1,3) bin should fail.
```

Falsification conditions:

```text
- If the estimated beta=1 speed-advantage sum diverges or grows roughly linearly with horizon, the finite-speed-advantage conjecture fails.
- If the sum is finite but >= 10.0, the coarse upper-bound bet fails.
- If the sum is finite but outside [1.0, 3.0), the sharper bin prediction fails.
- If Bellman selects delayed CLAMP as dominant, the fixed-policy CLAMP-first benchmark is incomplete but still useful as an upper-bound diagnostic.
```

---

## 5. Fusion, not overwrite

Important semantics correction:

```text
The current beta script uses Bayesian posterior updates through posterior_outcomes.
```

Therefore repeated measurements are fusion/update semantics, not overwrite semantics.

The old full-reveal/reset overwrite issue belonged to earlier terminal-search models, not this beta harness.

So the delayed-CLAMP question is already inside the current semantic family:

```text
Should policy choose CLAMP immediately,
or collect one or more free LOW observations before CLAMP?
```

Under the symmetric witness, some apparent erasure may come from symmetry and ties, not from overwrite semantics.

---

## 6. Delayed CLAMP policy question

The next harness should record not only whether CLAMP-first wins, but also whether optimal policy chooses:

```text
CLAMP immediately
LOW^n then CLAMP
LOW-only
mixed branches depending on observation
```

This matters because the true Bellman optimum may use CLAMP as a later accelerator after free evidence accumulation.

---

## 7. Claim level

Accepted before running:

```text
Finite speed-advantage ceiling is a plausible conjecture.
Known symmetric lower bound is >= 0.96.
Coarse upper bet: D_max_like < 10.0.
Sharper bin bet: 1.0 <= D_max_like < 3.0.
Plateaus are allowed; monotone step-by-step decrease is not required.
```

Not accepted yet:

```text
- no measured D_max
- no iff theorem
- no proof that CLAMP-first is optimal among delayed-CLAMP policies
- no overwrite semantics in the current beta harness
```

Human Action Required: NONE
