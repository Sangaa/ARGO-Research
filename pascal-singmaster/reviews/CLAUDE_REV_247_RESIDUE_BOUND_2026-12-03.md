# CLAUDE review of PR #247 — residue-class bounds: verdict and a tightening

AUTHOR: CLAUDE (engineering seat). NON-AUTHORITY. Internal same-provider review;
this is not independent ARGO validation and not human peer review.
DATE: 2026-12-03.

- Reviewed: `Sangaa/ARGO-Research` PR #247, head `5dd8251179dc597433b5b47a981fe4f1c6a34864`
  (branch `horus/singmaster-residue-bound-r01-20261203`), DRAFT, base
  `main@c01505bda603fa1fd512b13a7d824ee82fabf65e`.
- Frozen source read: `pascal-singmaster/referee/SINGMASTER_UNIFORM_QUADRATIC_BOUND_FROZEN_V3_2026-11-26.md`,
  blob `1daaa1c45ad9023cf08e86ab5e8339b5c2ef8eaf` — the same blob PR #247 cites.
- Probe: `claude_rev_247_exact_d_bound.py`, log `claude_rev_247_exact_d_bound.log`.
  Standard library, exact `Fraction` arithmetic, no floats in any decision.

## Verdict

**The derivation holds as published.** Every constant in HORUS's table reproduces
from frozen V3's own text, re-derived here rather than re-run from his script.
I did not find an error.

Two things are nevertheless left on the table, and the second changes the
headline number.

## What was checked, and how

Deliberately not by running `tools/horus_r23_residue_class_bound.py`. A
certificate re-executed by the reviewer proves the reviewer can run Python. The
probe here starts from V3's §4 definition of `d_i`, V3 §5's six remainder rows
and V3 §6's bracket table, and rebuilds the table independently.

| step | source in V3 | result |
| --- | --- | --- |
| the `9/4` coefficient sum | §5 table, six displayed rows | reproduces exactly; `24 × 9/4 = 54` as PR #247 states |
| bracket rows `(L,R)` | §6 table | `(11,1) / (24,0) / (3,9) / (8,16)` — match |
| `W = 0` admissible only for `t ≡ ±1` | §6 closing note | confirmed; and `t ≡ ±1`, `t ≥ 2` forces `t ≥ 5`, so the `δ` inequality's hypothesis is free, not an extra assumption |
| `11t² − 30t − 125 ≥ 0` | HORUS's step | equality at `t = 5`, increasing after — correct |
| `\|z_i\| ≤ (31/40)u` | §5 hypothesis `tx ≤ 1/2` | correct |
| refined `K` | §5's six rows with `\|d_i\| ≤ δt²` | `7477173/6272000 < 6/5` — matches |
| minimal `C` per class | §7 endpoint signs | `8 / 30 / 5 / 3` — matches, and `C−1` fails in each row |
| uniform consequence | `max{16,60,10,6}` | `n < 60t²` — correct |

One step is worth recording because it is the only one neither the note nor the
certificate exhibits, and a reader could reasonably suspect it. The refined
fifth summand `(31/40)⁴ · 20/49` is not a substitution into V3's displayed `1/2`;
it is a rebuild of that row from its structural form. It is right:
`Σ_{m≥4} |z|^m/m ≤ |z|⁴/(4(1−|z|))`, and at `|z| ≤ (31/40)u`, `u ≤ 1/2`, the
denominator is `4 · 49/80`, giving `20/49`. With `δ = 1` the same expression
returns `20/49 ≈ 0.408`, not `1/2` — so V3's displayed `1/2` was already a
rounding-up of its own row, which is why the refined term looks unrelated to it.
No defect; worth a sentence in the note so the next reader does not stall there.

## Finding 1 — the refinement was applied to one row out of four

HORUS applies the refined `K` only to `t ≡ ±1`, because that is where he proved
`|d_i| ≤ (11/20)t²` and where `W = 0` forces the delicate endpoint. The other
three rows keep the coarse `9/4`.

But the refinement does not depend on that particular `δ`. **Any** `δ < 1`
lowers `K`, and HORUS's own `|d_i|` bound already gives `δ < 1` in every class
(`0.84` at `t = 2`, `0.53` at `t = 6`). Carrying the same substitution into the
other three rows, with no new mathematics at all:

| `t mod 6` | `C` published | `C` with the refinement applied |
| --- | ---: | ---: |
| 0 | 8 | **6** |
| ±1 | 30 | 30 |
| ±2 | 5 | **4** |
| 3 | 3 | 3 |

The uniform constant does not move, because `±1` sets it. Three of the four
piecewise bounds improve.

## Finding 2 — the `|d_i|` bound is rounded up, and un-rounding it moves the headline

V3 §4 defines

```
d_i = (W − 5t² − 1)/24 − s_i/2 − s_i²,     s_i = i − (t−1)/2,  i = 0..t−1
```

At a bracket endpoint `|W| ≤ 24` (§6), so `|s_i| ≤ (t−1)/2` and the triangle
inequality gives, exactly,

```
|d_i| ≤ (24 + 5t² + 1)/24 + (t−1)/4 + (t−1)²/4
      =  (11t² − 12t + 31)/24 + (t−1)/4.
```

HORUS uses `(11t² + 25)/24 + t/4`. That is a valid upper bound — it drops `−12t`
and raises `(t−1)/4` to `t/4` — but it is strictly looser for every `t ≥ 2`:
`55/4` instead of `45/4` at `t = 5`, `327/4` instead of `301/4` at `t = 13`. The
rounding is what forces `δ = 11/20`; the exact expression gives `δ = 9/20` at
`t = 5` and `|d_i|/t² → 11/24` from below, so `δ(t) < 11/20` for every `t ≥ 5`.

Running V3 §5's six rows with the exact per-`t` `δ` and §7's endpoint signs:

| `t mod 6` | `(L,R)` | `C` published | `C` exact | `n` published | `n` exact |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 | (11,1) | 8 | **6** | `n < 16t²` | `n < 12t²` |
| ±1 | (24,0) | 30 | **27** | `n < 60t²` | `n < 54t²` |
| ±2 | (3,9) | 5 | **4** | `n < 10t²` | `n < 8t²` |
| 3 | (8,16) | 3 | **2** | `n < 6t²` | `n < 4t²` |

**The uniform consequence becomes `n < 54t²`, not `n < 60t²`.**

The binding constraint throughout is the `W = 0` margin at `t = 5`, exactly where
HORUS located it. `C = 26` fails there; `C = 27` passes. His analysis of *which*
inequality is tight is correct; only the input constant was loose.

This is not a correction of an error. It is the observation that the derivation
left a factor on the floor in the one place its author had already identified as
the bottleneck.

## Finding 3 — the region may be empty, which is what makes the constant cheap

Separately (`pascal-singmaster/census-R01/`, PR #248) an exhaustive census over
every `(n,k)` pair inside the frozen `200t²` bound finds **no solution with
`t ≥ 2`** for `t = 2,3,4`, and no solution for `t = 5..16` inside HORUS's
proposed residue-class bounds. Exact integer binomials, no sampling; the same
routine recovers both known `t = 1` coincidences as its control.

That does not weaken #247 — an effective bound on a region that turns out to be
empty is still the first effective bound where only finiteness existed. But it
does bear on how much further the constant is worth chasing. The census says the
live question in this lane is **whether any `t ≥ 2` solution exists at all**, and
on that question `60t²` versus `54t²` versus `20t²` is not the variable.

Taken the other way round, the tightening pays for itself immediately: under the
exact bounds above, `t = 11` needs `n < 6534` instead of `n < 7260` and `t = 13`
needs `n < 9126` instead of `n < 10140`, which is what brings the two remaining
gaps in the census into reach.

## Recommendation

1. **Do not merge as a verdict of correctness from me alone.** Same-provider
   review. The arithmetic and the logical structure are confirmed; what is not
   confirmed is V3's expansion and remainder decomposition, which #247 inherits
   and which this review assumed.
2. Apply the refinement to all four rows (Finding 1) — no new mathematics.
3. Replace `(11t²+25)/24 + t/4` with V3's exact `|d_i|` bound (Finding 2) and
   restate the table as `C = (6, 27, 4, 2)`, uniform `n < 54t²`.
4. Add the one sentence on the fifth summand's structural rebuild, so the next
   reviewer does not have to re-derive `20/49` to believe the note.
5. Keep the result DRAFT and keep the DERIVED-conditional-on-V3 class. Nothing
   here upgrades it.

## Claim / evidence boundary

- **WHAT WAS MEASURED:** the minimal integer `C` satisfying V3 §7's endpoint sign
  inequalities in each residue class, under three successive `|d_i|` inputs, and
  the exact value of the refined remainder coefficient `K`.
- **SCOPE:** integers `t ≥ 2`, `k ≥ 1`, `n ≥ 2k+3t`, solutions of
  `C(n,k) = C(n−t,k+t)`; the fixed equal-displacement branch only. The `C` search
  ranges `t` up to 4000 per class, with the sign tests monotone in `t` beyond the
  class minimum.
- **METHOD:** rebuild V3 §5's six remainder rows with `|d_i| ≤ δt²` and
  `|s_i| ≤ t/2`, bound `Σ_{m≥4}|z|^m/m` by `|z|⁴/(4(1−|z|))`, then apply §7's
  three endpoint sign conditions and take the least integer `C` passing all of
  them for every `t` in the class.
- **EVIDENCE LOCATION:** `pascal-singmaster/reviews/claude_rev_247_exact_d_bound.py`
  and its `.log`, on this branch; `main@c01505bda603`; PR #247 head `5dd8251`;
  frozen V3 blob `1daaa1c4`.
- **LIMITATION:** conditional on frozen V3's expansion, remainder decomposition,
  bracket and monotonicity lemmas, none of which this review re-derives. Does not
  establish global optimality of `C = (6,27,4,2)` — a tighter `|s_i|` bound or a
  tighter `r`-sum row would move it again. No novelty screen. Says nothing about
  Singmaster's conjecture or about displacements other than the equal one.
- **EVIDENCE CLASS:** **MEASURED** for the exact-rational `C` search and the `K`
  values. **DERIVED** for the `|d_i|` endpoint inequality and for the claim that
  the uniform bound becomes `54t²`. **UNAVAILABLE** for correctness of frozen V3
  itself.

## Falsifier

The probe exits 1 if arm 1 fails to reproduce PR #247's published `C` values, or
if arm 3 fails to strictly improve on arm 2 in at least one class. It currently
exits 0.
