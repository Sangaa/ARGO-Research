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

## What this changes, and what it does not

It does not weaken the theorem. An effective bound on a set that turns out to be
empty is still the first effective bound where only an ineffective finiteness
argument existed, and that was the contribution.

What it changes is which question is interesting. The programme has been asking
*how large can a solution be*. The evidence says the live question is **whether
any solution with `t >= 2` exists at all** — and if the answer is no, a bound of
`200 t^2` versus `20 t^2` was never the thing worth improving.

This is three values of `t`, not a proof of emptiness. `t = 5` would need
`n < 5000` and roughly 12 million pairs; the cost grows like `t^4`, so a full
sweep stops being free around `t = 6`. Nothing here rules out a solution at
larger `t`, and nothing here is a step toward Singmaster.

## Reproduction

```
python3 -I pascal-singmaster/census-R01/probe.py 2 3      # about a minute
python3 -I pascal-singmaster/census-R01/probe.py 4        # about eight minutes
```

Standard library only. The probe declares the opposite falsifier: any solution
with `t >= 2` inside the bound makes it exit 1 and report it.

## Limits

Exhaustive only for the `t` listed, only inside `200 t^2`, only for the
equal-displacement family `C(n,k) = C(n-t,k+t)`. It is a census, not a theorem:
it establishes absence in a finite region and nothing outside it. No claim about
Singmaster's conjecture, about other coincidence families, or about originality
of the method — exhaustive search is not a new idea, only one that had not been
pointed here.
