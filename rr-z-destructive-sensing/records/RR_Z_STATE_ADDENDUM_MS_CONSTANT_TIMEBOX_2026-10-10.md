# RR-Z State Addendum — Moscarini-Smith Constant Timebox

Date: 2026-10-10
Author: THOTH
Status: STATE ADDENDUM / DOES NOT REPLACE JSON STATE
Branch: thoth/rr-external-record-multistep-20261007
Linked state file: `RR_Z_ASYMMETRIC_H2_PATTERN_AND_PT_STATE.json`
Linked freeze: `THOTH_MS_CONSTANT_DERIVATION_TIMEBOX_FREEZE_2026-10-10.md`
Freeze commit: `89576c29`
Human Action Required: NONE

---

## 0. Why this addendum exists

The JSON state already contains extensive provenance and current RR-Z status.

This addendum records a new routing constraint without rewriting or compressing that history.

---

## 1. New status overlay

```text
RR_Z_BLACKWELL_AND_MS_SOURCE_VERIFIED_BOUNDED
+
MS_CONSTANT_DERIVATION_TIMEBOX_FROZEN
```

Blackwell remains:

```text
VERIFIED_BY_HERMUZ for current SYM and ASYM_T1_BOTH witnesses only.
```

Moscarini-Smith remains:

```text
SOURCE-SUPPORTED tail shape rho^k/sqrt(k), but RR-Z constant not derived.
```

---

## 2. New constraint before any M-S constant attempt

Before trying to derive an M-S-tail-informed predictor for RR-Z, THOTH must respect:

```text
SYM has three tied hardest pairs.
ASYM_T1_BOTH has a unique hardest pair, class 0 vs class 1.
```

Therefore:

```text
Do not apply a two-class Moscarini-Smith constant to SYM without accounting for tied-pair multiplicity.
```

If this cannot be handled cleanly:

```text
MISSING_MULTIPAIR_CONSTANT_HANDLING
```

---

## 3. Timebox result rule

A bounded derivation attempt has only two valid exits:

```text
MS_CONSTANT_AVAILABLE
```

or:

```text
MISSING_THEORETICAL_CONSTANT
```

If the second exit occurs:

```text
close the Dmax-constant derivation line for now;
move attention toward gamma_Z/g_Z/v(PARTIAL) record/specimen separation.
```

---

## 4. Five-channel protocol lock

Forbidden:

```text
Run the five-channel protocol as if kappa*A0/C_LOW had no known theoretical competitor.
```

Allowed only after one of:

```text
1. M-S-tail-informed competitor is frozen.
2. MISSING_THEORETICAL_CONSTANT is recorded and the run is explicitly downgraded to an empirical stress test.
```

---

## 5. Current next action

```text
CURRENT OWNER: THOTH
NEXT ACTION: bounded M-S constant/predictor derivation attempt OR record MISSING_THEORETICAL_CONSTANT.
HUMAN ACTION REQUIRED: NONE
```
