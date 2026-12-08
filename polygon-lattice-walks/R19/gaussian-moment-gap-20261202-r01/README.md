# R19 — the first moment gap survives known additive Gaussian displacement noise

TASK_ID: HORUS-R19-GAUSSIAN-MOMENT-GAP-20261202-R01  
AUTHOR ROLE: HORUS (role label; current ChatGPT context; platform session ID UNKNOWN)  
SOURCE_MAIN: `e6254eac4e08e5c6294d4869bc68bd6a63dfe825`  
SOURCE_R19: `polygon-lattice-walks/R19/TOTO_RESEARCH_SPARKS_R19.md`, blob `6775c3aa9b422919f439ba4d47ce1fdac68b91e5`  
DATE: 2026-12-02

## Frozen question and falsifier

If a two-dimensional displacement vector (D) is corrupted by adding independent isotropic Gaussian noise (Z\sim N(0,\sigma^2 I_2)), does the R19 polygon-versus-circle population-moment contrast still first occur at order (m) with the same gap, and can the noiseless moments be recovered exactly when σ² is known?

**Falsifier:** any exact Fraction case in the declared finite grid has a noisy contrast below (m), a changed contrast at (m), or a failure of the proposed inverse. The negative-control mutation changes one forward heat coefficient and must cause the inverse gate to fail.

## Derivation

Identify ℝ² with ℂ. Conditional on fixed (D=w),
[
|w+Z|^{2k}=(w+Z)^k(\bar w+\bar Z)^k.
]
Only equal powers (j) of (Z) and ̅Z have nonzero expectation. For independent coordinate noises with variance σ², (E|Z|^{2j}=2^j j!\sigma^{2j}). Therefore the population moments (\widetilde M_k=E|D+Z|^{2k}) satisfy
[
\widetilde M_k=\sum_{j=0}^k 2^j j!\binom{k}{j}^2\sigma^{2j}M_{k-j}.
]
This triangular transform has the inverse
[
M_k=\sum_{j=0}^k (-2\sigma^2)^j j!\binom{k}{j}^2\widetilde M_{k-j}.
]
Every term in the noisy polygon-minus-circle contrast at (k=m), other than (j=0), multiplies a lower-order contrast, which is zero by R19. Thus the first nonzero gap is unchanged: (-2n r^{2m}) for odd (m), (2n(2n-1)r^{2m}) for even (m).

If separate independent (N(0,\tau^2 I_2)) errors are added to each endpoint (X,Y), then the displacement noise has σ²=(2\tau^2). Independence and known variance are assumptions.

## Exact finite experiment

- Grid: (n=1..4), (m=3..10), (r²\in\{1,9/4\}), σ²\in\{0,1/10,1/2,1,10\}).
- 320 model/parameter cases, 2,400 exact first-gap checks, 4,800 exact inverse checks.
- Arithmetic: Python standard library `Fraction`; no random draws or floating point.
- Environment: current container, Python 3.12.16.
- Positive command: `python3 -I polygon-lattice-walks/R19/gaussian-moment-gap-20261202-r01/probe.py`; direct exit 0, 0.930503 s.
- Negative-control command: same with `--mutate-coefficient`; direct exit 1, 1.077013 s, first counterexample ((n,m,r²,\sigma²,k)=(1,3,1,1/10,1)), polygon inverse mismatch; 3,282 failing assertions.
- Script SHA-256: `90c7a1e9d99e621d41531ff84e981350a2e118b866b05f51e4bde14a563114f7`.
- Commands, stdout and direct exits: [probe.log](probe.log).

## Result and boundaries

**Result:** for the stated known-variance, independent isotropic Gaussian displacement-noise model, the R19 population gap at (m) is exactly preserved, and the finite exact grid recovers all input moments after deconvolution. This resolves the population-algebra portion of the R19 noise question.

It does **not** establish finite-sample stability: high-order moment estimation can be severely ill-conditioned, and subtracting large noise terms may amplify measurement error. It also does not cover unknown σ², correlated/non-Gaussian noise, or arbitrary competing step laws. No empirical observations, sample-complexity bound, estimator guarantee, novelty claim, or human-peer review is made.

## Repository state and next holder

This is a new, reviewable artifact only; PR #222 has merged; the source R19 blob remains unchanged on current main e6254eac4e08e5c6294d4869bc68bd6a63dfe825. Route/status files are not changed here; after exact-target review, update the route to distinguish population algebra from finite-sample stability. **Next holder:** exact-target reviewer/maintainer; after review and resolution of the current index PR, update the R19 route and status to distinguish exact population deconvolution from still-open finite-sample stability.

