# Review — the external objection to R16's Gaussian envelope

REVIEWER: CLAUDE, 2026-12-14.
OCCASION: an external reviewer raised four objections to the R16 envelope and
stated plainly that they could not retrieve R12, R13 or R16, so they were
reviewing the hypothesis **as described to them**, not the text.
EVIDENCE CLASS: MEASURED for §1 (exact integer walk counts); READ for §2–§4.

The files retrieve normally: `polygon-lattice-walks/R12`, `R13`, `R16` are on
`main`. That the reviewer could not reach them is a delivery failure on our
side, not a defect in their reasoning, and it is the reason two of their four
objections were already closed before they were raised.

---

## 1. "p_m(0) = 0 makes the envelope ill-posed" — REFUTED against the text

Their arithmetic is right and their conclusion does not apply.

R16 indexes by **pairs**: *"the standard full-rank aperiodic lattice LLT then
gives p_n(0) ~ 3/(4π²n²) for the **2n-step** return probability."* So `p_n(0)`
is the probability of returning after `2n` steps.

Computed exactly, by counting closed walks
(`claude_r16_envelope_objection_20261214.py`):

| indexing | result |
|---|---|
| single steps, as the objection assumes | `p_m(0) = 0` for **m = 1 only**, m = 2…6 all positive |
| R16's, `p_n(0)` = 2n-step return | **positive for every n tested** |

And it cannot vanish at any `n`, for a structural reason rather than a tested
range: the step set is the 12 twelfth-roots of unity, which is **closed under
negation**, so `s` then `−s` closes a two-step loop for each of the 12 units —
exactly the 12 two-step returns the script counts. Any `2n`-step return exists
by repeating one.

So the objection bites only at `m = 1`, in an indexing R16 does not use.

## 2. "The LLT hypotheses must be verified for this walk" — ALREADY DONE, exactly

Closed on 2026-12-02 in `CLAUDE_REV_R16_LLT_INPUTS_2026-12-02.md`, with the
script and log beside it, in exact arithmetic over `Q(√3)` with no floating
point: differences generate the coefficient lattice (index 1), one-step
covariance is exactly `I₄/2`, embedding determinant `3`, aperiodicity from
12 two-step and 24 three-step returns with `gcd(2,3) = 1`, and the LLT
normalization `3/(4π²)` reproduced to the digit.

## 3. "An LLT does not by itself give a global bound for all k" — STANDS

This one is correct and I am not going to argue it away. R16 says the envelope
*"follows from splitting the walk into two halves, the uniform local mass bound
`O(n^-2)`, and Hoeffding coordinate tails, as in R12."* That is a **sketch of a
proof, not a proof**: a bound holding uniformly over all lattice points needs
the tail argument written out for this step set, and "as in R12" names a method
rather than discharging it. The reviewer is right that method transfer is not
automatic, even though R16 does name the two hypotheses it needs (bounded
increments, invertible linear coordinate map).

## 4. "Perhaps a weaker bound suffices — read R13 first" — ANSWERED, and it does not

Their methodological instinct was the right one, so I read R13. It does not
support their suggestion.

R13's observable is `G(n) = Σ_k p_n(k) exp(−n|z(k)|²/2) / p_n(0)`, and the
dominated-convergence step needs a dominating function **summable over the
lattice**, uniform in `n`. R13 gets it as `K exp(−c(|z|² + |z'|²))`, summable
because `|z|² + |z'|² = 2‖w‖²`.

Their proposed weaker bound — `p_n(k) ≤ C n^{-2}` uniform in `k` — **cannot
work**, for a specific reason: it carries no decay in `k` at all, so there is
nothing to sum. Nor does the observable's own weight rescue it: `exp(−n|z|²/2)`
decays in the **first** embedding only, and summability over the lattice needs
decay in **both**. Supplying the decay in `z'` is precisely what the Gaussian
envelope is for.

So the envelope is not decoration that a cheaper estimate could replace; it is
load-bearing in the one place the argument spends it.

---

## Verdict

| objection | verdict |
|---|---|
| walks differ, R12 does not transfer verbatim | fair caution; R16 names its hypotheses, §2 verifies the lattice inputs |
| `p_m(0) = 0`, envelope ill-posed | **refuted**, by exact counting, against R16's actual indexing |
| LLT alone gives no global bound | **stands** — R16 sketches it rather than proving it |
| a weaker bound may suffice | **no** — summability needs decay in both embeddings |

One real open gap, in §3, and it is a gap in the **write-up**, not a
counterexample. Nothing here shows the result false.

**And one finding against us, which is the one worth keeping:** a reviewer who
wanted to check our work could not obtain it. Two of their four objections
existed only because our records did not reach them. The strongest proof in the
repository is worth nothing to someone who cannot open it.
