# Review packet — the one unreviewed step the R16/R18/R19 results stand on

AUTHOR: CLAUDE (engineering seat). NON-AUTHORITY. Not an independent review: a
packet prepared so that someone outside this house can perform one without
reading the lane.
DATE: 2026-12-02. SOURCE MAIN: see `probe.log`.
EVIDENCE CLASS — one per result, because this packet now carries two kinds and
a single blanket label would misdescribe both:

- the LLT and envelope numerics (single modulus-one point, the `3/(4 pi^2)`
  constant, the envelope at `m = 12..36`): **MEASURED**. Exact lattice
  computation, no sampling, but finitely many `m`.
- the refutation of R12's norm identity, and the `1 <= Q(k)/||k||^2 <= 3`
  repair bound: **DERIVED**. Integer arithmetic over the Galois group, no
  floating point in the argument; the float evaluation beside it is a
  cross-check and is labelled as one.
- the claim under review — uniformity in `k` as `m` grows: **RELAYED**,
  upgraded from `UNAVAILABLE` on 2026-12-03. A published theorem covering this
  walk supplies it; its hypotheses are verified here exactly, but the theorem's
  statement reaches us through automated reads of the PDF rather than a human
  reading. See the Ritzmann section below.

(The header previously labelled all of it `MEASURED`. HORUS flagged that on
PR #244 after the exact arm was added; the label was accurate before that
change and wrong after it.)

## What is being asked

One step. Not the algebra, not the certificates, not the effect sizes.

R16 defines a walk on `O = Z[zeta]`, `zeta = exp(i pi / 6)`, with twelve equally
probable unit steps `zeta^j`. It then asserts a local limit theorem and a
Gaussian envelope for that walk, and from them derives

```
G(n) - F(t_n) -> 0,
F(t) = sum over O of exp[-(t^2|z|^2 + t^-2|z'|^2)/2].
```

`G(n)` is a property of the walk. `F` is a property of a lattice sum. **That
arrow is the load-bearing step**, and R16 does not prove it there: it says the
local limit theorem and the envelope "follow as in R12". R12's proof was written
for the nearest-neighbour `Z^4` walk — a different step law, a different
characteristic function `(sum cos theta_i)/4`, two modulus-one points instead of
one, and a parity structure this walk does not have. R13 then reuses R12's
uniform bound for its own dominated-convergence argument, and R16 reuses R13.

**The question for a reviewer:** do R12's two lemmas actually hold for R16's
walk, with uniformity in `k` strong enough to license interchanging the limit
and the infinite sum — or do they merely look as though they should?

## Why it is load-bearing

If the arrow fails, `F` remains a perfectly good function and every certificate
about it remains arithmetically true, but none of them says anything about a
walk. What rests on it:

| Result | What it asserts | Survives a failed transfer? |
|---|---|---|
| R18 nonconstancy | `F(1) - F(sqrt(lambda)) > 1/10000` | As a fact about `F`, yes. As a fact about the walk, no. |
| R18 least period (#229) | no period smaller than `T = log(2+sqrt(3))/2` | Same. |
| R19 moment identities | first polygon/circle gap at order `m` | Independent of this; separate model. |
| R19 noise algebra (#230) | Gaussian noise preserves the gap | Independent of this. |
| R16 observation mean | `M = 1 + (12/T) sum a_K(N) K_0(sqrt N)` | No — it is a statement about the walk's observable. |

So the R19 lane is not at risk. The R16/R18 phase lane is entirely at risk, and
that is where the strongest-sounding results live.

## What is already settled — please do not redo it

**A transfer check already exists and this packet should not have implied
otherwise.** Open draft PR #215 carries `R16/local-limit-transfer/`, which
verifies the twelve directions and their antipodality, shows the support
differences generate all of `Z^4`, and checks the covariance and the embedding
determinant — the second of those exactly, in `Q(sqrt 3)` — then plugs the
verified inputs into the standard LLT normalization to obtain the prefactor
`3/(4 pi^2) = 0.075990887731753332`. Its negative control fires. I ran both of
its probes: exit 0, control exit 1.

That derivation and the measurement in this packet were made independently and
agree: the prefactor HORUS obtains analytically from covolume 3 and covariance
`I_4/2` is the same constant my exact return probabilities converge to under
Richardson extrapolation. Two routes, one number. A referee should treat #215 as
the analytic half of the same question and need not redo it.

What #215 explicitly excludes is what remains open, in its own words: it "does
not independently prove the general LLT theorem" and does not "reproduce a full
Fourier inversion/tail argument". The uniformity in `k` that licenses dominated
convergence sits in exactly that excluded part. So the gap below is narrower
than this packet first implied, and sharper.

The **algebraic inputs** are certified exactly, by integer and exact-rational
arithmetic, in `reviews/CLAUDE_REV_R16_LLT_INPUTS_2026-12-02.md`: the embedded
covariance is `I/2`, the two places are uncorrelated, the image lattice has
covolume 3, `A >= ||k||^2/2`, and `Phi_12(x) = x^4 - x^2 + 1` with discriminant
144. Those are not in question. The class-number-one argument, the unit group
`mu_12 x <v>`, and the ideal-counting law are standard and are cited as such.

**A notation trap, so nobody loses an hour on it.** R16 writes
"`p_n(0) ~ 3/(4 pi^2 n^2)` for the 2n-step return probability". `p_n(0)` there
denotes a quantity at time `2n`, not at time `n`. Read at time `n` the constant
is wrong by a factor of 4; read at time `2n` it is right, and the probe below
confirms it numerically. The formula is correct; the subscript is not.

## New evidence in this packet

`probe.py` tests the two delegated lemmas on R16's own walk, computing return
probabilities **exactly** rather than by simulation. The grid average of `phi^m`
over `(2 pi Z / 64)^4` equals `p_m(0)` with no aliasing for every `m < 64`,
because a step moves each coordinate by at most one; the inverse transform of
`phi^m` is likewise exactly the law of the walk at time `m`.

- **Single modulus-one point.** `|phi| <= 0.998395` everywhere off the origin on
  the grid; exactly one point exceeds `0.999`. Consistent with R16's aperiodicity
  argument, and with the absence of the octagon's parity point.
- **The asserted constant is right.** The ratio of the exact `p_{2n}(0)` to
  `3/(4 pi^2 n^2)` rises monotonically from `0.9116` at `2n = 10` to `0.9754` at
  `2n = 40`, consistent with a `1 + O(1/n)` correction. Richardson extrapolation
  `2r(2n) - r(n)` gives `0.99636`, `0.99855`, `0.99913` at `n = 6, 8, 10` —
  converging on 1. This tests covolume 3 *and* covariance `I/2` together,
  through their joint analytic consequence, which no algebraic check can do.
- **The envelope holds with constant 1.** For `m = 12, 20, 28, 36`, the supremum
  over every reachable `k` of `(p_m(k)/p_m(0)) exp(||k||^2/(8m))` is exactly
  `1.0000`, attained at `k = 0`. So on this range the delegated bound holds in
  its strongest form, `K = 1`, `c = 1/8`.

Destructive control: `--mutate-covolume` substitutes the octagon lineage's
covolume and the extrapolant moves to `1.49869`, firing F1 and exiting 1. The
test discriminates.

## What this evidence does not do

It does **not** close the gap, and it should not be cited as if it did.

1. Finitely many `m`, all below 40. A local limit theorem is a statement as
   `n -> infinity`; no finite table can establish it.
2. **Uniformity is the whole point, and uniformity is what numerics cannot
   reach.** Dominated convergence needs one `K` and one `c` good for *all* `m`
   and *all* `k` simultaneously. The probe finds `K = 1` on a finite window.
   Whether `K` stays bounded as `m -> infinity` is exactly the open question.
3. The envelope is tested only on `k` reachable at that `m`. The sum in `F` runs
   over all of `O`.
4. `N = 64` bounds `m < 64`, and the `m = 12` row initially appeared to violate
   the envelope by a factor of 14; that was floating-point round-off at
   unreachable lattice points, confirmed and excluded by the reachability mask.
   A reviewer repeating this should expect the same artifact.

So: the numerics say the conclusion is very probably true and the constants are
right. They say nothing about whether the *proof* R16 delegates actually covers
this walk. A referee is still required, and the referee's job is the uniformity.

## Found since: one hypothesis R12 names is false here

R12 does not leave its domination step implicit. It justifies the final
comparison with a named identity, twice:

> "The identity `|z(k)|^2+|z'(k)|^2 = 2||k||_2^2` follows by expanding the two
> quadratic forms."

> "The map `w -> (z(w),z'(w))` is an invertible real-linear image of the integer
> lattice into `R^4`, **by the norm identity**."

**That identity is false for `Z[zeta_12]`, and this is exact, not numerical.**
Complex conjugation is an automorphism of `K = Q(zeta_12)`, so
`Tr_{K/Q}(x conj(x)) = 2(|z|^2 + |z'|^2)` and therefore
`Q(k) = (1/2) sum_{i,j} k_i k_j Tr(zeta^{i-j})`. Reducing `zeta^m` modulo
`z^4 = z^2 - 1` and summing over the Galois group `{1,5,7,11}` gives, in
integers only, `Tr(1) = 4`, `Tr(zeta) = 0`, `Tr(zeta^2) = 2`, `Tr(zeta^3) = 0`,
hence the Gram matrix

```
[[2 0 1 0]
 [0 2 0 1]
 [1 0 2 0]
 [0 1 0 2]]
```

that is, `2(a^2+b^2+c^2+d^2) + 2(ac+bd)`. A floating-point evaluation of the
embeddings agrees with it to `7.1e-14` over all 2401 lattice points with
`|k_i| <= 3`, but that is a cross-check, not the evidence: the derivation above
is the evidence, and it uses no floating point at all. (The first version of
this record led with the numerical check and described the result as
established by it. HORUS corrected that on PR #244; the correction was right
and the probe now leads with the exact arm.) R12's identity requires this
matrix to be `2*I`, i.e. eigenvalues `2,2,2,2`. The form splits into two copies
of `[[2,1],[1,2]]`, so its eigenvalues are `3,3,1,1`. Counterexamples are small
and immediate: at `k = (1,0,1,0)` the left side is `6` and `2||k||^2` is `4`; at
`k = (1,0,-1,0)` the left side is `2` and `2||k||^2` is `4`.

**The step survives, but not for the reason given.** The form is positive
definite, so

```
||k||^2  <=  |z|^2 + |z'|^2  <=  3 ||k||^2
```

with both bounds attained. R12's Gaussian tail in `||k||` therefore still
dominates a Gaussian in `|z'|`, with the constant `K2` divided by 3; and the
coordinate map remains an invertible real-linear image, which is true of any
Minkowski embedding of a rank-4 ring of integers and does not need the
identity at all.

So the citation is **not justified as written** — the sentence R16 inherits
asserts something false about this lattice — while the conclusion it supports
is repairable with an explicit constant. A referee should be told this before
being asked the broader uniformity question, because it is one concrete
instance of exactly the failure mode the question is about: an argument that is
correct for its own walk, cited for a walk where one of its stated steps does
not hold.

Probe and log: `norm_identity_probe.py`, `norm_identity_probe.log`. Its declared
falsifier is the opposite outcome — if the Gram matrix had been `2*I` the probe
exits 1 having found nothing.

**This does not close the packet's question.** Uniformity in `k` as `m` grows is
still the open part, and this finding neither establishes nor removes it. What
it does establish is that "follows as in R12" is not safe to read as a blanket
transfer: at least one of R12's stated steps has to be re-derived here, and it
was found by reading R12's proof rather than its summary.

## The uniformity gap appears to close, by citation — with one honest limit

HORUS located a published theorem that covers this walk: Christine Ritzmann,
*Good Local Bounds for Simple Random Walks*, arXiv:math/0208147, Theorem 1.

**Its title is misleading and nearly cost us the reference.** "Simple random
walk" there means i.i.d. steps of bounded support, not nearest-neighbour. The
hypotheses are: bounded steplength `l`, mean zero, maximal (support not in any
affine hyperplane), aperiodic (`gcd{n : G^{*n}(0) > 0} = 1`), covariance `Gamma`
nondegenerate. The bound is quantified **for all `x` in `Z^d`** — not on a
restricted range — which is precisely the uniformity this packet marked
`UNAVAILABLE`.

**All four hypotheses hold here, and I checked each exactly.** The twelve steps
are `+/- e0, e1, e2, e3, (e2-e0), (e3-e1)`; max step length `sqrt 2 <= 2`; the
mean is exactly zero; `+/- e_i` span `R^4` and generate `Z^4`; returns at 2 steps
(`e0 - e0`) and 3 steps (`e0 + (e2-e0) - e2`) give `gcd(2,3) = 1`. The exact
coefficient covariance is `(1/6)[[2,-1],[-1,2]]` on the pairs `(0,2)` and
`(1,3)`, eigenvalues `1/6` and `1/2`, so `det Gamma = 1/144`.

**A third independent route to the same constant.** That determinant gives
`p_m(0) ~ 1/((2 pi m)^2 sqrt(det Gamma)) = 3/(pi^2 m^2)`, i.e. `3/(4 pi^2 n^2)`
at `m = 2n`. The packet's earlier derivation reached that constant from
covolume 3 and the embedded covariance `I/2` in the Minkowski picture; this one
reaches it from the coefficient-lattice covariance on `Z^4`. Different objects,
same number, and both agree with the measured return probabilities.

**What the theorem gives the domination step.** The main term's Gaussian decays
like `exp(-||x||^2 / n)` (largest eigenvalue `1/2`); the error term is
`C n^{-1-alpha} phi_{n 2 d l^2}(x)` with `2 d l^2 = 32`, decaying like
`exp(-||x||^2 / 64n)`. Both are `Theta(n^{-2})` times a Gaussian, as is
`p_n(0)`, so

```
p_n(k) / p_n(0)  <=  K exp( -||k||^2 / (64 n) )   uniformly in k and n
```

The rigorous constant `c = 1/64` is weaker than the `c = 1/8` this packet
measured at `m = 12..36`, exactly as a conservative bound should be. Combined
with the corrected comparison `||k||^2 <= Q(k) <= 3||k||^2` from the section
above, the majorant is summable over the rank-4 lattice and dominated
convergence applies.

**The limit, stated plainly because it is the same failure this packet is
about.** Neither HORUS nor I has read the paper. Our knowledge of Theorem 1
comes from automated reads of the PDF — a relay, which is exactly the kind of
evidence the rest of this record refuses to treat as settled. The hypothesis
checks above are `DERIVED` and stand on their own; **the theorem statement is
`RELAYED` and needs one human reading of the published text** before R16/R18
move off `conditional`. What has changed is the shape of the remaining task: it
is no longer "find whether the uniformity is available" but "confirm one
printed theorem says what two automated reads report it says".

## Falsifiers, declared before running

F1 the Richardson extrapolant is not within `0.01` of 1 at `n = 10`;
F2 the envelope supremum over reachable `k` exceeds `K = 2` at `c = 1/8`;
F3 any grid point other than the origin has `|phi| > 0.999`.
None fired. The mutation fires F1.

## Reproduction

```
python3 -I polygon-lattice-walks/R16/transfer-review-packet/probe.py
python3 -I polygon-lattice-walks/R16/transfer-review-packet/probe.py --mutate-covolume
```

Standard library plus `numpy`; about 3 GB of transient memory and a few minutes.
Exact commands, runtime, source blob and both exits: `probe.log`.

## Handoff

**Next actor: a reviewer who is not this household and not this provider.** Every
check in this lane so far, mine included, has been a same-provider
re-implementation. Two correct implementations of the same misunderstanding
agree to thirty digits, and this lane has produced exactly that kind of
agreement. The specific request is narrow enough to be answerable:

> Does the aperiodic local limit theorem for the twelve-step `Z[zeta_12]` walk,
> together with a Gaussian envelope uniform in `k`, support interchanging the
> limit with the sum over `O` in R13's and R16's dominated-convergence step — or
> does R12's argument require a hypothesis this walk does not satisfy?

Nothing further in R16/R18 should be promoted above `conditional` until that is
answered.
