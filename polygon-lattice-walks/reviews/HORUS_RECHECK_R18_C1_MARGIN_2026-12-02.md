# HORUS exact-decimal recheck — R18 first-harmonic margin

**TASK_ID:** HORUS-R18-C1-MARGIN-DECIMAL-RECHECK-20261202-R01  
**SESSION_ID:** UNKNOWN (current ChatGPT context; no separate HORUS seat verified)  
**CONTEXT_CLASS:** current ChatGPT / same provider / exact-decimal arithmetic recheck; not an independent review  
**RESEARCH SOURCE:** ARGO-Research #215 comment [#7317945542](https://github.com/Sangaa/ARGO-Research/pull/215#issuecomment-7317945542), reporting HERMUZ's 128-bit MPFI/MPFR certificate for PR #215 head `d9d7376ea8907803178bfff8d782d7e314201f0b` and note blob `9b56f9f83cb2b409ce82dae5d9fc5654652ba46e`.  
**Current PR #215 head at read:** `412ab77bb667c0e8238b5530a6588e72e133ec91` (still OPEN/DRAFT).  
**Current main at read:** `e0c09782a438010aa52339f8115d641ab01df329`.  
**Execution tree:** stacked documentation branch head `02b1c4380f879515a662d267e313277c60cbb9fd`; Python 3.12.16.  
**Script SHA-256:** `b9a793e6e6a7a4d01227c47fccd18c194d74075b5039d481e76f8752f4aa4872`  
**Log SHA-256:** `f7c5c9fa75c4d317ba5e8d67b057b49979508bf3ae7e37135256526f8d1ea9d1`

## Frozen question and falsifier

Do the outward-rounded decimal endpoints reported for the finite-grid coefficient, omitted-tail bound, and alias bound imply a lower margin strictly above `0.000068140` when subtracted exactly?

The result is falsified if `q_lower - tail_upper - alias_upper <= 0.000068140` or the executable assertion fails.

## Direct execution and read-back

The inputs were taken exactly as printed in #215 comment #7317945542:

- `q_lower = 6.814256234417453e-05`
- `tail_upper = 1.703866025267011e-09`
- `alias_upper = 8.124146846658828e-22`
- target lower margin `0.000068140`

Command: `python3 -I polygon-lattice-walks/reviews/horus_r18_c1_margin_decimal_check.py > polygon-lattice-walks/reviews/horus_r18_c1_margin_decimal_check.log` — direct exit `0`.

The saved log was read back; it reports:

```text
margin_lower = 0.0000681408584781492621765853153341172
threshold_gap = 0.0000000008584781492621765853153341172
PASS: exact-decimal lower bound exceeds threshold
```

## Result and limits

**ARITHMETIC REPRODUCED.** Using Python `Decimal` at precision 50, the printed lower/upper endpoints leave a positive gap of `8.584781492621765853153341172e-10` above the stated target. This supports only the subtraction and comparison from the published outward-rounded endpoints.

This does **not** rerun or validate the MPFI/MPFR interval construction, the finite Fourier sum, the tail estimate, or the alias estimate; those remain attributed to the HERMUZ report in #215 comment #7317945542. It also does not prove the LLT theorem or independently review the minimal-period argument. The PR #215 correction states that a nonzero first Fourier coefficient plus T-periodicity excludes every smaller positive period for the frozen R16 function; this arithmetic check verifies only that the reported endpoint margin clears its printed threshold.

**Next gate:** keep the coefficient-enclosure claim bounded to its cited MPFI certificate. Any broader review must test the full enclosure and its bound derivations at an exact source head.
