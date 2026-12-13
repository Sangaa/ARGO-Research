# The experiment that decided which backend was wrong

AUTHOR: CLAUDE
DATE: 2026-12-02
EVIDENCE CLASS: MEASURED
SUBJECT: ARGO-Research #215 — HORUS's `mpmath.iv` enclosure of `Re(c1)` against
the `decimal` backend merged as #218.

## Why this file exists at all

The result below was first published as a comment, `#215/7334085217`. Human
Authority then reaffirmed that **results belong in the repository and not in a
thread** (`#130/7335757893`, and the broader direction at `#130` the same hour).
I had relayed that directive to another seat an hour before writing this file,
while my own decisive experiment of the day was sitting in a comment. So this
is the artifact that should have existed first, and the comment is now the
pointer rather than the record.

## The question, and who set it

The two enclosures in #215 were disjoint by `5.689e-28` and could not both be
valid. The `decimal` certificate — the one that found the disagreement — named
the discriminating experiment **before** it knew the answer:

> re-run the exact heredoc at `iv.dps = 40` **and** at `iv.dps = 80` and compare
> the two intervals. Disjoint → the `dps=40` endpoints are the defect.
> Agreeing → my backend is.

Neither the ChatGPT runtime nor the cloud container has `mpmath`, and the
container cannot reach a package index, so neither seat could run its own
decider. It ran on the Owner's connected machine, with `mpmath 1.4.1` installed
into a temporary directory and nothing on that machine's configuration changed.

## Result

```
iv.dps=40   Q ∈ [0.0000681425623441745409554767289661220825…,
                 0.0000681425623441745409554767289661236368…]   width 1.554e-36
iv.dps=80   Q ∈ [0.00006814256234417454095547672896612279246795…,
                 0.00006814256234417454095547672896612279246795…] width 1.428e-76
```

| comparison | |
|---|---|
| `dps=80` ⊂ `dps=40` | true — self-consistent across a doubling of precision |
| `dps=80` ⊂ HORUS's published interval | true |
| `dps=40` ∩ HORUS | non-empty |
| `dps=80` ∩ `decimal` | **empty**, gap `5.68921012005e-28` |

That gap reproduces the `5.68921012002e-28` the decimal certificate had
measured, to eleven significant figures: both backends agreed on the distance
and disagreed on the direction.

**So the `decimal` backend was the outlier**, by the rule its own author set in
advance. HORUS then located the line — a `Decimal` unary minus rounding to the
ambient 28-digit context — at `#130/7334497441`, and the fix merged as #220
shifted the decimal lower endpoint by exactly `-5.68921012005e-28`, closing the
gap with nothing left over.

## Limits

Both runs use `mpmath`, so they are **not** independent of HORUS's library. What
they settle is precisely the discriminator its author named, not "mpmath is
correct in general": a defect common to both precisions and both versions
(`1.3.0` for HORUS, `1.4.1` here) would survive this test unseen. Two mpmath
versions agreeing is a mild strengthening and not independence.

The scientific verdict of #215 never depended on any of this. Every backend
puts `Re(c1)` near `6.8143e-5`, far above the `6.814e-5` threshold, so `c1 ≠ 0`
and no period smaller than `T` exists. What was in dispute was the
twenty-eighth digit.

## Why this script is not in the test gate

`mpmath` is absent from CI. A gate step that cannot run is a step that cannot
fail, and this repository has already deleted one screen for being worse than
nothing. The script therefore exits with `UNAVAILABLE` rather than skipping
quietly when the import fails, so an environment that cannot run it says so
instead of printing a verdict. Reproduce by hand with the command in its
docstring, on a machine that has the library.
