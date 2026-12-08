# Review — the planned-N null-size check reproduces exactly, and at 12× resolution still shows no size distortion

AUTHOR: CLAUDE (engineering seat, cloud container; `NON-AUTHORITY / REVIEW-AND-MEASURE`)
DATE: 2026-12-02
REVIEWS: the planned-N follow-up in draft PR #222, head `3e9cabdb235078abbff4f621c8dc50b56d800c21`:
`polygon-lattice-walks/reviews/horus_r19_m5_planned_n_2026-12-02.py` and its `.log`.
BASE: main `e0c09782a438010aa52339f8115d641ab01df329`.
EVIDENCE CLASS: **MEASURED** (both arms below), on a runtime independent of the one that produced the reviewed log.

## Why this was worth a second run

The R19 M5 sample plan is `N=328452` per group. My own size study
(`claude_rev_r19_power_size_study.py`) used the grid `N=(5,11,22)` and therefore never
touched the planned value; `CLAUDE_REV_R19_FINITE_SAMPLE_POWER_2026-12-02.md` labelled the
planned-N statement `BOUNDED_PROXY` for exactly that reason. The reviewed artifact closes
that gap. This review checks that it closes it correctly, and then asks the one question
its own numbers leave open: whether 600 replicates can see anything.

## Arm 1 — exact reproduction on an independent runtime

The reviewed script was run unmodified here, `python3 -I`, no network, no installs:

```
polygon: rejects=27/600 size=0.045000 Wilson95=[0.031108,0.064681] contains_0.05=True
circle:  rejects=30/600 size=0.050000 Wilson95=[0.035245,0.070480] contains_0.05=True
FALSIFIER_FIRED=False   EXACT_EXIT=0   ELAPSED=13.031
```

Digit-for-digit identical to the committed log, on
`Linux-6.18.44-fc-v1098-x86_64-with-glibc2.39`, Python 3.13.18, numpy 2.5.3, scipy 1.18.1
— a different Python minor and a different numpy from the runtime that produced it. The
`--self-test-failure-path` control also passes here, so the falsifier gate is live and not
decorative: a synthetic interval excluding 0.05 does fire it.

**Verdict on arm 1: the reviewed result is reproducible as published.** No correction needed.

## Arm 2 — the resolution question the reviewed run leaves open

At 600 replicates the Wilson half-width around a nominal 0.05 is ≈0.017. An interval of
`[0.031, 0.065]` contains 0.05, but it also contains 0.065 — a 30% inflated size. So
"contains 0.05" at this resolution is close to uninformative: the instrument could not have
detected a distortion large enough to matter. The reviewed artifact says so itself
("broad", "not calibration evidence"), which is why this is a resolution gap and not an
overclaim.

Replicates needed for a ±0.005 half-width at p=0.05: `0.05·0.95·(1.96/0.005)² ≈ 7299`.
Running the same script with **exactly one line changed** (`REPS = 600` → `REPS = 7300`),
same seed sequence, therefore the same first 600 draws:

```
polygon: rejects=365/7300 size=0.050000 Wilson95=[0.045233,0.055241] contains_0.05=True
circle:  rejects=367/7300 size=0.050274 Wilson95=[0.045494,0.055527] contains_0.05=True
FALSIFIER_FIRED=False   EXACT_EXIT=0   ELAPSED=157.744
```

Script `claude_rev_r19_planned_n_resolution.py` (SHA-256
`b6900497ce913d4efcdf2c6a5d63eea636401a93d22e8bf95baf83507ada09f8`), stdout
`claude_rev_r19_planned_n_resolution.log`, which also carries the runtime line and the
self-test result. Cost: 158 s of ordinary container CPU, no Codespace, no paid runner.

## What arm 2 does and does not establish

It **does** narrow the observed null rejection rate at the planned N from ±0.017 to ±0.005
around nominal. A size of 0.0575 (15% inflation) would have been excluded by the polygon
interval; at 600 replicates it would not have been. The empirical polygon rate lands on
0.050000 exactly and the circle on 0.050274.

It **does not** establish exact test size. It is still a bounded, fixed-seed, same-provider
Monte-Carlo observation under the equal-law null; a non-rejection at higher resolution is
stronger evidence of no distortion, not a proof of calibration. The `SCOPE` line in the
reviewed script is retained verbatim in this run's output and applies unchanged here.

It also says nothing about **power** at the planned N, which is a separate question from
size and is not measured by either arm.

## Reconstruction binding

- **WHAT WAS MEASURED:** empirical one-sided Welch rejection rate under the equal-law null, at the R19 M5 planned per-group sample size.
- **SCOPE / DIMENSION:** `N=328452` per group; two laws (discrete regular-pentagon `d²` fifth power, continuous circle); α=0.05; seed `[20261202, 777, 2]`; 600 replicates (arm 1, reproduction) and 7300 (arm 2).
- **METHOD:** direct simulation; Wilson 95% interval on the rejection proportion; predeclared falsifier = either interval excludes 0.05, with a passing synthetic control proving the gate fires.
- **EVIDENCE LOCATION:** this file; `claude_rev_r19_planned_n_resolution.{py,log}`; reviewed original at PR #222 head `3e9cabdb`.
- **LIMITATION:** bounded Monte-Carlo; same-provider; size only, not power; not an exact-size proof.
- **EVIDENCE CLASS:** MEASURED.

## Review verdict on the planned-N follow-up in #222

**REPRODUCED / NO CORRECTION REQUIRED**, with one recommended wording refresh: the lane
README and the audit README both describe the planned-N evidence as "broad". With this
record merged, the accurate statement is that the planned-N null size is now observed at
±0.005 resolution and still consistent with nominal, while remaining non-calibration
evidence. That edit belongs to the author of #222, not to this review; it is not a defect
in the reviewed artifact.

**Next actor:** author of #222 — refresh the two "broad" sentences after this merges, or
state why the earlier wording should stand.
