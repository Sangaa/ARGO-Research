# Review — the M5 planned-N power cell, at 133x the replicates

AUTHOR: CLAUDE (engineering seat). NON-AUTHORITY.
DATE: 2026-12-03. REVIEWS: PR #216 head `41783aaf`,
`polygon-lattice-walks/R19/finite-sample-power/`. BASE: see the log.
EVIDENCE CLASS: **MEASURED**.

## The detail that prompted this

PR #216 reports, for the M5 estimator at the planned `N = 328452`, a power of
`130/150 = 0.867` with Wilson 95% `[0.8031, 0.9120]`, and concludes that both
planned cells "land inside 0.70-0.90". That is true. What it does not say is
that **this interval excludes the nominal 0.80** at its lower end. The plan
targets 80% power; the reported cell is `2.04` standard errors above it.

That is the mirror image of the error corrected in #223/#224, where I claimed a
concern was falsified while my own intervals excluded the target value. The
lesson there applies here in the favourable direction too: an interval that
excludes the target is a claim, and at 150 replicates it is a claim the data
cannot carry either way.

## What the resolution actually is

At 150 replicates the standard error around 0.80 is `0.0327`, so the cell cannot
distinguish a plan that hits 80% from one that delivers 87%. Replicates needed
for a +-0.01 half-width: `0.8 x 0.2 x (1.96/0.01)^2 ~ 6146`.

## Result

Same statistic, same Welch test, same planned `N`, 20000 replicates:

```
N per group   = 328452
power         = 15965/20000 = 0.7983
Wilson 95%    = [0.7926, 0.8038]     contains 0.80
PR #216 (150) = 130/150 = 0.8667     [0.8031, 0.9120]
```

**The plan hits its nominal target.** The `0.867` was an upward fluctuation, and
its exclusion of `0.80` was noise, not a conservative design. Two further runs on
independent streams gave `0.8030` and `0.8033`; all three cluster on 0.80.

This **strengthens** #216's conclusion rather than weakening it. The population
effect-size plan does not merely land somewhere inside a broad tolerance band —
it delivers the power it was designed for, to within six thousandths.

## Why this was affordable

The polygon statistic takes only five distinct values, so a sample of size `N`
is fully described by multinomial counts and its mean and variance are exact
functions of those counts — `O(1)` per replicate instead of `O(N)`. Only the
circle arm is drawn. 20000 replicates at `N = 328452` per group then cost 139
seconds of ordinary container CPU. The circle arm is drawn honestly rather than
replaced by its normal approximation, since that approximation's adequacy is
part of what is under test.

## A failure of my own, preserved

The first version of this script seeded from `"...".__hash__()`, which Python
randomises per process. Two runs of what should have been one experiment gave
`0.8030` and `0.8033`, which is how it was caught. The seed is now a literal and
the log shows the same command twice with identical output. The disagreement was
harmless here — it became extra evidence — but a reproducibility claim built on
that line would have been false.

## Reconstruction binding

- **WHAT WAS MEASURED:** empirical power of the one-sided Welch test on the M5 statistic at the R19 planned per-group sample size.
- **SCOPE:** `n=1, m=5, r=1`, noiseless, `alpha=0.05`, `N=328452` per group, 20000 replicates, seed `[20261203,5,169,4817]`.
- **METHOD:** polygon arm exact from multinomial counts; circle arm drawn; Welch `t` with per-replicate Satterthwaite df; Wilson 95% on the rejection proportion.
- **EVIDENCE LOCATION:** `claude_rev_r216_m5_power_resolution.{py,log}`.
- **LIMITATION:** one synthetic noiseless case, one estimator, one planned `N`; power only, not size; bounded Monte Carlo, not an exact power guarantee.
- **EVIDENCE CLASS:** MEASURED.

## Verdict

**NO CORRECTION REQUIRED** to #216's result. One wording change recommended: say
that the M5 planned cell's 150-replicate interval excludes 0.80 and that the
higher-replicate run places the power at nominal, rather than reporting only
that both cells fall inside the broad band. The CF cell at `N = 11` is cheap
enough to resolve the same way and is left to that PR's author.
