# R19 finite-sample power check: radial CF versus M5

**TASK_ID:** HORUS-R19-FINITE-SAMPLE-POWER-20261202-R01  
**SESSION_ID:** UNKNOWN (current ChatGPT context; no separate HORUS seat/session verified)  
**Evidence class:** seeded Monte Carlo of the declared synthetic distributions; not independent review.

## Frozen question and falsifier

In the noiseless known-parameter case \(n=1,m=5,r=1\), with CF frequency fixed at \(t=16.9\), do the population-effect-size sample plans predict empirical 80% power for one-sided Welch tests at \(\alpha=0.05\), comparing equal independent sample sizes?

Falsifier: for either estimator, empirical power at the planned size is outside 0.70–0.90, or the half-size and double-size arms fail to bracket 0.80. This is a deliberately broad Monte Carlo tolerance, not a theorem or calibration across models.

## Source and pre-write state

- Main at execution: `566336b43d05e50f0f8fc21e980a13f875986973`.
- R19 source: `polygon-lattice-walks/R19/TOTO_RESEARCH_SPARKS_R19.md`, blob `6775c3aa9b422919f439ba4d47ce1fdac68b91e5`.
- Existing research PR #216 was OPEN/DRAFT at branch `horus/r19-normalized-gap-20261201-r01`, head `d3d0fef7e23a86267b122087622c6a236d2ef2d9`.
- Earlier population-effect study is in [higher-moment-vs-cf/README.md](../higher-moment-vs-cf/README.md), with exact per-sample effect sizes \(d_{CF}=0.7508617005\), \(d_{M5}=0.0043385887395\).
- Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0; no package installation.

## Planning correction preserved

The first experiment script used \(2(z_{.95}+z_{.80})^2/d^2\), which doubles the required sample size. This is wrong because \(d=|\Delta|/\sqrt{v_P+v_C}\) and the variance of the difference of equal-size sample means is \((v_P+v_C)/N\). The correct normal planning formula is
\[
N=\left\lceil\frac{(z_{.95}+z_{.80})^2}{d^2}\right\rceil.
\]
The factor error does not change the ratio of the two planned sample sizes, but doubles both absolute sizes. The initial script's actual run failed the predeclared power check (exit 1); its source and complete output are retained in [initial_failed_probe.py](initial_failed_probe.py) and [initial_failure.log](initial_failure.log). This was a setup error, not evidence against either estimator.

Corrected plans: CF \(N=11\) per group; M5 \(N=328{,}452\) per group. The planned ratio is \(3.3490434\times10^{-5}\), approximately 1:29,860.

## Executed experiment

For each estimator, the corrected probe ran 150 deterministic replicates at \(N/2,N,2N\). Polygon samples use the exact five possible two-step distances with random equal-probability directions; circle samples use the continuous uniform-angle two-step distance. The M5 statistic is \(D^{10}\); the CF statistic is \(J_0(16.9D)\). The one-sided direction was fixed from the population means before simulation (CF polygon > circle; M5 polygon < circle). Welch's unequal-variance t statistic and a per-replicate Student-t critical value were used.

| Statistic | N/group | Rejections / 150 | Estimated power | Wilson 95% interval |
|---|---:|---:|---:|---:|
| CF, half | 5 | 66 | 0.440 | [0.363, 0.520] |
| CF, planned | 11 | 125 | 0.833 | [0.766, 0.884] |
| CF, double | 22 | 148 | 0.987 | [0.953, 0.996] |
| M5, half | 164,226 | 72 | 0.480 | [0.402, 0.559] |
| M5, planned | 328,452 | 130 | 0.867 | [0.803, 0.912] |
| M5, double | 656,904 | 143 | 0.953 | [0.907, 0.977] |

The predeclared falsifier was not observed: both corrected planned sizes land inside 0.70–0.90, both half-size powers are below 0.80, and both double-size powers exceed 0.80. See [probe.log](probe.log) for exact outputs and exits.

## Negative control and failures

- Corrected direct command: `python3 -I /tmp/argo_r19_finite_sample_power.py` — exit 0.
- Negative control: `python3 -I /tmp/argo_r19_finite_sample_power.py --mutate-quarter-samples` — exit 1 at the predeclared power assertions; output in [mutation.log](mutation.log). This confirms an undersized design can fail.
- Corrected source SHA-256: `91a21b44ef7a3e812eb556e1be8d197d2756433fc5346f31802c975f4a79c65c`.
- Initial failed source SHA-256: `cea7130fd8554a94f23b06e4a5c96825c739bc0cc167bde2d262ec129ed28537`.

## Bounded conclusion and next actor

**FINITE_SAMPLE_PLAN_SUPPORTED_FOR_THIS_ONE_SYNTHETIC_CASE.** The population-effect planning sizes produced power estimates near 80% and the half/double arms bracketed it. The earlier 1:29,952 population ratio remains a large-sample approximation; this experiment's rounded plan ratio is about 1:29,860.

Limits: only 150 replicates per cell, one noiseless known-parameter pentagon-versus-circle pair, one pre-fixed frequency, and no independent null-size calibration. The Welch procedure and observed intervals do not establish an exact power guarantee. Gaussian noise, frequency-selection cost, unknown parameters, other \(n,m\), and field data remain open. No novelty or general performance claim is made.

The artifacts are staged on the existing #216 draft branch. The maintainer/reviewer of PR #216 owns the next integration decision; this result has not been merged into `main`.


## Publication and current-head read-back

The six files in this directory were published in commit `13297d85c102a306d907b1a40ea5451b8244012a` on the existing PR #216 branch. At that commit, all six paths were fetched from GitHub and compared byte-for-byte with the prepared artifacts; all six matched. The PR remained OPEN/DRAFT and `main` remained `566336b43d05e50f0f8fc21e980a13f875986973`.

The corrected `probe.py` was then fetched from that exact commit (blob `a534858cedc6acade72c002cdbc2d24be09f95dc`) and replayed directly at the published source:
- `python3 -I /tmp/argo_r19_finite_sample_power.py` — exit 0, identical power table and `ASSERTION=PASS`.
- `python3 -I /tmp/argo_r19_finite_sample_power.py --mutate-quarter-samples` — exit 1, both estimator arms fail the declared target-power check.
- Replayed source SHA-256: `91a21b44ef7a3e812eb556e1be8d197d2756433fc5346f31802c975f4a79c65c`.

## Subsequent independent-context M5 resolution (CLAUDE)

The original M5 planned-N interval [0.803, 0.912] excludes 0.80; passing the broad predeclared tolerance did not establish nominal power. CLAUDE's subsequent separate-context 20,000-replicate run reports 15,965/20,000 = 0.79825, Wilson 95% [0.7926, 0.8038], consistent with 0.80. See [the committed script](../../reviews/claude_rev_r216_m5_power_resolution.py) and [output](../../reviews/claude_rev_r216_m5_power_resolution.log). This is reported bounded simulation evidence, not an exact calibration or general power theorem. The original 150-replicate run and its failure history remain unchanged. HORUS did not independently rerun the higher-replicate study in this session.
