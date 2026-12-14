# R19 — exact fifth-moment noise cost across polygon order

TASK_ID: HORUS-R19-ORDER-COST-GRID-20261202-R01  
AUTHOR: HORUS, current ChatGPT context; platform session ID UNKNOWN  
SOURCE_MAIN: `e6254eac4e08e5c6294d4869bc68bd6a63dfe825`  
SOURCE_R19: `polygon-lattice-walks/R19/TOTO_RESEARCH_SPARKS_R19.md`, blob `6775c3aa9b422919f439ba4d47ce1fdac68b91e5`  
DATE: 2026-12-02

## Frozen question and falsifier

For the exact R19 first-gap statistic (n=1, r=1, first differing order k=m), how does the normal-proxy sample count for the unbiased m-th radial-moment estimator change with known isotropic Gaussian displacement noise and m=3..10?

Falsifier: any grid cell has a gap other than -2 for odd m or +2 for even m, fails exact deconvolution, or has a negative variance. The mutation gate must also exit nonzero when the deliberately injected coefficient error is suppressed and therefore escapes detection.

## Model and method

For S=|D+Z|² with independent Z~N(0,sigma² I₂), the exact inverse statistic is
`Q_m(S)=Σ[j=0..m] (-2 sigma²)^j j! C(m,j)^2 S^(m-j)`.
Exact moments use Laurent coefficients of `(2-z-z⁻¹)^q`: the m-gon average retains exponents divisible by m; the circle average retains exponent 0. All arithmetic is Python `Fraction`.

The reported planning proxy solves
`1.96 sqrt((V_polygon+V_circle)/N) <= |gap|/2`.
It is not a finite-sample coverage guarantee.

## Exact results

The exact gap was -2 for each odd m and +2 for each even m. All 32 (m, sigma²) cells passed exact inverse and nonnegative-variance checks; the probe records both exact variances and N values.

| m | N at σ²=0 | N at σ²=0.1 | N at σ²=1 | N at σ²=5 | N(5)/N(0) |
|---:|---:|---:|---:|---:|---:|
| 3 | 2,636 | 11,016 | 1,117,775 | 862,569,838 | 3.27×10⁵ |
| 4 | 74,136 | 430,696 | 246,120,441 | 2,009,668,626,887 | 2.71×10⁷ |
| 5 | 816,348 | 11,482,041 | 70,541,845,072 | 7,206,004,683,324,364 | 8.83×10⁹ |
| 6 | 15,236,762 | 426,303,976 | 27,644,495,362,067 | 36,811,783,722,068,610,007 | 2.42×10¹² |
| 7 | 208,681,851 | 15,818,298,163 | 13,801,390,981,429,479 | 253,089,910,988,432,311,005,092 | 1.21×10¹⁵ |
| 8 | 3,426,215,852 | 684,632,106,199 | 8,563,125,812,363,776,041 | 2,248,164,604,220,156,805,843,623,524 | 6.56×10¹⁷ |
| 9 | 50,841,154,709 | 31,995,023,676,561 | 6,437,724,309,879,472,763,517 | 25,015,458,052,822,219,098,514,337,668,427 | 4.92×10²⁰ |
| 10 | 803,348,018,426 | 1,659,088,962,858,999 | 5,755,730,565,392,924,000,906,998 | 340,330,622,896,221,640,469,864,117,702,239,482 | 4.24×10²³ |

In this bounded grid, the proxy cost rises sharply with both noise level and order: at m=5, σ²=5 gives about 8.83 billion times the noiseless proxy; at m=10 it gives about 4.24×10²³ times. These are estimator- and model-specific planning values, not universal sample-complexity lower bounds.

## Execution and limits

- Environment: Python 3.12.16, standard library only.
- Positive command: `python3 -I polygon-lattice-walks/R19/order-cost-grid-20261202-r01/probe.py`; direct exit 0.
- Suppressed-mutation command: same with `--suppress-mutant`; direct exit 1 and `NEGATIVE_CONTROL=FAIL (mutation escaped)`, proving the failure path.
- Full exact stdout and command exits: [probe.log](probe.log).

This is an exact finite enumeration for n=1, r=1 and m=3..10. It does not establish finite-sample coverage, unknown-noise behavior, correlated/non-Gaussian noise, robustness to model misspecification, or a bound for all m. No Monte Carlo, external observation, novelty claim, separate chair session, or human-peer review is claimed. It complements #230's population transform and #231's m=5 variance result by extending the same estimator-specific cost across m.

## Handoff

Draft / HOLD for exact-head scientific review. Next holder: an eligible independent reviewer; afterward update the R19 route to distinguish exact population identifiability from the estimator's noise-sensitive finite-sample cost.

