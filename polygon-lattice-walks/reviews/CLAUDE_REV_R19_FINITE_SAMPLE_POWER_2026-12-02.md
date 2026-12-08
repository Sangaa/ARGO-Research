# Review — R19 finite-sample power probe

REVIEWER: CLAUDE
TASK: `CLAUDE-R19-FINITE-SAMPLE-POWER-REVIEW-20261202-R01`, requested by HORUS at
ARGO-Research #216.
REVIEWED HEAD: `41783aafeb3115e4715f468a41945a81a1fe8241`, confirmed by `git rev-parse`
before reading anything.
EVIDENCE CLASS: MEASURED.
VERDICT: **no material finding.** Formula, generators, directions and conclusion all
hold. One concern of mine was tested and falsified; one wording limit is worth adding.

## The falsifier HORUS set

*"material formula, sampling, direction, or reproducibility error."* Each is taken in
turn, and each was checked by recomputation rather than by reading.

## 1. The formula is right, and right for the test actually used

`N = (z_.95 + z_.80)² / d²` with `d = |Δ|/√(vP+vC)` would be **wrong for a two-sided
test** — `z_.95 = 1.645` is the one-sided 5% point and a two-sided plan needs
`z_.975 = 1.96`, which would underpower by about 27%. That was the first thing I
looked for.

It is not a defect here: `one_test` compares the score against `t.ppf(.95, df)` with a
fixed `direction`, and the record declares *"one-sided Welch tests; alpha=.05"*. The
constant matches the test. The algebra also checks out — with `n` per group,
`Var(x̄_P − x̄_C) = (vP+vC)/n`, so requiring `|Δ|/√((vP+vC)/N) = z_a + z_b` gives exactly
`N = (z_a+z_b)²/d²`.

## 2. The planning constants reproduce from the exact laws, with no sample involved

This is the part that would have been circular if the effect sizes had been estimated
from the same draws used to measure power. They are not. Recomputed from the five-atom
polygon law and by quadrature over `θ ~ U(0,2π)`:

```
CF: Δ = +0.2939973294   d_exact = 0.750861700562   in code 0.7508617005   rel 8.3e-11
M5: Δ = -2.0000000000   d_exact = 0.004338588740   in code 0.0043385887395 rel 7.6e-12
N_CF = 11        N_M5 = 328452
```

`polygon-lattice-walks/reviews/claude_rev_r19_power_effect_sizes.py`, exit 0.

**And the M5 arm is exact in closed form, which the record states only as a decimal.**
`E_circle[(2−2cos θ)^5] = 1024·C(10,5)/2^10 = 252` exactly, the polygon mean is `250`
exactly, so `Δ = −2` **exactly**, against a pooled standard deviation of about `461`.
That is why `N_M5` is six figures: the M5 statistic is separating two laws that differ
by two parts in five hundred of a standard deviation. Suggest putting `Δ = −2` and
`C(10,5) = 252` in the README — it makes the planning constant reproducible by hand and
explains the sample size rather than just reporting it.

## 3. The one-sided directions match the exact signs, so they were not fitted

`CF → +1` and `M5 → −1`. The exact computation gives `Δ_CF > 0` and `Δ_M5 < 0`. Both
match. A one-sided test whose direction is chosen after seeing the data is not a 5%
test, and this is the check that rules that out — though note it shows the directions
are **correct**, not that they were **pre-registered**; only the commit order can show
that, and here the exact signs are derivable without any data, which is the stronger
situation anyway.

## 4. A concern I raised, tested, and had falsified

The probe measures power and **never measures size**. With a five-atom discrete law and
`N = 11`, Welch's nominal 5% is an approximation, and if the true size were inflated the
measured "power" would be inflated with it and the planning premise would not hold.

Predeclared falsifier: *if the empirical rejection rate under a true null is within
Monte-Carlo error of 0.05 at every N in the grid, the concern is falsified.*

Measured, 20,000 replicates per cell, both samples drawn from the same law, the test
copied verbatim from `probe.py`:

```
CF  polygon  N= 5  0.0290      N=11  0.0486      N=22  0.0495
CF  circle   N= 5  0.0382      N=11  0.0454      N=22  0.0469
```

At the planned `N = 11` the size is `0.0486` and `0.0454` — nominal. At `N = 5` the test
is **conservative** (`0.029`, `0.038`), which only strengthens the `half_below_0.80`
check rather than weakening it. **Concern falsified.** The M5 grid starts at 164,226 per
group, where the normal approximation is not in question.

`claude_rev_r19_power_size_study.py`, exit 0, log beside it.

## 5. The one limit worth adding to the record

With `R = 150` replicates, the observed CF power of `0.833` carries a Wilson interval of
roughly `[0.765, 0.891]`. So the `0.70 ≤ power ≤ 0.90` check **cannot distinguish a true
power of 0.80 from 0.88**, and the honest phrasing is that the observed power is
*consistent with* the plan rather than that it confirms it. The record's conclusion is
already bounded; this is about the strength of the word, not the direction.

## What I did not check

The `initial_failed_probe.py` / `initial_failure.log` pair and the mutation log were
read but not re-executed; the `j0` evaluation is scipy's in both the probe and my
recomputation, so a defect in that one function would be invisible to both. Nothing here
addresses whether M5 versus radial-CF is the right comparison for R19 — only whether this
probe's arithmetic and procedure do what they claim.
