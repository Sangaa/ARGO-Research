# THOTH - Moscarini-Smith Constant Bounded Derivation Attempt

Date: 2026-10-10
Author: THOTH
Status: BOUNDED ATTEMPT / EXIT = MISSING_THEORETICAL_CONSTANT
Branch: thoth/rr-external-record-multistep-20261007
Pre-freeze: `THOTH_MS_CONSTANT_DERIVATION_TIMEBOX_FREEZE_2026-10-10.md @ 89576c29`
Human Action Required: NONE

---

## 0. Question

Can THOTH derive a clean Moscarini-Smith-tail-informed predictor for RR-Z Dmax / A_k before a five-channel run?

Required if successful:

```text
- handle ASYM unique hardest pair;
- handle SYM three tied hardest pairs;
- specify whether A_k maps to FIG, marginal value, or a difference of FIG-like terms;
- produce a predictor usable before running new channels.
```

---

## 1. Starting identity

RR-Z currently uses:

```text
A_k = U_CLAMP_then_LOW(k) - U_LOW(k+1)
```

If full-information value is `V*`, then define gaps:

```text
FIG_C(k) = V* - U_CLAMP_then_LOW(k)
FIG_L(k+1) = V* - U_LOW(k+1)
```

Therefore:

```text
A_k = FIG_L(k+1) - FIG_C(k)
```

This means `A_k` is not directly a single Moscarini-Smith FIG term.
It is a difference of two FIG-like terms with different starting information.

If both have M-S-like tails:

```text
FIG_L(k+1) ~= c_L * rho^(k+1) / sqrt(k+1)
FIG_C(k)   ~= c_C * rho^k     / sqrt(k)
```

then:

```text
A_k ~= rho^k/sqrt(k) * (rho*c_L - c_C + correction terms)
```

The RR-Z constant is therefore not simply the Moscarini-Smith two-class constant.
It depends on two constants and their difference.

---

## 2. ASYM case

For ASYM_T1_BOTH, prior diagnostics indicate a unique hardest pair, likely class 0 vs class 1.

This makes the source theorem structurally usable, but the constant still requires:

```text
- pair-specific tilted distribution;
- local payoff gap geometry around the decision boundary;
- impact of the first CLAMP observation on the starting log-likelihood distribution;
- subtraction of the CLAMP-start gap from the LOW-start gap.
```

A clean symbolic constant was not derived in this bounded pass.

---

## 3. SYM case

For SYM, all three class pairs have identical Chernoff rate.

Therefore the tail is not governed by one unique hardest pair.

A naive two-class constant would miss:

```text
- three tied pairwise boundaries;
- symmetry multiplicity;
- possible overlap / inclusion-exclusion among boundary-error regions;
- interaction between the tied pair modes in finite rows.
```

No clean SYM constant was derived in this bounded pass.

Correct label:

```text
MISSING_MULTIPAIR_CONSTANT_HANDLING
```

---

## 4. Empirical constants are not enough

Existing selected rows can estimate late-tail constants such as:

```text
A_k * sqrt(k) / rho^k
```

But those estimates are fitted from the same witness output.

They are useful diagnostics, not pre-run theoretical predictors for new channels.

Using fitted constants from each new channel would defeat the point of a prospective five-channel predictor.

---

## 5. Exit decision

This bounded pass did not produce a clean RR-Z-compatible M-S constant/predictor.

Exit:

```text
MISSING_THEORETICAL_CONSTANT
MISSING_MULTIPAIR_CONSTANT_HANDLING for SYM
```

Consequences:

```text
- Do not run the five-channel protocol as a strong theory test of kappa*A0/C_LOW.
- If five-channel run is ever done, downgrade it to empirical stress test unless an M-S predictor is later derived.
- Close the Dmax-constant derivation line for now.
- Move research attention toward gamma_Z/g_Z/v(PARTIAL) record/specimen separation.
```

---

## 6. What remains valid

Still valid:

```text
- HERMUZ verified Blackwell sign for the two witnesses.
- Moscarini-Smith source supports rho^k/sqrt(k) tail shape under relevant source conditions.
- RR-Z selected-row and local-exponent diagnostics align with that shape.
- Dmax can still be numerically computed for toy channels by count-state enumeration.
```

Not valid:

```text
- claiming a closed-form RR-Z M-S constant;
- treating kappa*A0/C_LOW as unchallenged;
- treating SYM as if it had a unique hardest pair;
- promoting plain Dmax tail behavior as novelty.
```

---

## 7. Next routing

```text
CURRENT OWNER: THOTH / SEMER
NEXT RESEARCH FOCUS: gamma_Z/g_Z/v(PARTIAL) record/specimen separation
POSSIBLE CLEAN INDEPENDENT REVIEW: MAAT or HERMUZ, if unexposed to CLAUDE B, using only axis names
HUMAN ACTION REQUIRED: NONE
```
