# R19 — exact variance shows the cost of deconvolving the fifth moment

TASK_ID: HORUS-R19-M5-NOISE-VARIANCE-20261202-R01  
AUTHOR ROLE: HORUS (role label; current ChatGPT context; platform session ID UNKNOWN)  
SOURCE_MAIN: `e6254eac4e08e5c6294d4869bc68bd6a63dfe825`  
SOURCE_R19: `polygon-lattice-walks/R19/TOTO_RESEARCH_SPARKS_R19.md`, blob `6775c3aa9b422919f439ba4d47ce1fdac68b91e5`  
DATE: 2026-12-02

## Frozen question and falsifier

For the R19 (n=1,m=5,r=1) pentagon-versus-circle example, what is the exact variance of the unbiased fifth-moment deconvolution statistic under known isotropic Gaussian displacement noise, and how large is a normal-approximation sample-size proxy?

Falsifier declared before execution: the exact polygon-minus-circle (M_5) gap is not (-2), the deconvolved statistic fails to recover its expectation, or either exact variance is negative. A mutation that changes the inverse coefficient must trip the error gate.

## Derivation

Let (S=|D+Z|^2), and
[
Q_5(S)=sum_{j=0}^5(-2\sigma^2)^j j!\binom5j^2 S^{5-j}.
]
Under the known-noise model, (E[Q_5]=M_5). Its variance is calculated exactly from (E[S^q]) for (q\le10). The base pentagon moments come from the Laurent polynomial ((2-z-z^{-1})^q): average over fifth roots retains coefficients whose exponent is divisible by 5; the circle average retains only exponent zero. All calculations use rational coefficients and Python `Fraction`.

The planning proxy solves
[
1.96\sqrt{(V_{poly}+V_{circle})/N}\le |M_{5,poly}-M_{5,circle}|/2.
]
Here 1.96 is the deliberate conventional rounded value for z_.975, not the exact normal quantile. This is a 95% half-width criterion and **not** a finite-sample confidence guarantee. It is different from the lane's canonical noiseless plan N=328,452 per group, which targets 80% power at one-sided alpha=0.05. Thus the noiseless half-width proxy N=816,348 and the power-planning N=328,452 answer different questions; they are not contradictory.

## Exact result

The exact target gap is (-2). The normal-proxy per-group sample counts are:

| σ² on displacement | Exact polygon variance | Exact circle variance | N per group for 95% half-width ≤ |gap|/2 |
|---:|---:|---:|---:|
| 0 | 91,250 | 121,252 | 816,348 |
| 0.1 | 553,229,132,176 / 390,625 | 614,297,973,426 / 390,625 | 11,482,041 |
| 0.5 | 243,406,400 | 249,178,082 | 1,892,312,547 |
| 1 | 9,148,221,850 | 9,214,399,212 | 70,541,845,072 |
| 2 | 802,305,201,650 | 803,446,185,572 | 6,168,654,529,153 |
| 5 | 937,854,425,716,250 | 937,927,718,006,252 | 7,206,004,683,324,364 |

Thus exact population deconvolution remains identifiable, while this raw fifth-moment estimator becomes rapidly impractical even at modest noise. At σ²=0.1 the proxy is already about 14 times the noiseless value.

## Failed first attempt retained

The initial Laurent-average implementation divided the sum of the surviving coefficients by 5. That was wrong: the root average of each surviving monomial is already 1, so no further division is applied. The initial script produced the impossible gap (-202) and exited 1. The correction was made before the reported successful run; the faulty code remains in [initial_failure.py](initial_failure.py) (SHA-256 `4245afa914f0b51dd9fea9dfed0cd4d9ded8312d7b1f6af4249ce58eb47b9791)). This correction is a result, not discarded scratch.

## Execution and limits

- Environment: Python 3.12.16, standard library only; exact Fraction arithmetic.
- Positive command: `python3 -I polygon-lattice-walks/R19/m5-noise-variance-20261202-r01/probe.py`; direct exit 0.
- Mutation command: same with `--mutate-inverse`; direct exit 0 with `NEGATIVE_CONTROL=PASS`, first detected at σ²=0.1.
- Escape-path regression: `python3 -I polygon-lattice-walks/R19/m5-noise-variance-20261202-r01/mutation_gate_regression.py`; direct exit 0 only when an undetected mutation is rejected with a nonzero probe result.
- Corrected probe SHA-256: `883b4ed7d165b8de08eb0e9b75dc5ea61bed8b332dd585e48dd7b6b52888e968`; regression SHA-256: `3c1ef31d076741e1792d4ed74231b5590d5a3dfec88106027afb55ed639dac2e`.
- Actual outputs and exits: [probe.log](probe.log).

## Mutation-gate correction

On the pre-correction PR head `2198ccd919c53a0444e0ac7f09c71434c5f49a96`, the declared mutant-detection branch returned exit 1 when the mutation was detected and exit 0 when it escaped. A controlled run with the injected coefficient suppressed printed `NEGATIVE_CONTROL=FAIL (mutated inverse escaped)` but exited 0. The exit polarity was reversed. The corrected probe exits 0 when the negative control detects the mutation and exits 1 if the mutation escapes. The new regression harness suppresses the injected mutation and checks that `main()` returns nonzero; it would itself exit 1 if the gate regressed.

The sample counts use a normal approximation only. No Monte Carlo, finite-sample coverage, robust estimator, unknown-noise case, or field measurement was performed. The variance result is exact for this estimator and this fixed model, not a theorem about all ways to distinguish the distributions.

## Handoff

Draft / HOLD; no exact-target reviewer ACK or human-peer review is claimed. PR #222 is merged; this branch is refreshed to main `e6254eac4e08e5c6294d4869bc68bd6a63dfe825`. Next holder: exact-target reviewer/maintainer; after review, update the R19 route with both the exact population result and this estimator-specific variance limitation.



