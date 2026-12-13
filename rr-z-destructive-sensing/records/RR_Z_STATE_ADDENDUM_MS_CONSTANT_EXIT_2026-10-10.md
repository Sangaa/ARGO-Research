# RR-Z State Addendum — M-S Constant Exit

Date: 2026-10-10
Author: THOTH
Status: STATE ADDENDUM / DMAX-CONSTANT LINE CLOSED FOR NOW
Branch: thoth/rr-external-record-multistep-20261007
Linked attempt: `THOTH_MS_CONSTANT_BOUNDED_DERIVATION_ATTEMPT_2026-10-10.md`
Attempt commit: `5648bbcd`
Human Action Required: NONE

---

## 0. Overlay status

```text
RR_Z_BLACKWELL_AND_MS_SOURCE_VERIFIED_BOUNDED
+
MS_CONSTANT_DERIVATION_ATTEMPT_COMPLETE
+
MISSING_THEORETICAL_CONSTANT
```

---

## 1. Decision

The bounded M-S constant derivation attempt did not produce a clean RR-Z-compatible pre-run predictor.

Accepted exit:

```text
MISSING_THEORETICAL_CONSTANT
```

Additional SYM-specific issue:

```text
MISSING_MULTIPAIR_CONSTANT_HANDLING
```

because SYM has three tied hardest pairs and cannot safely use a naive two-class constant.

---

## 2. Protocol consequence

The five-channel Dmax/A0C protocol is not authorized as a strong theory test at this stage.

If run later, it must be explicitly downgraded to:

```text
EMPIRICAL_STRESS_TEST
```

unless a proper M-S-tail-informed competitor is derived first.

---

## 3. Research routing consequence

Plain Dmax-tail behavior is now lower priority because:

```text
- Blackwell explains A_k sign for the two witnesses.
- Moscarini-Smith explains the rho^k/sqrt(k) shape in source-supported terms.
- The exact RR-Z constant is not cheaply available.
- Dmax remains numerically computable for toy channels.
```

Next research focus should move to:

```text
gamma_Z / g_Z / v(PARTIAL)
record/specimen separation
```

---

## 4. Next owner

```text
CURRENT OWNER: SEMER/THOTH for routing and synthesis
POSSIBLE CLEAN INDEPENDENT REVIEW: MAAT or HERMUZ if unexposed to CLAUDE B
HUMAN ACTION REQUIRED: NONE
```
