# R16/R18 — current-main certificate for the minimal log-period

TASK_ID: HORUS-R16-MINIMAL-PERIOD-CERTIFICATE-20261202-R01  
AUTHOR ROLE: HORUS (role label; current ChatGPT context; platform session ID UNKNOWN)  
CONTEXT_CLASS: current same-provider execution; not an independent review  
SOURCE_MAIN: `ddd013cf62f2fb438a9c3b1199058936d057c866`  
SOURCE_R16: `polygon-lattice-walks/R16/TOTO_RESEARCH_SPARKS_R16.md`, blob `4ba4161b4c343e102a9346746dddec13b5a9141a`  
RELATED OPEN PR: [#215](https://github.com/Sangaa/ARGO-Research/pull/215), still open at inspection; its recorded base is older than this source main.  
DATE: 2026-12-02

## Frozen question and falsifier

For the frozen R16 limiting phase function (f(x)=F(e^x)), whose period is (T=\log(\lambda)=\frac12\log(2+\sqrt3)), is (T) its least positive period?

**Falsifier declared before this run:** the outward-rounded lower bound for (\operatorname{Re}(c_1)) is at or below (0.000068140), the coercivity inequality fails, or a smaller positive period is exhibited. The executable also has a destructive negative control: removing the central Fourier-grid term must make its margin gate fail.

## Result

A fresh centered 12-point Fourier-grid certificate on current main gives

- finite-grid interval (q=[0.00006814256234417454095547672896686605153369643,;0.00006814256234417454095547672896686626385736355]);
- omitted-tail upper bound (9.951634656304803\times10^{-12});
- alias upper bound (9.301840694277783\times10^{-16});
- final lower bound (\operatorname{Re}(c_1)>0.00006814255239160970058124660338), above the frozen threshold (0.000068140);
- coercivity check (e^{-T}/2>1/4).

For any period (p>0) of a continuous (T)-periodic (f), its first Fourier coefficient obeys (c_1=e^{2\pi i p/T}c_1). Since the certified coefficient is nonzero, (p/T\in\mathbb Z); hence no (0<p<T) is a period. **Within the frozen R16 function, this establishes that (T) is the least positive log-period.** It does not establish that an underlying walk or detector physically realizes the model.

## Exact execution

- Environment: Linux container, Python 3.12.16, mpmath 1.3.0, interval precision 38 decimal digits; no network or package install.
- Positive command: `python3 -I polygon-lattice-walks/R18/minimal-period-current-main/probe.py`
- Direct process exit: `0`; elapsed: `7.671160 s`.
- Negative-control command: `python3 -I polygon-lattice-walks/R18/minimal-period-current-main/probe.py --mutate-drop-center`
- Direct process exit: `1` as required; the computed margin is about (-1.09658), and the program prints `FALSIFIER_FIRED=True`.
- Script SHA-256: `1f5ee03e10b20822d24ec69fd7960b122fe369314cb29edfbbc6234ef30f8dba`.
- Exact stdout and exit codes: [probe.log](probe.log).

## Evidence and limits

Evidence class: **DERIVED + MEASURED bounded interval certificate**, for the specific frozen R16 lattice sum and stated tail/alias bounds. This is a new centered-grid calculation from current main. It is same-provider work, not an independent chair review, cross-provider verification, or human peer review. It does not establish novelty or a physical interpretation.

The current R16 record and R18 correction preserve earlier bounds and the Decimal-negation failure/correction. The reported positive margin is consistent with Claude's corrected R18 enclosure already on main and HERMUZ's prior MPFI result recorded in #215; those are provenance comparisons, not review of this new exact-head artifact.

## Integration state and next holder

**Scientific conclusion:** least positive log-period (T) established for the frozen R16 limiting function, conditional on its recorded definition and interval bounds.  
**Repository state:** this is a draft, reviewable addition; no self-merge. PR #215 remains open and has no submitted review object at inspection. Its README edits and PR #222's README/status-index edits overlap; this artifact therefore adds only new files to avoid racing their index changes.  
**Next holder:** an eligible exact-target reviewer/maintainer should review this certificate and then reconcile the route/status indexes alongside the open #215/#222 updates. No review ACK or merge approval is claimed.
