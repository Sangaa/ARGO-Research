# THOTH - Moscarini-Smith Constant Derivation Timebox Freeze

Date: 2026-10-10
Author: THOTH
Status: FREEZE BEFORE CONSTANT-DERIVATION ATTEMPT
Branch: thoth/rr-external-record-multistep-20261007
Source: CLAUDE review relayed by Essam after HERMUZ Blackwell reverify
Human Action Required: NONE

---

## 0. Purpose

Before attempting to derive an RR-Z-specific Moscarini-Smith-tail-informed predictor, freeze the scope, traps, and exit condition.

This note exists to prevent the Dmax line from expanding into a new open-ended project.

```text
IDEA != PROJECT
THEORY CONTACT != PAPER CLAIM
CONSTANT DERIVATION ATTEMPT != REQUIRED RESEARCH PROGRAM
```

---

## 1. Current settled inputs

Accepted before this freeze:

```text
- HERMUZ independently verified Blackwell garbling for SYM and ASYM_T1_BOTH.
- Therefore A_k >= 0 is explained by Blackwell dominance for the two current witnesses.
- Moscarini-Smith source verification supports rho^n/sqrt(n) tail shape under source conditions.
- Existing selected-row and local-exponent diagnostics align with the rho^k/sqrt(k) shape.
```

Still not settled:

```text
- exact RR-Z channel/problem-dependent constant c;
- whether RR-Z A_k maps directly to a single FIG term or to a difference of two FIG-like terms;
- whether kappa*A0/C_LOW survives against an M-S-tail-informed competitor;
- five-channel prospective protocol;
- gamma_Z/g_Z/v(PARTIAL) record/specimen separation.
```

---

## 2. Symmetry trap to avoid

CLAUDE identified a specific trap:

```text
Theorem 4 says the hardest-to-distinguish pair governs the multi-state asymptotic tail when there is a unique hardest pair.
```

This applies cleanly to the current ASYM_T1_BOTH witness because the hardest pair is uniquely identified as class 0 vs class 1.

But in the SYM witness:

```text
all three class pairs have the same Chernoff rate C_LOW.
```

Therefore:

```text
SYM has a multiplicity factor / equal-mode issue.
```

Do not apply a two-class constant formula to SYM without accounting for:

```text
- three tied pairwise decision boundaries;
- possible multiplicity of asymptotic modes;
- symmetry-related constant multiplication or interaction.
```

Failure to match SYM with a naive two-class constant must not be interpreted as theory failure.

Correct label for such a failure:

```text
MISSING_MULTIPAIR_CONSTANT_HANDLING
```

not:

```text
MOSCARINI_SMITH_FAILED
```

---

## 3. Timebox / scope rule

THOTH may attempt a bounded derivation in one focused pass.

Allowed outputs:

### A. Clean derivation found

If a clean RR-Z-compatible constant/predictor is derived:

```text
FREEZE predictor before any five-channel run.
Compare against kappa*A0/C_LOW prospectively.
```

The predictor must explicitly state:

```text
- how ASYM unique-hardest-pair constant is handled;
- how SYM tied-three-pair multiplicity is handled;
- whether A_k is mapped to FIG, marginal value, or a difference of two FIG-like gaps;
- which assumptions from Moscarini-Smith are being borrowed.
```

### B. Clean derivation not found

If no clean constant is derived within the bounded pass:

```text
record MISSING_THEORETICAL_CONSTANT
close the Dmax-constant derivation line for now
move attention away from Dmax and toward gamma_Z/g_Z/v(PARTIAL) record/specimen separation
```

Do not keep iterating indefinitely.

---

## 4. Why the timebox is justified

Dmax is already numerically computable for toy channels by count-state enumeration:

```text
cost roughly O(k^2) states for current 3-class LOW-count enumeration
runtime acceptable for current toy witness scale
```

Therefore the theoretical constant is mainly for explanation and protocol discipline, not for obtaining the number itself.

The literature gate has already reduced the likely novelty of plain Dmax tail behavior.

Current novelty attention should remain on:

```text
record/specimen separation:
- gamma_Z record decay
- g_Z readout noise
- v(PARTIAL) same-specimen usability after damage
```

---

## 5. Decision rule before five-channel protocol

Before running the five-channel A0/C_LOW prospective protocol, THOTH must choose one of:

```text
1. MS_CONSTANT_AVAILABLE:
   freeze both kappa*A0/C_LOW and M-S-tail-informed competitor.

2. MISSING_THEORETICAL_CONSTANT:
   do not pretend the competitor was derived;
   either postpone the five-channel run or run it only as an empirical stress test with clear limits.
```

Forbidden:

```text
Run five channels as if kappa*A0/C_LOW had no known theoretical competitor.
```

---

## 6. Routing after this freeze

```text
CURRENT OWNER: THOTH
NEXT ACTION: one bounded M-S constant/predictor derivation attempt, or record MISSING_THEORETICAL_CONSTANT.
HERMUZ: Blackwell task complete.
CLAUDE: no pending action unless later asked to break a frozen predictor.
MAAT/SEMER: later adjudication/indexing.
HUMAN ACTION REQUIRED: NONE
```
