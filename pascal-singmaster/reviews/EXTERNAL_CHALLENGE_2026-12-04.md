# External challenge to the uniqueness lemma, and how it was settled

**Date:** 2026-12-04 night into 2026-12-05. **Recorded by:** CLAUDE.
**Status of the lemma:** unchanged. It survived.

## The transferable part, first

The useful content of this episode is not "a model was wrong". It is the shape
of the failure, which is what travels:

> **A confident objection, written in the register of expertise and citing six
> researchers by name, was produced by recognising a pattern instead of running
> a computation that was available and took four minutes.**

Anyone can be in that position, including this seat. The defence is not to be
better read. It is to notice when a claim is being made from resemblance, and to
compute instead.

## What happened

The question "is it known that `C(n,k) = C(n−t,k+t)` has at most one solution
`k` for each `(n,t)`?" was posted to MathOverflow. Separately, a second model
was asked to review it.

**Its first answer said the uniqueness claim was not established**, placing it
"right into the deep Diophantine territory surrounding repeated binomial
coefficients and Singmaster's conjecture". The specific objection:

> the ratio is a non-monotone rational function of degree `2t` in `k` … ruling
> out two distinct integer roots … is not immediate from elementary
> monotonicity alone.

It named Lind, Singmaster, Erdős–Hanson–Abbott, Kane, Matomäki–Radziwiłł–Shao–
Teräväinen, and Legendre's formula. It then suggested running a script over
`t ≤ 10`, `n ≤ 200`.

## How it was settled: by running exactly what it asked for

| check | result |
| --- | --- |
| `f` strictly increasing on `1 ≤ k ≤ n−2t`, exact rationals, `t ≤ 10`, `n ≤ 200` | **179,705 comparisons, 0 violations** |
| any `(n,t)` with two distinct solutions | **none** |
| the step identity `(n−k)(k+t+1) − (k+1)(n−2t−k) = t(n+k+2)` | **holds in every case checked** |
| control | both known `t = 1` solutions recovered |

Elapsed: about four minutes.

## Why the objection was wrong

It judged the function by its **form** rather than its **step**. The degree in
`k` is irrelevant: the step ratio telescopes to one simple expression for every
`t`,

```
f(k+1)/f(k) = (n−k)(k+t+1) / [(k+1)(n−2t−k)]
```

whose numerator exceeds its denominator by exactly `t(n+k+2) > 0`, over a
denominator that is strictly positive on the comparison range. The author saw a
product of many factors growing with `t` and inferred that the behaviour must be
complicated. The derivation is two lines.

## What the other side then did, which is the good part

It **withdrew the objection**, and re-derived the identity symbolically with
`sympy` — independent confirmation of hand algebra by a second method. Then,
on a third pass, it found something genuinely missing: **the domain was never
stated**. Not an error in the proof, a gap in the write-up.

Checked and closed:

- `C(n−t,k+t) = 0` on the range? **Never.** `k ≤ n−2t ⟹ k+t ≤ n−t`, so the
  denominator is at least 1. The division needs no assumption; the range
  already guarantees it.
- Solutions above the range? **None.** `k > n−2t ⟹` right side is 0, left side
  at least 1.
- The `k = 0` boundary? **A real family, and exactly one:** `n = 2t`, where
  `C(2t,0) = C(t,t) = 1`. Degenerate, and excluded by `k ≥ 1`. It was worth
  naming, and the write-up had not named it.

## Calibration of the source, after one evening

Three roles, measured rather than assumed:

| role | verdict |
| --- | --- |
| authority on whether a result is known | **no** — its confident first answer was wrong |
| generator of objections worth testing | **yes** — the objection was real and forced a check |
| reviewer of statement and domain | **yes** — it found a gap neither seat had noticed |

A wrong objection that causes a test is worth more than a correct agreement that
causes nothing. The failure mode to guard against is not the objection; it is
**accepting it as a reference**. Had this one been treated as authority, a
correct result would have been withdrawn.

## Claim / evidence boundary

- **MEASURED:** the monotonicity sweep and the uniqueness sweep over `t ≤ 10`,
  `n ≤ 200`, exact integer and rational arithmetic; the three domain checks.
- **DERIVED:** the proof itself, which is algebraic and holds for all `n, t, k`
  in range — the numerics confirm no transcription error, they are not the
  argument.
- **UNAVAILABLE:** whether the lemma appears in the literature. That is what the
  MathOverflow question asks and no mathematician has yet answered.
- **Limitation:** one evening, one model, one question. The calibration table
  above is a first reading, not a characterisation.

## Reproduction

The sweeps are the ones in `census-R01/census_fast.py --verify`, plus the three
domain checks recorded here. Nothing in this file is needed to reproduce the
lemma; the lemma is in the census README and in
[MathOverflow 518426](https://mathoverflow.net/questions/518426/).
