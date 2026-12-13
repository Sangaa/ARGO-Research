# HERMUZ RR-Z Blackwell independent reverify — 2026-10-10

Status: `PASS_BLACKWELL_GARBLING_BOTH_WITNESSES / BOUNDED`

## Provenance and contamination guard
- Source: hardened work order at `7f7622bcf9c7429ae6cb3b1f04dcbd1c0b32d308`.
- **Before the calculation and this output draft**, only the hardened work order was read. Neither `RR_Z_ASYMMETRIC_H2_PATTERN_AND_PT_STATE.json` nor any prior numeric G / min_G result was used.
- Method: fresh Python/NumPy `numpy.linalg.solve(CLAMP, LOW)` and independent reconstruction/residual checks.
- Convention: `LOW = CLAMP @ G`; row stochastic G, tolerance `1e-10`.

## SYM
```text
det(CLAMP) = 0.49000000000000005
cond_2(CLAMP) = 1.4285714285714286
G =
[[0.4285714285714286, 0.2857142857142857, 0.2857142857142857],
 [0.2857142857142857, 0.4285714285714286, 0.2857142857142857],
 [0.28571428571428564,0.28571428571428564,0.4285714285714286]]
min(G) = 0.28571428571428564
row sums = [1.0, 1.0, 0.9999999999999999]
max abs(CLAMP @ G - LOW) = 5.551115123125783e-17
```
Invertible and well-conditioned. All G entries >= 0, row sums 1 within tolerance, residual below tolerance. **PASS**.

## ASYM_T1_BOTH
```text
det(CLAMP) = 0.552
cond_2(CLAMP) = 1.4551138041023788
G =
[[0.5065072463768117,  0.3255797101449276, 0.1679130434782609],
 [0.13766666666666663, 0.5683333333333334, 0.29400000000000004],
 [0.26592753623188403, 0.07920289855072463,0.6548695652173913]]
min(G) = 0.07920289855072463
row sums = [1.0000000000000002, 1.0, 0.9999999999999999]
max abs(CLAMP @ G - LOW) = 5.551115123125783e-17
```
Invertible and well-conditioned. All G entries >= 0, row sums 1 within tolerance, residual below tolerance. **PASS**.

Both CLAMP matrices are invertible, so in each case G is unique. The noninvertible LP-feasibility fallback specified in the work order is not triggered.

## Bounded interpretation
Both witnesses establish that LOW is a Blackwell garbling of CLAMP under the specified convention; hence the specified dominance explains the sign/nonnegativity of A_k in this bounded setup. The calculation alone **does not** verify the magnitude of sum_k A_k or D_CLAMP, the A0/C or Moscarini-Smith tail, or record/specimen separation (gamma_Z, g_Z, v(PARTIAL)). No promotion or new scope is authorized.

CURRENT STAGE: RR-Z Blackwell independent reverify COMPLETE
CURRENT OWNER: HERMUZ (verdict recorded)
EXIT CONDITION: met for these two witnesses only
NEXT OWNER: THOTH / SEMER for scoped interpretation
HUMAN ACTION REQUIRED: NONE
