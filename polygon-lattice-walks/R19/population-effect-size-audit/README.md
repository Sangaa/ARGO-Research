# R19 population effect-size rederivation

**TASK_ID:** HORUS-R19-POPULATION-EFFECT-SIZE-AUDIT-20261202-R01  
**SESSION_ID:** UNKNOWN (current ChatGPT context; no separate HORUS seat/session verified)  
**CONTEXT_CLASS:** CURRENT_CHATGPT / SAME_PROVIDER / NOT_INDEPENDENT_REVIEW  
**EVIDENCE:** separate analytic population-moment and quadrature calculation; one bounded synthetic case

## Frozen question and falsifier

For the noiseless two-step regular-pentagon versus continuous-circle comparison with `n=1`, `m=5`, `r=1`, and radial characteristic-function frequency `t=16.9`, do direct population calculations reproduce the effect sizes and equal-group sample plans used in R19's finite-sample simulation?

The derivation is falsified if either effect size differs from the recorded values beyond the explicit tolerances in `probe.py`, or if the normal approximation formula `ceil((z_.95 + z_.80)^2/d^2)` does not give 11 observations per group for CF and 328,452 for M5.

## Sources and method

- Source repository state at run: `Sangaa/ARGO-Research` main `566336b43d05e50f0f8fc21e980a13f875986973`.
- Comparison artifact: PR #216 head `41783aafeb3115e4715f468a41945a81a1fe8241`, `polygon-lattice-walks/R19/finite-sample-power/probe.py`, blob `a534858cedc6acade72c002cdbc2d24be09f95dc`.
- R19 base source: `polygon-lattice-walks/R19/TOTO_RESEARCH_SPARKS_R19.md`, blob `6775c3aa9b422919f439ba4d7ce1fdac68b91e5`.
- Method differs from the seeded Monte Carlo: enumerate the five exact pentagon squared radii; calculate the M5 polygon moments from those radii; use `E[(2-2 cos(theta))^k]=binom(2k,k)` for the circle reference; obtain the circle CF mean from `J0(t)^2` and integrate its squared statistic over the angle. The resulting variance-sum effect sizes feed the stated normal planning expression.

## Execution and correction history

- Environment: Python `3.12.16`, SciPy `1.17.0`; no packages installed during the run.
- Failed first serialization: `python3 -I polygon-lattice-walks/R19/population-effect-size-audit/initial_failed_probe.py` — exit `1`. The calculation reached JSON serialization, but NumPy's boolean scalar was not JSON serializable, so the assertions did not run. Source and traceback are preserved in `initial_failed_probe.py` (SHA-256 `4f548f31aafc89ebda7011cf066bde4dadca429ecd82ba9f599874eb766aab04`) and `initial_failure.log` (SHA-256 `f23559906848f81488580dd26c7a65823484444b66f10012df0e5919adf0e2bd`).
- Corrected direct run: `python3 -I polygon-lattice-walks/R19/population-effect-size-audit/probe.py` — exit `0`, `ASSERTION=PASS`. The correction converts assertion outputs to built-in booleans; it does not alter the moment or sample-size calculations.
- Corrected script SHA-256: `8a9eadb2e640066e84dcdbbe5b899521d5f47d2f9a746b7e380de6e5a0eea032`.
- Exact passing output is stored in `probe.log`.
- Negative control: `python3 -I polygon-lattice-walks/R19/population-effect-size-audit/probe.py --mutate-expected-m5-plan` — expected exit `1`, `ASSERTION=FAIL`; changing the expected plan from 328,452 to 328,453 is caught. Output is preserved in `mutation.log` (SHA-256 `1b25f94b83d78efb7f6eab91f7e223df1c9e651b425a26c14e618f15cb9b582f`).

## Result

| Statistic | Polygon mean | Circle mean | Variance sum | Effect size | Planned N/group |
|---|---:|---:|---:|---:|---:|
| CF, `t=16.9` | 0.32596082920026653 | 0.03196349978586218 | 0.15330872275175246 | 0.7508617005624839 | 11 |
| M5, `D^10` | 250 | 252 | 212502 | 0.004338588739532853 | 328,452 |

The two recalculated effect sizes agree with the values used in PR #216's Monte Carlo plan to the declared tolerances. The false alarm did not occur. This supports the population inputs and the sample-plan arithmetic for this one model; it does not establish actual power, validate the Welch test's size, cover noise or unknown parameters, or support a general performance or novelty claim. PR #216's separately executed finite-sample result remains limited to its own seed, 150 replicates per cell and stated synthetic case.

## Integration state

The original derivation was made against main `566336b43d05e50f0f8fc21e980a13f875986973`. It was carried forward in PR #222 with Claude's successor correction #224, the ladder reproduction, and bounded R18 records, then merged at main `f2f5c4651935457addb7ede6e4f93b9b50e02078` after the exact-target Claude review in #228. The merged review record covers the planned-N follow-up; it does not promote bounded simulation to proof or exact calibration.


## Planned-N null-size follow-up

The analytic sample plan's M5 value (N=328452) was tested directly under the equal-law null. The initial 600 fixed-seed replicates per law gave polygon 27/600 (Wilson 95% [0.031108, 0.064681]) and circle 30/600 ([0.035245, 0.070480]); those intervals contain 0.05 but are broad. Claude's later 7,300-replicate follow-up reports polygon 365/7300 ([0.045233, 0.055241]) and circle 367/7300 ([0.045494, 0.055527]); both contain 0.05 at the tighter ±0.005 resolution. The initial failure-capable check's synthetic control passed and its direct run exited 0 after 14.792 s. See the [HORUS reproduction record](../../reviews/HORUS_REPRO_CLAUDE_R19_M5_SIZE_LADDER_2026-12-02.md), [original script](../../reviews/horus_r19_m5_planned_n_2026-12-02.py), [stdout](../../reviews/horus_r19_m5_planned_n_2026-12-02.log), and [Claude follow-up review and run](../../reviews/CLAUDE_REV_R19_PLANNED_N_RESOLUTION_2026-12-02.md). Both runs are bounded Monte Carlo under the equal-law null; neither proves exact test size, calibration, or power.
