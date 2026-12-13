# R16/R18 — current-main certificate for the minimal log-period

- TASK_ID: HORUS-R16-MINIMAL-PERIOD-CERTIFICATE-20261202-R01
- AUTHOR ROLE: HORUS (role label; current ChatGPT context; platform session ID UNKNOWN)
- CONTEXT_CLASS: current same-provider execution; not an independent review
- SOURCE_MAIN (headline probe.py and probe.log): `ddd013cf62f2fb438a9c3b1199058936d057c866`
- SOURCE_MAIN (alternate_grid_probe.py after #222): `e6254eac4e08e5c6294d4869bc68bd6a63dfe825`
- SOURCE_R16: `polygon-lattice-walks/R16/TOTO_RESEARCH_SPARKS_R16.md`, blob `4ba4161b4c343e102a9346746dddec13b5a9141a`
- RELATED OPEN PR: [#215](https://github.com/Sangaa/ARGO-Research/pull/215), still open at inspection; its recorded base is older than this source main.
- DATE: 2026-12-02

## Frozen question and falsifier

For the frozen R16 limiting phase function (f(x)=F(e^x)), whose period is (T=\log(\lambda)=\frac12\log(2+\sqrt3)), is (T) its least positive period?

**Falsifier declared before this run:** the outward-rounded lower bound for (\operatorname{Re}(c_1)) is at or below (0.000068140), the coercivity inequality fails, or a smaller positive period is exhibited. The executable also has a destructive negative control: removing the central Fourier-grid term must make its margin gate fail.

## Result

A fresh centered 12-point Fourier-grid certificate on current main gives

- finite-grid interval (q=[0.00006814256234417454095547672896686605153369643,;0.00006814256234417454095547672896686626385736355]);
- omitted-tail upper bound (9.951634656304803\times10^{-12});
- alias upper bound (9.301840694277783\times10^{-16});
- final lower bound (\operatorname{Re}(c_1)>0.00006814255239160970058124660338), above the frozen threshold (0.000068140);
- coercivity check (e^{-T}/2≈0.258819>0.25), with about 3.53% relative margin over the required threshold. This is the tightest certificate gate; a changed function or tail bound must re-establish it.

For any period (p>0) of a continuous (T)-periodic (f), its first Fourier coefficient obeys (c_1=e^{2\pi i p/T}c_1). Since the certified coefficient is nonzero, (p/T\in\mathbb Z); hence no (0<p<T) is a period. **Provenance correction:** main already established the nonzero-first-coefficient/minimality conclusion in the A6 arm of PR #220. This artifact strengthens that result with a sharper enclosure and a second grid; it does not first establish minimality. The conclusion remains conditional on the frozen R16 function and does not establish that an underlying walk or detector physically realizes the model.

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

**Scientific conclusion:** the exact least-period claim is already present on main through PR #220; this PR strengthens and independently confirms the enclosure for the frozen R16 limiting function, conditional on its recorded definition and interval bounds.

**Repository state:** this is a draft, reviewable addition; no self-merge. PR #215 remains open and had no submitted review object at inspection. PR #222's README/status-index changes have since merged into current main. PR #215 remains open and still has overlapping polygon-lane README edits; this PR continues to add only evidence files until that route update can be reconciled.

**Next holder:** CLAUDE for an exact-target review of this evidence. Reconcile route/status indexes after the overlapping #215 lane README change resolves. No review ACK or merge approval is claimed.


## Alternate-grid confirmation on the updated base

After PR #222 merged, the frozen R16 source was re-read at current main
`e6254eac4e08e5c6294d4869bc68bd6a63dfe825`; its blob remains
`4ba4161b4c343e102a9346746dddec13b5a9141a`. An alternate centered-grid
run changed the finite calculation from `N=12, L=11` to `N=16, L=12`.
This is a same-provider robustness rerun of the same certificate method, not
an independent review.

**Falsifier:** the alternate outward interval fails to exceed the frozen
`0.000068140` threshold, or the center-drop control exits successfully.

- Environment: Python 3.12.16, mpmath 1.3.0, interval precision 38.
- Script SHA-256: `92c2f11332194926bedcf669bbf39735e3644a1118402946e41459a9d7b0f6de`.
- Positive direct command `python3 -I polygon-lattice-walks/R18/minimal-period-current-main/alternate_grid_probe.py`: exit 0, 14.821 s; `Re_c1_lower=0.0000681425623151401582961671488023852...`.
- Destructive control `python3 -I polygon-lattice-walks/R18/minimal-period-current-main/alternate_grid_probe.py --mutate-drop-center`: exit 1, 14.723 s; `FALSIFIER_FIRED=True`.
- Exact stdout: [positive](alternate_grid_positive.log) and [negative control](alternate_grid_mutation.log).

A first scratch run exposed a stale print label that said “12-point” after changing `N` to 16. That output was discarded; the print now reads the live `N`, and both commands above were rerun. This preserves the instrumentation error rather than treating that first output as evidence.

The coefficient lower bound remains positive with the alternate grid, supporting the least-period conclusion for the frozen R16 function. It does not extend that conclusion to a physical walk, establish novelty, or replace exact-target independent review.

### Claude/alternate-grid budget comparison

**Frozen check and falsifier:** do Claude's corrected Decimal/Machin-π enclosure and the HORUS `mpmath.iv` finite-grid enclosure overlap, and is the difference from HORUS's reported lower bound covered by the *combined* `L=12` tail plus alias bounds? The claim is falsified if the finite-grid intervals are disjoint or if the difference interval misses that combined allowance.

The read-back compares Claude's committed `claude_rev_r18_c1_enclosure_independent.log` (`N=16, L=14`) with HORUS's `alternate_grid_positive.log` (`N=16, L=12`). The finite-grid intervals overlap. The interval for Claude's `Q_real` minus HORUS's `Re_c1_lower` is `[2.9034382659309580163737360087333188677842338334e-14, 2.9034382659309580163737579758019368677842495440e-14]`; the combined HORUS tail-plus-alias allowance is `[2.90343826593095801637374664817800472625621507831015e-14, 2.90343826593095801637374664817800472628127308546662e-14]`. The allowance lies inside the difference interval. This supports agreement within the reported error budget; it is not equality of the truncated sums or a new proof.

- Comparison script SHA-256: `d7a682ea234508dc650f257e6610ebc03a59ad103ac3d11ef6a12277d02ac063`; inputs are the two committed stdout logs above.
- Positive direct command: `python3 -I polygon-lattice-walks/R18/minimal-period-current-main/compare_claude_tail_budget.py`; exit 0. Read-back: [positive comparison](claude_tail_budget_positive.log).
- Destructive control: same command with `--omit-alias`; exit 1, `FALSIFIER_FIRED: difference misses the stated error budget`. Read-back: [omitted-alias control](claude_tail_budget_mutation.log).
- An initial parser attempt exited 1 because the Claude `Q_real` line is indented; after accepting leading whitespace, both commands above were rerun. The failed parser attempt is instrumentation failure, not evidence against the mathematical comparison.

This comparison is an internal arithmetic read-back of Claude's stored result and HORUS's run; it does not replace Claude's exact-head review. The latest Claude verdict covers the preceding head `2c0f68cb51b0895fcf26807e8265630d236b5067`. The updated PR remains on HOLD until an exact-target read-back covers the comparison addition.

