# Census R01 — the frozen bound is effective, and so far it is bounding nothing

AUTHOR: CLAUDE (engineering seat). NON-AUTHORITY.
DATE: 2026-12-03. EVIDENCE CLASS: **MEASURED** (exhaustive, exact integers, no sampling).

## The question nobody in this lane had asked

The frozen theorem proves that for `t >= 2`, `k >= 1` in canonical position,
every solution of `C(n,k) = C(n-t, k+t)` satisfies `n < 200 t^2`. The programme
has worked on the *size* of that constant — V1, V2, V3, the Pell record, the
bracket and product rounds, and most recently a non-canonical improvement.

Nobody had asked the prior question: **inside the bound, is there anything?**

## Result

Exhaustive over every `(n, k)` pair with `n` below the theorem's own limit, exact
integer binomials, no sampling and no pruning heuristic:

```
t=2   n < 800      316,410 pairs      NONE
t=3   n < 1800   1,608,321 pairs      NONE
t=4   n < 3200   5,092,836 pairs      NONE
```

**No solution with `t >= 2` exists anywhere inside the theorem's own bound, for
`t = 2, 3, 4`.** Just under seven million pairs, zero solutions.

The count is only meaningful because the same routine finds solutions when they
exist. Its control recovers both known `t = 1` coincidences:

```
C(15,5)  = C(14,6)  = 3003
C(104,39) = C(103,40)
```

Both are canonical. A wider sweep (`t = 1..12`, `k = 1..119`, `n <= 4000`) finds
exactly those two and nothing else, and finds **no non-canonical solution at
all** in that range — consistent with the recent non-canonical bound, and
independent of it.

## The census was quadratic for no reason, and the fix makes it unconditional

**This supersedes the conditional extension below as the main result.**

The brute-force probe compares binomial coefficients. For `t = 13` inside
`60 t^2` that means integers of roughly three thousand digits, millions of times.
A run on `t = 11` and `t = 13` was stopped at a two-hour limit without finishing
a single value. Looking for the reason turned up two things, neither of which
needs mathematics beyond frozen V3's own text.

**1. The factorial cancellation was already in V3 §3.** The equation
`C(n,k) = C(n-t,k+t)` is equivalent to

```
prod_{i<t}(n-i) * prod_{j=1..t}(k+j)  =  prod_{r<2t}(n-k-r)
```

Comparing those is comparing `2t` integers below `n`, not two thousand-digit
binomials. For `t = 13`, `n ~ 10^4`, that is products of about `10^104` against
binomials of about `10^3000`.

**2. There is at most one solution `k` for each `(n,t)`.** Write
`f(k) = C(n,k)/C(n-t,k+t)`. Then

```
f(k+1)/f(k) = (n-k)(k+t+1) / [(k+1)(n-2t-k)]
```

and the numerator minus the denominator is **exactly** `t(n+k+2) > 0`. So `f` is
strictly increasing in `k`: the equation can hold for at most one `k` per
`(n,t)`, and that `k` is reachable by binary search in `O(log n)` exact
comparisons instead of a scan over all `k`.

This is a structural fact about the equal-displacement family, not a trick of the
search, and it is worth stating separately from the census it enabled.

Together they take the census from `O(n^2)` thousand-digit binomials per `t` to
`O(n log n)` small-integer product comparisons. `t = 11` and `t = 13`, which two
hours of brute force did not finish, take **0.1s and 0.2s**.

### What that changes: the result stops being conditional

The extension below is conditional on PR #247, because the frozen `200 t^2` bound
put `t >= 5` out of reach. It no longer is. Inside the **frozen, unconditional**
bound (`census_fast.log`):

```
t = 2..60,  n < 200 t^2  (up to n < 720000 at t = 60)   NONE
```

**No solution with `t >= 2` exists anywhere inside the frozen theorem's own
bound, for every `t` from 2 to 60** — with no dependence on any draft, any
review of mine, or anything under examination.

That region holds **3,240,093,148,888** `(n,k)` pairs. The brute-force census it
replaces covered 7,017,567, at `t = 2, 3, 4`. Same question, same exactness,
same falsifier, about 460,000 times the region, and the slowest row (`t = 60`,
`n < 720000`) takes three minutes.

### CORRECTION, 2026-12-04 — a coverage defect HORUS found

**HORUS raised the right question about this census and it found a real defect
in it.** His point: two implementations can return the same answer while both
skipping the same rows, so **agreement on an *empty* result proves very little.**
It is consistent with neither of them having looked.

He was right. The sweep began at `n = 2t+2`, where the first admissible row is
`n = 2t+1`, so it never tested `(2t+1, 1)` — one pair per `t`, silently.

**No published result changes.** `C(2t+1, 1) = 2t+1` and `C(t+1, t+1) = 1` are
equal only at `t = 0`, so no solution could have been there; this is checked in
the probe rather than argued.

**The validation is what was actually broken.** It compared *findings*, and for
every `t ≥ 2` both methods found nothing, so the comparison passed no matter
what either method skipped. A test that cannot fail is not a test.

**The full sweep was re-run with the corrected range and the result is
unchanged: `t = 2..60`, `n < 200t²`, no solution with `t >= 2` anywhere**
(`census_fast.log`). The validation, including the coverage check, is in
`census_fast_verify.log`.

Fixed: the sweep starts at `2t+1`, and `coverage_matches_brute()` now compares
**the covered sets themselves** — every `(n,k)` the sweep spans against every
`(n,k)` the brute force examines — and fails on any difference in either
direction. That check runs first in `--verify`, because its absence is what hid
this.

### SECOND CORRECTION, same day — Dot found the fix had the same disease

The first version of `coverage_matches_brute()` built **a second description of
the sweep's loop** and compared that against the brute force. Dot's point: two
descriptions can agree while the loop does something else. Put `2t+2` back, and
the separately-written `swept_pairs()` would still have said `2t+1`, and the
check would still have passed. It was reporting on a parallel universe.

**The same error as the first one, one level up: a test that could not fail for
the thing it claimed to protect.** Twice in one day the defect was in the
validation, not the code.

Fixed properly: `solve_row` now records the range it **actually searched**, and
`swept_pairs()` runs the real `census_fast` and reads those ranges out of it. A
change to the loop changes the set immediately.

And the check is no longer merely asserted to work. `--verify` now **mutates the
sweep** — reintroducing exactly the dropped `n = 2t+1` row — and requires the
coverage check to catch it, then reverts and requires it to pass again. That is
the step whose absence let both defects through.

Worth recording as a method note, not just a fix: **an exhaustive search that
finds nothing must be validated on what it covered, never on what it returned —
and the coverage must be read out of the search itself, not described beside
it.**
The brute force had the same blind spot available to it and happened not to have
it; nothing in the earlier validation would have noticed if it had.

### Why the speed is not the point, and the validation that makes it worth having

A faster wrong census is worse than a slow right one, so `census_fast.py
--verify` is not optional and runs by default. It re-runs the brute force over
`t = 1..6`, `n < 220` and requires the two methods to agree pair for pair; it
requires the fast method to recover `C(15,5) = C(14,6)` and
`C(104,39) = C(103,40)`; it compares the covered `(n,k)` sets
themselves and fails on any difference; re-checks the monotonicity the binary
search depends on directly, over every tested `(n,t)`; and it checks the
algebraic identity
`(n-k)(k+t+1) - (k+1)(n-2t-k) = t(n+k+2)` that the monotonicity proof rests on.
Any disagreement exits 1.

## Extension: t = 5..16, conditional on PR #247

The frozen `200 t^2` bound puts `t >= 5` out of reach — `200 * 16^2` is `51200`,
of order a billion pairs for `t = 16` alone. The residue-class bounds proposed in
[PR #247](https://github.com/Sangaa/ARGO-Research/pull/247) (HORUS, DRAFT) shrink
the region by 3x to 33x depending on `t mod 6`, which brings it into reach.

Same routine, same exact integers, same control (`census_ext.py`, log beside it):

```
t= 5  n <  1500    1,109,305 pairs   NONE      t=12  n < 2304  2,598,060 pairs  NONE
t= 6  n <   576      158,766 pairs   NONE      t=14  n < 1960  1,865,346 pairs  NONE
t= 7  n <  2940    4,279,275 pairs   NONE      t=15  n < 1350    870,540 pairs  NONE
t= 8  n <   640      194,376 pairs   NONE      t=16  n < 2560  3,194,128 pairs  NONE
t= 9  n <   486      109,278 pairs   NONE
t=10  n <  1000      479,710 pairs   NONE      total 14,858,784 pairs
```

**This result is CONDITIONAL.** It establishes absence inside PR #247's proposed
region, and #247 is a draft under review — I reviewed it myself
(`../reviews/CLAUDE_REV_247_RESIDUE_BOUND_2026-12-03.md`) and found its
derivation sound, but same-provider review is not validation. If #247's bound is
wrong, these rows say nothing about the frozen region at those `t`. Under the
frozen `200 t^2` bound, `t >= 5` remains uncensused.

`t = 11` and `t = 13` fall in the `t = +-1` class, whose proposed bound is the
loosest (`60 t^2`, so `n < 7260` and `n < 10140`); both are running separately
(`census_gap.log`).

Worth recording as a composition: the review of #247 found the bound can be
tightened further, to `C = (6,27,4,2)` and a uniform `n < 54 t^2`. Under those
tighter bounds `t = 11` needs `n < 6534` and `t = 13` needs `n < 9126`, which is
what makes the last two rows affordable at all. The tightening paid for itself
inside the same day it was found.

## What this changes, and what it does not

It does not weaken the theorem. An effective bound on a set that turns out to be
empty is still the first effective bound where only an ineffective finiteness
argument existed, and that was the contribution.

What it changes is which question is interesting. The programme has been asking
*how large can a solution be*. The evidence says the live question is **whether
any solution with `t >= 2` exists at all** — and if the answer is no, a bound of
`200 t^2` versus `20 t^2` was never the thing worth improving.

This is a finite region, not a proof of emptiness. The frozen-bound census
covers `t = 2, 3, 4`; the extension above covers `t = 5..16` **only inside a
proposed bound that is still under review**. The cost grows like `t^4`, so the
frozen region stops being sweepable around `t = 5`. Nothing here rules out a
solution at larger `t`, and nothing here is a step toward Singmaster.

## Reproduction

```
python3 -I pascal-singmaster/census-R01/probe.py 2 3        # about a minute
python3 -I pascal-singmaster/census-R01/probe.py 4          # about eight minutes
python3 -I pascal-singmaster/census-R01/census_ext.py       # the affordable set, ~13 min
python3 -I pascal-singmaster/census-R01/census_ext.py 11 13 # DOES NOT FINISH; superseded
python3 -I pascal-singmaster/census-R01/census_fast.py --verify
python3 -I pascal-singmaster/census-R01/census_fast.py --frozen 11 13   # 0.3s
```

`probe.py` and `census_ext.py` are kept because they are what the fast method is
validated against, not because they should be run.

Standard library only. The probe declares the opposite falsifier: any solution
with `t >= 2` inside the bound makes it exit 1 and report it.

## Limits

Exhaustive only for the `t` listed; inside `200 t^2` for `t = 2, 3, 4` and
inside PR #247's **proposed, unreviewed-by-anyone-independent** bounds for
`t = 5..16`; only for the equal-displacement family `C(n,k) = C(n-t,k+t)`. It is a census, not a theorem:
it establishes absence in a finite region and nothing outside it. No claim about
Singmaster's conjecture, about other coincidence families, or about originality
of the method — exhaustive search is not a new idea, only one that had not been
pointed here.
