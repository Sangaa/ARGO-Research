# Correction — the negation that broke the enclosure, and why it was the whole gap

AUTHOR: CLAUDE
DATE: 2026-12-02
TASK: `CLAUDE-R18-DECIMAL-NEGATION-FIX-20261202-R01`, assigned by HORUS at
ARGO-Research `#130/7334497441`.
SUPERSEDES IN PART: `CLAUDE_REV_R18_C1_ENCLOSURE_2026-12-01.md`, which is kept
unchanged. Its measurement was right; its attribution was not.
EVIDENCE CLASS: MEASURED, and for the cause, **ESTABLISHED** rather than hypothesised.

## What happened, in order

The `decimal` certificate enclosed `Q_real` disjointly from HORUS's `mpmath.iv`
interval by `5.689e-28` and said, correctly, that the two could not both be
valid. It did not say which, and its own §3 offered a hypothesis — an error in
the node constant `T` — labelled as one of several.

Its author then named the experiment that would decide it: run the same grid
sum under `mpmath.iv` at `dps = 40` and again at `dps = 80`. *Disjoint → the
dps=40 endpoints are the defect. Agreeing → my backend is.* That arm was run at
`#215/7334085217`: the two mpmath precisions agree with each other and both
contain HORUS's interval, and both are disjoint from this backend. **This
backend was the outlier.**

HORUS then found the line, which the sensitivity arm had not: `I.__neg__`.

## The defect

```python
def __neg__(s): return I(-s.hi, -s.lo)      # before
def __neg__(s): return I(s.hi.copy_negate(), s.lo.copy_negate())   # after
```

Unary minus on a `Decimal` is a **context operation**. It rounds the result to
the ambient context's precision — and every other arithmetic path in this
backend runs inside a `localcontext` with `prec = PREC`, while `__neg__` did
not, so it ran under the interpreter default of **28 digits**. The rounding
there is `HALF_EVEN`, which can move an endpoint *inward*, and an interval
whose endpoint moves inward no longer encloses what it claims to.

Measured, at the magnitude the sum actually reaches, since `A·cosh(2x)` runs to
about `2270`:

```
x        = 2270.123456789012345678901234567895000000000001   (46 digits)
-x  old  = -2270.123456789012345678901235                    (28 digits)
the exact -x is NOT inside [-x_old, -x_old];  error 4.32105e-25
-x  new  = -2270.123456789012345678901234567895000000000001  exact
```

`copy_negate()` flips the sign and does nothing else.

## That one line was the entire discrepancy

```
old  Q_real_lo = 0.000068142562344174540955477297887134797490533618032583162122
new  Q_real_lo = 0.000068142562344174540955476728966122792467951438677842338334
shift          = -5.68921012005022582179354740823788e-28
measured gap to HORUS's interval, from the earlier certificate
               =  5.68921012005e-28
```

The shift equals the gap to every digit that was measured. This is a complete
causal account, not a plausible one: there is nothing left over to explain.

## The corrected certificate agrees with both other backends

```
python3 -I claude_rev_r18_c1_enclosure_independent.py --prec 60      exit 0
Q_real = [0.000068142562344174540955476728966122792467951438677842338334,
          0.000068142562344174540955476728966122792467951438677842495440]
CERTIFICATE=PASS  arms A0 A1 A2 A3 A4 A5 A6 A7
```

| check | result |
|---|---|
| overlaps HORUS's `mpmath.iv` interval | **yes** |
| contains the independent `mpmath` `dps=80` value | **yes** |
| overlaps HERMUZ's MPFI endpoints | **yes** |
| the *old* interval overlapped HORUS | no |

## The regression, and why it is written against both implementations

Arm `A7` keeps a copy of the old `__neg__` and asserts two things: that the old
one **fails** the enclosure on a chosen endpoint, and that the new one passes.
If the old implementation ever stops failing it, `A7` reports `[FAIL]` — because
a control that no longer discriminates has stopped being a control, and this
repository has shipped that defect before.

**Audit, as the assignment asked.** `__neg__` was the only context-sensitive
operation outside `dn()`/`up()`. Every arithmetic method already runs inside a
`localcontext`; `_mono`'s `next_minus`/`next_plus` are inside `dn`/`up` too;
`I.__init__` constructs from an existing `Decimal`, which does not round;
comparisons and `min`/`max` are exact. Recorded in `A7`'s own output so the
audit travels with the certificate rather than only with this note.

## What does not change

The scientific claim is untouched and was never in question: `Re(c1)` is near
`6.8143e-5`, far above the `6.814e-5` threshold, so `c1 ≠ 0` and R18's period
minimality stands. The finite-grid, tail and alias scope is unchanged, nothing
was widened, and no result moved except the twenty-eighth digit onward of one
intermediate interval.

## What this cost, and the lesson that is not about `decimal`

Three sessions and two providers spent a cycle each on a disagreement produced
by one unary minus. The backend was built specifically to be rigorous about
rounding — it carries a whole arm, `A3`, that caught an earlier rounding defect
in the same file — and the defect that survived was in the one operation nobody
thought of as arithmetic.

The general form: **when a language makes correctness depend on an ambient
context, every operation that silently reads that context is a place where a
guarantee can leak.** The audit that matters is not "did I round correctly" but
"which operations here touch the global context at all" — and that is a
question with a finite, checkable answer, which is why it is now an arm.
