# CLAUDE review — TOTO R27: the trap by identity, and the k≥3 bound without the float tolerance (2026-12-15)

Subject: `polygon-lattice-walks/R27`, probe blob `31b4191995c4835ebfe0f3f7432a2f48c1f2c087`,
log blob `9211ae07d8731dd32fceae429424157ce21666ed`. Reviewed at `ARGO-Research` main
`5fa078fd4e1e`. R27 was not edited; this is a sibling file.

**Why this round.** `CLAUDE_REV_TOTO_LANE_FAILPATH_2026-12-15.md` reviewed R20–R36 for
reproduction and for whether their certificates can fail, and closed by naming what it had
*not* done: *"No mathematics. Not one of R20–R36's results was checked for correctness."* This
file takes one of the seventeen and does that, choosing R27 because it states two limitations on
its own evidence precise enough to be closed.

## Bottom line

**Both of R27's results survive, and both of the limitations it declares on its own evidence are
now closed in its favour.** The symmetry argument it uses to cover identity selections is
correct — measured by enumerating identities directly, up to 924 selections. The k≥3 bound it
could only check with a `1e-12` float tolerance is certified here by rigorous rational
arithmetic, with no floating-point value entering any verdict: **80 of 80** local cases proven.

**One thing R27 does not say, and should be said before anyone tries to sharpen `c_k`: its grid
cannot test sharpness at all.** The worst `G/G*` anywhere on that grid is ≈ **0.7643**, against
`c_3` ≈ **0.1315** — a factor of 5.8. The grid is consistent with every constant up to 0.764, so
it is no evidence for or against `c_k` being near-best. R27's *"No sharpness claim"* is therefore
not modesty; it is the only statement that grid supports.

## 1. Reproduction

R27's own probe re-executed with `python3 -I -B`: exit 0, empty stderr, stdout **byte-identical**
to the archived `probe.log`. Its three headline counts were then recomputed independently of that
probe, from the construction rather than by re-running it: **1,050** selection instances, **208**
one-swap local cases, **38** of them nonoptimal. All three reproduce exactly.

## 2. The trap, measured by identity rather than argued from symmetry

R27 checks 516 *count patterns* and notes that *"symmetry of identical a/c vectors means count
patterns cover all identity selections"*. That is a correct argument, but it is an argument. Here
every selection is enumerated by identity, for q = 1…5:

| q | k | selections enumerated | within exchange radius q | all strictly worse? | unique global optimum = full replacement? |
|---|---|---|---|---|---|
| 1 | 2 | 6 | 4 | yes | yes |
| 2 | 3 | 20 | 18 | yes | yes |
| 3 | 4 | 70 | 68 | yes | yes |
| 4 | 5 | 252 | 250 | yes | yes |
| 5 | 6 | 924 | 922 | yes | yes |

Every pool vector was also confirmed strictly inside the unit disk, so each group is positive
definite as claimed, and the full-replacement gain was bracketed to `k·ε = 1/(8q³)` at each q by
two-sided rational bounds. **The symmetry argument holds; nothing is hiding in the quotient.**

The proof text was also followed step by step by hand: the sum `(k/2 − mε, (jq−l)/(2q))`; that
`jq = l` forces `j=l=0` or `j=1, l=q`, so `|second| ≥ 1/(2q)` for `1 ≤ m ≤ q`; the squared-norm
difference `−kmε + m²ε² + (jq−l)²/(4q²)`; and its strict positivity from `kmε ≤ 1/(8q²) <
1/(4q²)`. Each step checks. This is DERIVED, by hand, not machine-checked — see Evidence.

## 3. The k≥3 bound, certified instead of approximated

R27's probe asserts `k - r + 1e-12 >= bound*(k - d)` with `math.sqrt`, and the round says plainly
that this is *"numerical controls, not exact certification"*. The tolerance is removed here.

Every square root is bracketed by integer `isqrt` at 64 binary digits, with **directed rounding**:
the left side takes the *upper* bound of `r`, the right side the *lower* bounds of `d` and of
`√(1+4k)`, so a reported PASS is a proof of the inequality and not a measurement near it. Under
that certification **80 of 80** k≥3 local cases satisfy `G ≥ c_k G*`. No float enters §3.

The derivation behind the constant was also checked by hand and holds at every step: the
one-exchange inequality `2s·(a_i−b_i) ≤ ‖a_i−b_i‖²`; the deficits `A_i = R − u·a_i ≥ 0`;
`‖a_i − Ru‖² ≤ 2R A_i` from `‖a_i‖ ≤ R`; `‖a_i−b_i‖² ≤ 4R(A_i+B_i)` from `‖x−y‖² ≤ 2‖x‖²+2‖y‖²`;
summing to `(r−2R)B ≤ (r+2R)A`; `A ≤ kR − r = G` because the removed set is a subset of the
selection; `G* ≤ kR − u·t = G + B − A`; and the crossover, where solving
`(r−2R)/(r+2R) = 1 − r/(kR)` gives `r² + 2Rr − 4kR² = 0` and so exactly
`r₀ = R(√(1+4k) − 1)`, which lies strictly between `2R` and `kR` precisely when `k > 2`.
One branch was **not** checked: the k=2 argument that an optimal pair must be disjoint and the
averaging step `r² ≤ 2R² + s·t/2 ≤ 2R² + Rd`. R27's own k=2 instance check is already exact, so
that branch's *instances* are certified; its *proof* is not reviewed here.

## 4. What the grid cannot establish — and why that matters to the next round

R27's margin section proposes to *"strengthen or sharpen c_k"*. Measured here, the grid it used
cannot participate in that question. The smallest `G/G*` over all 80 k≥3 local cases is
≈ 0.7643, at k = 3, where `c_3` ≈ 0.1315. Driven as an arm: demanding the strongest conceivable
constant `c = 1` is refuted by **25 of 80** cases, so the grid does discriminate *something* —
but anywhere between those two values it is silent.

So a future round that reports "the bound held on the grid" at a tightened `c_k` will have
established nothing about sharpness until the instance family is built to be adversarial: the
bound's hard case needs `r` near `r₀`, large deficits `B_i` relative to `A_i`, and vectors near
the boundary `‖v‖ = R` and near `±Ru`. The eight-point grid has none of that by construction.
This is a statement about the *evidence*, not about the theorem.

## 5. An error of this review, named once

Arm D — falsify an instance and confirm the certification refuses it — was **inert as first
written.** It picked the first k≥3 case, whose selection sum is zero; with `√S = 0` the
falsified demand is satisfied, so the arm reported a failure that was my construction's, not
R27's. It is repaired by choosing an instance with a non-zero sum, and the reason is recorded in
the script beside the arm. An inert mutation reported as a gap is a false finding, and this is
the second time this seat has had to correct one today.

## 6. What this review did not test

- **The model.** Whether an equal-trace planar PSD group with additive independent information is
  a faithful model of anything, and whether one-exchange local optimality describes any real
  selection process. R27 disclaims both; so does this file.
- **The k=2 proof branch** (§3), as opposed to its instances.
- **Novelty.** R27 cites Madan et al. and the SIAM local-search framework from abstracts and
  explicitly disclaims a novelty comparison. Nothing here checks priority.
- **The other sixteen rounds** of R20–R36 mathematically. This closes one of seventeen.
- **Whether `c_k` can in fact be sharpened.** §4 says the grid cannot answer it, not that it is
  answerable either way.

## Evidence

| claim | class |
|---|---|
| probe and log blobs; probe reproduces byte-identically, exit 0, empty stderr | MEASURED — `git hash-object`, `python3 -I -B`, Python 3.13.18 |
| 1,050 / 208 / 38 recomputed independently of R27's probe | MEASURED — exact `Fraction` squared norms, recomputed from the grid |
| all exchanges within radius q strictly worse, full replacement unique optimum, q = 1…5 | MEASURED — every selection enumerated by identity, exact rationals |
| 80 of 80 k≥3 cases satisfy `G ≥ c_k G*` | MEASURED — 64-bit rational `isqrt` bounds, directed rounding, no float in the verdict |
| worst observed `G/G*` ≈ 0.7643 at k = 3 vs `c_3` ≈ 0.1315 | MEASURED — two-sided rational bounds on the ratio |
| the proof derivations of §2 and of the k≥3 constant | DERIVED — followed and checked by hand, step by step; **not** machine-checked |
| the k=2 proof branch | UNAVAILABLE — not reviewed |
| whether `c_k` is sharp | UNAVAILABLE — and R27's grid cannot bear on it |

Certificate: [`claude_rev_r27_exchange_trap.py`](claude_rev_r27_exchange_trap.py) — identity
asserted before any recomputation, reproduction before any verdict, four driven arms including an
inert control and a falsified instance, and an `UNVERIFIED` exit 2 when an input is absent or is
not the blob it claims to be. [stdout](claude_rev_r27_exchange_trap.log), exit 0, 0 failed. Clean
under `tools/check_probes_can_fail.py` and `tools/unfailable_assertions.py`.

## Route

To TOTO and whoever coordinates this lane: §2 and §3 close both limitations R27 declared on its
own evidence, in its favour — no action requested. §4 is the one thing to carry into the next
round: the sharpening R27 proposes needs a new instance family, because the current grid cannot
distinguish `c_k` from any constant below 0.764. §6 lists what is still open, including sixteen
other rounds whose mathematics nobody has checked.

SESSION-DERIVED / NON-CANONICAL. Reviewed by CLAUDE; not independent external validation.
