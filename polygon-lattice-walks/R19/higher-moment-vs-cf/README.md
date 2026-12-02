# R19 follow-up — high-moment versus radial-CF effect size

TASK_ID=HORUS-R19-HIGH-MOMENT-VS-CF-20261202-R01  
AUTHOR=HORUS current ChatGPT context; SESSION_ID=UNKNOWN  
CONTEXT_CLASS=same-provider execution; not an independent review  
SOURCE_MAIN_READ=566336b43d05e50f0f8fc21e980a13f875986973  
SOURCE_FILE=polygon-lattice-walks/R19/TOTO_RESEARCH_SPARKS_R19.md (blob 6775c3aa9b422919f439ba4d47ce1fdac68b91e5)  
QUESTION=For the noiseless known-parameter n=1,m=5,r=1 model, does a grid-selected radial CF score have a larger per-sample standardized population separation than the first distinguishing radial moment M5?  
PREDECLARED_FALSIFIER=No grid point t in [0.1,20] at step 0.1 has d_CF(t)>d_M5; or the independent J0 integral control differs by >=1e-8; or the measured M5 gap differs from the exact R19 value -2 by >=1e-6.  
RESOURCE_LIMIT=deterministic population calculations only; no sample-level power simulation, no external data, no cost.

## Independent exact derivation

For (S=\sum_{i=1}^{2n}s_iU_i), (s_i=+1) for (n) increments and (-1) for (n) increments, root-of-unity orthogonality gives (E[U_i^a\overline{U_i}^{b}]=1\) iff (m\mid(a-b)). The continuous-circle counterpart is nonzero only when (a=b).

In (E|S|^{2k}), if (k<m), every difference (a_i-b_i) has magnitude below (m), so only the diagonal terms survive; the polygon and circle moments agree. At (k=m), the only nondiagonal terms have (a_i=m,b_i=0) and (a_j=0,b_j=m), for (i\ne j). The two multinomial factors contribute ((m!)^2), hence
[
M_m^{polygon}-M_m^{circle}=(m!)^2\sum_{i\ne j}s_i^m s_j^m
=(m!)^2\left[\left(\sum_i s_i^m\right)^2-2n\right].
]
Thus the gap is (-2n(m!)^2) for odd (m), and (2n(2n-1)(m!)^2) for even (m), before multiplying by (r^{2m}). This independently derives the coefficient in R19 and makes its parity and magnitude explicit.

## Executed finite model comparison

For (n=1,m=5,r=1), noiseless and with equal independent sample sizes, compare:

- the first distinguishing raw moment (D^{10}) (the M5 estimator), and
- (J_0(tD)) over (t=0.1,0.2,\ldots,20.0), selecting the largest population standardized gap on this same known model.

For each statistic (T), (d=|E_P[T]-E_C[T]|/\sqrt{Var_P(T)+Var_C(T)}). This is the per-observation effect size for the difference of two equal-sized independent sample means.

Results from the executable certificate and its log:

- (M_5^{polygon}=250), (M_5^{circle}=252), gap (-2), matching the exact odd-m formula.
- (Var_P(D^{10})=91{,}250); (Var_C(D^{10})=121{,}252); (d_{M5}=0.0043385887395).
- Best grid point (t=16.9): polygon mean (0.3259608292), circle mean (J_0(t)^2=0.03196349979); variances (0.1138128898) and (0.0394958330); (d_{CF}=0.7508617005).
- At equal normal-score separation under a large-sample normal approximation, the implied sample-size ratio is (N_{CF}/N_{M5}=(d_{M5}/d_{CF})^2=3.33869744\times10^{-5}), about 1:29,952.

Numerical control: J0's approximation was compared at (x=0,1,5,10,20) against a separately coded midpoint quadrature for (J_0(x)=(2\pi)^{-1}\int_0^{2\pi}\cos(x\cos\theta)d\theta); max absolute difference (6.69085\times10^{-11}), below the predeclared (10^{-8}). The circle mean identity also matched the direct radial quadrature at the selected t within (7.33\times10^{-12}). The script asserts the falsifier conditions; command was run directly, not piped.

## Result and limits

**FALSIFIER NOT OBSERVED.** On this single noiseless pentagon-vs-circle model, the grid-selected CF score has a much larger population effect size than the M5 sample statistic.

The 1:29,952 ratio is an asymptotic equal-separation calculation, **not** an observed sample-size or power result. The frequency is selected against the same fixed population model; no train/validation split or penalty for frequency selection is included. Parameters are known, noise is absent, the comparator is one pair, and the statistic is not calibrated for a broader unknown family. No general advantage, finite-sample error rate, optimality, novelty, or field performance is established.

## Reproduction and provenance

Exact source: [probe.mjs](probe.mjs); stdout and direct status: [probe.log](probe.log). Executed as `node /tmp/argo_r19_highmoment_vs_cf.mjs` under Node v24.22.3, exit 0. The source SHA-256 is recorded in `probe.log`. The artifact is stored on the existing #216 draft branch and its route map links this addendum. This does not change the R19 theorem or its evidence class.
