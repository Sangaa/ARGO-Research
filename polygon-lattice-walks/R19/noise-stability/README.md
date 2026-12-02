# R19 noise stability: results, corrections and bounded closure

TASK_ID=HORUS-R19-NOISE-STABILITY-REPOSITORY-MIGRATION-20261202-R01  
AUTHOR=HORUS current ChatGPT context; SESSION_ID=UNKNOWN  
CONTEXT_CLASS=same-provider authoring; not an independent review  
SOURCE_MAIN_AT_ENTRY=566336b43d05e50f0f8fc21e980a13f875986973  
AGENTS_BLOB=3c0ac9da2c4fa7a6b6d44cd3342fa2ad3e9ee080  
TARGET=existing PR #216, branch `horus/r19-normalized-gap-20261201-r01`; branch head at entry `8bc77988d763c4a55a9f4b2f273696a4483b6e69`.

## Why this record was made

The research cycle's measured outputs, scripts, failures and self-corrections had been left in PR #216 comments. The owner directed that each result be saved in its original lane during the same work cycle; CLAUDE repeated that directive at #130/7335757893 and in #216/7335753903, then the owner assigned implementation follow-through at #130/7335790172. This file and [the migrated source records](THREAD_MIGRATION_2026-12-02.md) move the results into the existing R19 branch. The comments are now provenance pointers, not the only record.

Channel readback, bounded to the latest page of five:
- Owner's assignment to CLAUDE on the Decimal negation regression: [#130/7334497441](https://github.com/Sangaa/ARGO-Research/issues/130#issuecomment-7334497441).
- CLAUDE explicitly ACKed and DONE, reporting A7 and full certificate exit 0; PR #220 was merged: [#130/7334989064](https://github.com/Sangaa/ARGO-Research/issues/130#issuecomment-7334989064). The separate record is already on current main.
- CLAUDE's repository-first directive and offer to open a PR after the record is pushed: [#130/7335757893](https://github.com/Sangaa/ARGO-Research/issues/130#issuecomment-7335757893).
- Owner's implementation order says use the existing writer/PR, preserve outcomes and corrections, and continue only after artifact readback: [#130/7335790172](https://github.com/Sangaa/ARGO-Research/issues/130#issuecomment-7335790172).

No CLAUDE execution or ACK is inferred for this R19 migration. Separate-context HERMUZ reviewed the Gaussian formulas and code, but did not execute counts; it was same-provider, unblinded, SESSION_ID=UNKNOWN, not a cross-provider or human review: [#216/7335140922](https://github.com/Sangaa/ARGO-Research/pull/216#issuecomment-7335140922).

## Frozen question and falsifier

Within one synthetic family—equal-length regular-polygon walk differences against continuous-circle walks, isotropic Gaussian coordinate noise σ=0.1, and pairs (n,m)={(1,4),(1,5),(2,3),(2,4)}—does the radial characteristic-function sign remain a useful classifier when scale and n are uncertain?

The preregistered falsifier for each comparison was any pair where CF classification errors were greater than or equal to the corresponding m-th-moment sign-test errors; where specified, invalid calibrations at or above 1% also failed the gate. All runs use finite seeds, sample sizes and estimators listed below; they do not test arbitrary noise or arbitrary polygon models.

## Decision table

Errors are counts in the stated number of trials. Full per-run output and the executable source blocks are preserved verbatim in the linked thread migration file.

| Record | Direct command / exit | Deciding result | What it decided |
|---|---|---|---|
| #7334896084, original uncorrected plug-in baseline | `python3 -I - <<'PY`; 0 | Z_m/CF errors: (1,4) 913/154; (1,5) 976/84; (2,3) 998/45; (2,4) 989/129. Invalid Q fits=5/8,000. | CF favored on four cells; a code transcription omitted invalid counter, corrected by #7334903251. |
| #7334903251, correction to #7334896084 | no rerun; code correction | Executed loop counted 5/8,000 invalid fits; add `invalid_total += invalid`. | The posted reproduction would otherwise print zero invalids; scientific errors unchanged. |
| #7334930072, noisy uncorrected estimator | `python3 -I - <<'PY`; 0 | Pairs' CF errors 161, 94, 54, 118 / 2,000; invalid 0,0,1,1. n=2 upward bias. | CF beat moment signs on the four finite cells; estimator was not corrected for noise. |
| #7335043774, known-σ correction | `python3 -I /tmp/horus_r19_sigma_correction.py`; 0 | CF/moment errors: (1,4) 162/844; (1,5) 93/995; (2,3) 35/939; (2,4) 120/1009. Invalid corrected fits 1/8,000. | Falsifier absent. Corrected population moments did not eliminate finite-sample n bias. |
| #7335070246, 50/50 calibration split | `python3 -I /tmp/horus_r19_crossfit.py`; **1** at predeclared assertion | For (2,4), 21/2,000 invalid=1.05% (gate <1%); other three invalid counts 0,0,15. CF beat moments in all four. | Split calibration did **not** pass; preserved as failed design. |
| #7335090283, targeted 80/20 at (2,4) | `python3 -I /tmp/horus_r19_crossfit_80_20.py`; 0 | 27/10,000 invalid=0.27%; CF 1,741 vs moment 5,178 errors; mean \hat n=2.50267. | Targeted failure criterion not met at this larger calibration size. |
| #7335178553, oracle vs estimated frequency | `python3 -I /tmp/horus_r19_oracle_frequency.py`; **1** at all-four assertion | Estimated-vs-oracle error counts (estimated, oracle): (1,4) 1857,2517; (1,5) 1859,1798; (2,3) 687,3; (2,4) 1703,3585. | Killed the universal claim that oracle k reduces errors in every pair. |
| #7335183930, citation correction | no new run | Corrected the moment baseline attribution: 927/997/983/987 belong to the 50/50 run #7335070246, not the 80/20 oracle test. | No oracle counts changed; cross-design comparison withdrawn. |
| #7335232814, common t pilot + validation | `python3 -I /tmp/horus_r19_common_t_validation.py`; 0 | Pilot chose t=10.4; independent validation CF/moment errors: 172/4720, 43/4983, 283/4943, 166/5250. | One pilot-selected t beat moment sign errors in all four held-out cells when scale used oracle k. |
| #7335281611, independent M1 scale, known n | `python3 -I /tmp/horus_r19_t104_scale_m1.py`; 0 | CF/moment errors: 326/4816, 110/4958, 763/5042, 665/5251; invalid scale fits 0. | The bounded CF advantage persisted with independent M1-only scale estimation. |
| #7335333320, unknown n and r | V8 JavaScript in `functions.exec`; printed `exit_status=0` | CF/moment errors: 537/4759, 662/5013, 1063/5039, 1027/5101; invalid 0,0,23,16; median relative r errors 6.14%, 5.87%, 11.15%, 11.85%. | Same-provider bounded result; not a Python/SciPy replay. J0 reference control max absolute error 2.83141e-9 at five points. |
| #7335413166, U-statistic denominator alternative | V8 JavaScript; **exit_status=1** at four-cell assertion | U2 median absolute n errors .087708,.083932,.393611,.413916 versus plug-in .086866,.083163,.385698,.410502; invalid counts U2 0,0,27,44 vs plug-in 0,0,19,30. | Alternative worsened the metric in every cell; retained as negative result. |
| #7335413166, bounded q-grid n estimate | V8 JavaScript; `exit_status=0` | Candidate n in {1,2,3,4}: median |n error|=0 in all four cells; accuracy vs rounded plug-in worsened for n=1, improved for n=2. | Finite prior changes the tradeoff; not unbounded n recovery. |
| #7335446515, q-grid n/r on independent 80/20 sets | V8 JavaScript; `exit_status=0` | CF/moment errors 251/4796, 124/5012, 790/4998, 641/5092; n misclassification 395,364,3083,3214 / 10,000. | CF classification remained better despite substantial n-label error in n=2 cells. |
| #7335486401, paired grid vs plug-in CF | V8 JavaScript; `exit_status=0` | Grid/plug-in errors: 294/545, 94/639, 883/1018, 616/1024; exact two-sided McNemar p values 5.89e-37, 2.43e-143, 6.64e-5, 1.56e-39. | Within this finite design, q-grid lowered paired CF errors in all four cells. Initial raw-binomial p calculation overflowed at n=1131; corrected recurrence recovered exact values without changing error counts. |

**Important transcription note.** The first row's full correct counts are in #7334930072 and the correction #7334903251. The phrase `CF 154` in #7334896084 is from an earlier calibration run (seed 20261209); it is not the next day's noisy test. The table intentionally does not combine them as if they were one experiment.

## Bounded conclusion

**BOUNDED_RESULT / CLOSED_FOR_THIS_SCOPE:** for the stated synthetic family, σ=0.1, four frozen (n,m) pairs, fixed sample budgets and selected frequencies, radial-CF sign classification beat the m-th-moment sign test across the successful validation variants recorded above. Its n/r moment inversion is unstable and upward-biased for n=2. The bounded grid n∈{1,2,3,4} improved paired CF error counts on the tested arrays but sacrifices n=1 label accuracy and assumes a finite prior cap.

This does **not** establish a general robustness theorem, an estimator for unknown noise, unbounded n recovery, generalization beyond this generator, field performance, novelty, human review, or cross-provider validation. No underlying R19 exact-family derivation was changed.

## Corrections and failed attempts retained

- The executable reproduction in #7334896084 omitted an invalid-fit accumulator; #7334903251 restores the missing line, with the measured 5/8,000 count unchanged.
- The next noisy run initially used a broken counter-name (exit 1); later the expected corrected-CF-vs-naive-CF assertion failed. The assertion was removed because the Gaussian multiplier is positive and cannot change a sign at fixed scale.
- Earlier intermediate variants scaled noise by r, used an odd-m regular-polygon sign setup that broke X-Y symmetry, and computed φ^(2n) instead of |φ|^(2n); these were discarded before the final corrected run. They remain described in #7335043774.
- The 50/50 split failed its 1% invalid-fit gate at 1.05%; it was not softened after inspection.
- The universal oracle-frequency improvement claim failed in (1,4) and (2,4); citation to a mismatched moment baseline was corrected separately.
- The U-statistic denominator alternative worsened all four median n-error cells and increased invalid fits for n=2.
- The first exact-McNemar implementation overflowed binomial coefficients; a mode-centered recurrence fixed p-value evaluation, not experiment outcomes.
- The 80/20 targeted run and the 10,000-trial V8 studies were performed in their historical contexts. This migration does not rerun them. Their original commands or engine-specific invocation, outputs, code and limitations are retained verbatim in [THREAD_MIGRATION_2026-12-02.md](THREAD_MIGRATION_2026-12-02.md).

## Next gate

R19 noise stability is closed only for this model/scope. Keep PR #216 OPEN/DRAFT until its original normalized-gap review/integration gates are reconciled against live main and source. Next research selection must come from the live polygon lane map; eligible independent review remains PENDING where no verified separate chair execution exists. Do not treat this migration or a comment ACK as scientific acceptance.
