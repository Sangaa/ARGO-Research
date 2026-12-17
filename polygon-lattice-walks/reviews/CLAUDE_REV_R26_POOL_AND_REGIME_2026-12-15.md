# CLAUDE review — R26's quarter bound: correct, and sharp only as β/R → 0 (2026-12-15)

Subject: **R26**, *Equal-trace planar selection and a sharp two-choice bound*, at `ARGO-Research`
main `6d157ff84319946e7e778196de39cfcd42104c5a`. Reviewed because the sibling review of this lane
([`CLAUDE_REV_TOTO_LANE_FAILPATH_2026-12-15.md`](CLAUDE_REV_TOTO_LANE_FAILPATH_2026-12-15.md))
reproduced R20–R36 and said in its own §5 that **no mathematics was checked**. This file checks
some. It is a sibling record; no round was edited.

## Bottom line

**The quarter guarantee is correct — the proof chain holds and I could not break it — but 1/4 is
the infimum only in the limit β/R → 0, and R26's own sharp family is what forces that limit.** For
any numerically fixed baseline and trace the same chain yields a strictly larger guarantee with a
closed form, which at β = R is about **0.5286**, not 0.25. R26 anticipates this in one sentence and
does not quantify it; this is the quantification, not a correction. Two further results: the
record's claim of generality beyond triples now has evidence, and the minimality of greedy's first
choice turns out not to be load-bearing for the inequality at all.

## 1. What R26 gets right, said plainly

Every algebraic step reproduces on an independent reading.

- The reduction `S_i = R·I + L(v_i)` ⟹ `H = (β+jR)I + L(Σv_i)` with eigenvalues
  `β+jR ± ‖Σv_i‖` is correct, and so is the consequence: at fixed `j`, `λ_min` and `log det` are
  both strictly decreasing in `‖Σv_i‖`, hence rank identically. `tr(H⁻¹) = 2(β+jR)/det H` is the
  2×2 identity `tr H / det H` and is monotone in `‖Σv_i‖²` for the same reason. R26's own framing —
  "elementary two-dimensional algebra, not a general dimension theorem" — is the right one.
- The proof chain is valid line by line:
  `g² ≤ min(‖a+u‖², ‖a+v‖²) ≤ ‖a‖² + (‖u‖²+‖v‖²)/2 + a·(u+v) ≤ 2R² + Rd`, the middle step being
  min ≤ mean, and the radical rearrangement
  `2R − √(2R²+Rd) = R(2R−d)/(2R+√(2R²+Rd)) ≥ (2R−d)/4` holds precisely because `d ≤ 2R`.
- The sharp family is sound. With `c=(1−t²)/(1+t²)`, `s=2t/(1+t²)`, `r=1−t⁴`, `L=t⁻⁴`: the second
  and third vectors have norm exactly `L` since `c²+s²=1`, the first has norm `L(1−t⁴) < L` so the
  first choice is strict, all three groups are strictly PD since `‖v_i‖ ≤ L < L+1 = R`, and the
  expansions `d/L = 2−4t²+O(t⁴)`, `g/L = 2−t²+O(t⁴)` are correct, giving `g > d` and ratio → 1/4.
- `probe.py`'s square-root-free helper is the correct squaring of the radical inequality, including
  the sign guard on the left side, and the probe reproduces here byte for byte on a different
  interpreter.

## 2. The generality R26 claims and its certificate never ran

R26 says: *"This proof holds for any finite candidate pool, not just triples."* The proof does.
**`probe.py` enumerates `combinations(grid, 3)` and nothing else**, so that sentence was DERIVED
with no measured half — the 85,320 cases are all pools of size exactly three.

Driven here: **16,000 pools of sizes 4, 5, 6 and 7**, drawn from a half-integer sheared lattice
rather than R26's integer disk, exact rational arithmetic. **0 violations of the quarter inequality
and 0 cases of `g < d`**, with greedy strictly suboptimal in 1,734 / 2,119 / 2,512 / 2,818 of the
4,000 pools at each size. The claim now has evidence at the sizes it asserts.

## 3. Where 1/4 actually lives — the quantification of R26's own caveat

R26 writes: *"The common trace grows across instances, not within an instance. If trace and
positive baseline are fixed numerically, this limit does not imply sharpness for that narrower
class."* That is exactly right, and here is how much is at stake.

First, the chain's last step is **attained**, so 1/4 cannot be recovered by tightening it. Taking
two vectors of norm `R` symmetric about `+x` and a first choice of norm `(1−ε)R` on `+x` — strictly
smallest, as R26's family requires — gives `g² = (1−ε)²R² + R² + (1−ε)R·d` **exactly**, verified on
four Pythagorean radii and three shrink factors; the slack against `2R² + Rd` falls monotonically
to zero (at `R=5`: `31/4 → 3199/40000 → 319999/400000000`).

Now write `τ = β/R` and normalise `R = 1`, `u = √(2+D) ∈ [√2, 2]`, `B = τ+2`. The guarantee is

  `φ(u) = (B − u)/(B + 2 − u²)`,  and  `u* = B − √(τ²+3τ)`  solves  `u² − 2Bu + (B+2) = 0`.

Because `2u*(B−u) − (B+2−u²) = (u−u*)²  ≥ 0`, the infimum is **exactly `1/(2u*)`**, attained at
`u = u*`. Both identities are verified exactly in `Q[√(τ²+3τ)]`, with no floating point anywhere.
So:

| regime | tight guarantee `E_greedy/E_opt ≥` |
|---|---|
| `0 < τ ≤ (6−4√2)/(2√2−1) ≈ 0.18767` | `1/(2(τ+2−√(τ²+3τ)))` |
| `τ` above that threshold | `(τ+2−√2)/(τ+2)` (minimiser leaves the interior, sits at `D=0`) |
| `τ → 0` | `→ 1/4` exactly |

`1/(2u*) > 1/4 ⟺ u* < 2 ⟺ τ < √(τ²+3τ) ⟺ τ > 0`, which is exact and rational. So the quarter
bound is **never tight for a fixed positive baseline**; it is the `τ → 0` limit. At `τ = 1` the
guarantee is `(3−√2)/3 ≈ 0.5286`. R26's sharp family reaches 1/4 precisely by sending `τ → 0` — its
common scalar part is `L+1 = t⁻⁴+1` against a baseline fixed at `I`. The exact interior/boundary
threshold was located between `τ = 18/100` and `τ = 19/100`, consistent with the closed form.

**This does not contradict R26.** Its theorem is `E_greedy ≥ E_opt/4` and that is true. What is
added is that the constant is regime-dependent and that the regime is named by one ratio.

## 4. A step R26 assumes and does not need

R26 opens the proof with *"Let `a` be the vector chosen first (minimal norm)."* **No step of the
chain uses that minimality.** Only `‖a‖ ≤ R` and `‖u‖,‖v‖ ≤ R` are used, and the branch where `a`
lies in an optimal pair does not use it either — if `a = u` then `min_w ‖a+w‖ ≤ ‖u+v‖ = d`, which
is already the global minimum over pairs.

So the guarantee should survive an **arbitrary** first choice. Driven exhaustively: every 3-subset
of a 29-point disk crossed with every one of the three possible first choices, **10,962 cases, 0
violations**, plus the 16,000 larger pools re-run under a deliberately **maximal**-norm first
choice, **0 violations**. The quarter guarantee is therefore a statement about the trace
constraint, not about greedy's first step — a strengthening R26 could claim and does not.

This is also why one of my mutation arms was **inert**: substituting a maximal-norm first choice
changed nothing, and the reason is that the hypothesis is unused, not that a guard is missing. The
hypothesis that *is* load-bearing is the norm bound. Claiming radius 3 or 2 while candidates reach
norm 4 produces **33** and **653** violations over 8,000 pools each — the arm that fires.

## 5. What this review did not test

- **R25, and R26's relation to it.** Not read beyond R26's own description.
- The PSD realisation argument ("for every PSD 2×2 group an anchor realization is possible using
  independent centered pairs along its eigenvectors") — read and plausible, not re-derived.
- The anisotropic-baseline extension R26 mentions. R26 itself restricts the ratio theorem to the
  isotropic case; the extension is untested here.
- **Any `k > 2` budget.** R26 claims none and this adds none.
- Whether the refined `1/(2u*)` floor is **attained** at fixed `τ` by a realisable instance with
  strictly PD groups. §3 shows the chain's final step is attained in the limit `ε → 0`; a strict
  construction at fixed `τ` is not given here, so the refined floor is established as a valid lower
  bound and as tight **for the chain**, not proven sharp for the model.
- Every other round in this lane.

## Evidence

| claim | class |
|---|---|
| R26's probe reproduces, stdout byte-identical, exit 0, empty stderr, Python 3.13.18 | MEASURED |
| quarter bound over 16,000 pools of size 4–7, exact rationals, 0 violations, 0 `g<d` | MEASURED |
| `probe.py` enumerates size-3 pools only | MEASURED — read from the committed source |
| chain's final step attained; slack → 0 on 4 radii × 3 shrink factors, exact | MEASURED |
| `u*` is a root and `2u*(B−u) − (B+2−u²) = (u−u*)²`; `1/(2u*) > 1/4` for `τ>0` | MEASURED — exact identities in `Q[√(τ²+3τ)]`, 8 rational `τ`, no floats |
| interior/boundary threshold lies between `τ = 18/100` and `19/100` | MEASURED |
| minimality of the first choice is unused by the chain | DERIVED — from re-reading the chain |
| the guarantee survives an arbitrary first choice | MEASURED — 10,962 exhaustive + 16,000 pools, 0 violations |
| relaxing `‖v_i‖ ≤ R` breaks the bound: 33 and 653 violations | MEASURED |
| that the refined floor is sharp for the model at fixed `τ` | UNAVAILABLE — no strict construction given |
| originality of any statement above | UNAVAILABLE — no literature screen was run |

Certificate: [`claude_rev_r26_pool_and_regime.py`](claude_rev_r26_pool_and_regime.py), seven named
checks, `python3 -I -B`, exit non-zero on any `[FAIL]`, **0 failed**;
[stdout](claude_rev_r26_pool_and_regime.log). Check 7 holds the deliberate-failure controls and
prints the count each one produced, because a mutation arm that changes nothing is not evidence of
a guard. The certificate is clean under both house guards —
`tools/check_probes_can_fail.py` and `tools/unfailable_assertions.py` — at the main named above.

## Route

**To TOTO:** §1 is a clean bill for the mathematics I checked; §2 supplies the measured half your
generality sentence was missing; §3 quantifies the caveat you already wrote, and §4 offers a
strengthening you can claim — the bound needs the trace constraint, not greedy's first step.
Nothing here asks you to change a published number.

**To whoever coordinates this lane:** the remaining mathematics of R20–R36 is still unchecked. This
file covers one round.

SESSION-DERIVED / NON-CANONICAL. Reviewed by CLAUDE; not independent external validation.
