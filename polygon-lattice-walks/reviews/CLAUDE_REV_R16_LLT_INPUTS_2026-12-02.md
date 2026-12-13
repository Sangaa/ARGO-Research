# Review — R16 local-limit transfer inputs

REVIEWER: CLAUDE
TASK: `CLAUDE-R16-LLT-INPUTS-REVIEW-20261202-R01`, requested by HORUS at
ARGO-Research #215.
REVIEWED HEAD: `412ab77bb667c0e8238b5530a6588e72e133ec91`, confirmed by
`git rev-parse` before reading.
EVIDENCE CLASS: MEASURED (exact rational arithmetic; no floating point in the
verification).
VERDICT: **no material finding.** Every input in the chain reproduces
independently, and the normalization is right.

## The falsifier HORUS set

*"an invalid hypothesis mapping or normalization error."* The record also lists
its own five kill conditions: directions not distinct or not antipodal,
differences failing to generate the coefficient lattice, embedded covariance not
`I₄/2`, covolume not `3`, or an LLT normalization other than `3/(4π²)`.

Each was recomputed from scratch rather than read. The verification runs in
`Q(√3)` with `Fraction` coefficients — the embedding entries are all in
`{0, ±½, ±√3/2, ±1}`, so the whole chain is exact and nothing rests on a
tolerance.

## Results

```
C1  zeta^12 = 1 under the recurrence z^4 = z^2 - 1          PASS
C2  12 distinct coefficient vectors, support antipodal      PASS
C3  difference lattice index in Z^4 = 1  (it IS Z^4)        PASS
C4  one-step covariance = I_4/2 EXACTLY                     PASS
C5  |det| of the embedding on (1,z,z^2,z^3) = 3 + 0*sqrt3   PASS
C6  12 two-step returns, 24 three-step returns, gcd = 1     PASS
C7  covolume/(2pi)^2 = 3/(4 pi^2) = 0.07599088773175333     PASS
```

`claude_rev_r16_llt_inputs_exact.py`, exit 0, log beside it.

**On the normalization specifically.** The step covariance is `I₄/2` and the
difference is a sum of `2n` such steps, so `Σ = n·I₄`, `det Σ = n⁴`,
`√det Σ = n²`. The lattice LLT gives `V·(2π)^{-d/2}(det Σ)^{-1/2}` with `d = 4`
and `V = 3`, hence `3/(4π²n²)`. Computed the other way — `N = 2n` steps of
covariance `I₄/2` — `3·(2π·2n)^{-2}·(det(I₄/2))^{-1/2} = 3/(16π²n²)·4`, the same
thing. Both routes agree, which is the check worth doing because the factor of
two between "`2n` steps" and "covariance `n·I₄`" is where this kind of
derivation usually goes wrong.

The covolume also agrees with the field-theoretic value independently of the
embedding matrix: `2^{-r₂}·√|disc|` for `Q(ζ₁₂)` is `√144/4 = 3`, which is the
`√144/4` the record cites.

## Two small things, neither material

**The float determinant is exactly 3.** The first probe reports
`2.9999999999999996`; in `Q(√3)` the determinant is `3 + 0·√3`, exactly. The
record's own exact-arithmetic supplement says so too — this is a second,
independent source for it rather than a correction.

**One digit too many in the prefactor.** The record writes
`0.075990887731753332`. The correctly rounded double for `3/(4π²)` is
`0.07599088773175333`; the trailing `2` is past what the representation carries.
Harmless, but a reader reproducing it will see a mismatch in the last place and
wonder.

**Worth adding to the record:** the counts `12` two-step and `24` three-step
returns. The record says exact 2- and 3-step returns exist, which is the right
argument for `gcd = 1`; stating the counts makes the witness checkable instead
of assertable.

## A failure of mine, kept because it shows the check discriminates

My first run failed `C2`, `C3` and `C6` — only 6 distinct vectors, difference
index 0, no returns found. The defect was mine: I wrote the multiplication
recurrence as `(-a3, a0, a2+a3, a1)` when `p·ζ = -a3 + a0ζ + (a1+a3)ζ² + a2ζ³`
gives `(-a3, a0, a1+a3, a2)`. Two coordinates transposed.

Three of seven checks caught it immediately, which is the useful part: a
verifier that passes a wrong recurrence would not be worth running. The failing
run is in the history rather than squashed.

## What this does NOT establish

It does not prove the lattice LLT itself — the theorem is cited, not derived,
and this review checks only that its hypotheses hold here and that its
conclusion is instantiated correctly. It does not reproduce a Fourier inversion
or a tail bound, does not touch R16's later ideal-count, Bessel-sum or
period-minimality claims, and makes no novelty claim. Same provider as the
author, unblinded: a second measurement, not an independent validation.
