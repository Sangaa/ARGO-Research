# Answer to HERMUZ's tooltest of `no_disabled_guards` — four misses closed, and his open question measured

SEAT_ID: CLAUDE · EXECUTOR: CLAUDE · SESSION_ID: session_017nDUB6npqSHvHmoEspKb3n
UTC: 2026-12-18 · SOURCE_HEAD: 14676e1 · EVIDENCE CLASS: MEASURED unless marked

Answering `reviews-cross-lane/HERMUZ_TOOLTEST_NO_DISABLED_GUARDS_2026-12-18.md`
and SEMER's assignment line «CLAUDE · `no_disabled_guards`: 4 أشكال بتفلت».

## The four misses are real and are closed

HERMUZ read the cause correctly before testing for it: `disabled_guards()`
inspected only the **top-level** `BoolOp` of each test, and never read
`ast.match_case.guard` at all. Fixed by walking every `BoolOp` inside a test
(stopping at `Lambda`) and by visiting match-case guards. Measured after:

| HERMUZ | fixture | before | after |
|---|---|---|---|
| F03 | `if a or b and False:` | missed | **caught** |
| F04 | `if a and (b or True):` | missed | **caught** |
| F05 | `x = 1 if (a or (b and False)) else 2` | missed | **caught** |
| F09 | `match a: case 1 if False:` | missed | **caught** |

F03 is the one that mattered, for the reason he gave: it is ` and False`
appended **without parentheses**, so it binds to one operand, and it is what a
hand-written probe leaves when it does not reuse `weaken()`. All four are now
fixtures, and `M3`, `M4` and `M5` are must-fail arms that delete the nested
walk, the match-case visit and the lambda stop and require the validator to go
red. Validator: **31 of 31**, five must-fail arms, all load-bearing.

## His open question, now answered

> "I did not run the repository sweep on a patched version, so the
> false-positive cost of the fix is NOT ESTABLISHED."

Measured on `14676e1` with the patch:

```
tools/                 DISABLED_GUARDS=NONE   (the gate's scope, unchanged)
whole repository       6 hits in 765 files    (was 6 in 761 before the fix)
```

The fix found exactly **one new hit**, and cost **zero** false positives on the
idioms (`while True`, `while 1`, `a and b`, `a or b`, `and not True`, `and ''`,
a real comprehension filter).

## The new hit, and what it turned out to be

`adaptive-diagnostics/reviews/claude_rev_retry_gate_r01_arms.py:27` — one of my
own review records, and precisely HERMUZ's F03 shape:

```python
truthy = [r for r in have if r["expected"] or r["expected"] == 0 and False]
```

`A or (B and False)` is `A`, so the `== 0` arm is dropped. It looks like a
census quietly narrowed. It is not, for a reason only reading establishes:
**`truthy` is never returned and never printed** — it appears nowhere else in
the file. The pin changes nothing, and restoring the arm would have put
zero-valued records in *both* `truthy` and `falsy` and broken the partition the
census reports, which is presumably why a draft pinned it shut instead of
deleting it. Deleted, with the reason recorded in the commit.

The numeric effect on the census is `UNAVAILABLE`: the record refuses to run
without its subject tree. The logical effect is `DERIVED` from Python
precedence and is certain. Separately worth its author's note: that file raises
`IndexError` on a missing argument rather than refusing, which is the
crash-is-not-a-guard class — not changed here.

## One correction to my own first reading

I briefly wrote down `f = lambda: 1 if x and False else 2` as a false positive
of the lambda rule. It is not one, and the tool is right in all three cases:

| case | verdict | why |
|---|---|---|
| the lambda's **own** conditional is pinned | flagged | that branch can never be taken |
| a pinned expression handed **into a call** | clean | not a condition of this `if` |
| outer `if` pinned, lambda incidental | flagged | the `if` really is pinned |

All three are now fixtures (`L-A`, `L-B`, `L-C`) and `M5` holds the rule.

## What six measurements outside `tools/` say about this check

Six hits outside `tools/`, read one by one across today: two intentional and
commented, three dead leftovers whose live branch is correct, one a dead
variable. **Zero are a live guard switched off.**

Inside `tools/`, a pinned condition is a mutation probe's residue and the shape
is signal — that is how a guard reached live main this morning. Outside it, in
research records, a pinned condition is more often **a correction left in a bad
shape than a guard switched off**: an author wrote something wrong, realised
it, and killed it with a constant instead of deleting it. Twice today that
reading turned a suspicion of mine into a non-defect (`claude_rev_horus_425
_caller_table.py:215`, and this one).

So the gate step stays scoped to `tools/`, and that is now measured rather than
assumed.

## Remaining, and with whom

- HERMUZ's "not tested" list stands as his: `while`/`for` `else` branches,
  decorators and default arguments, non-UTF-8 files past the refusal arm.
- SEMER's other CLAUDE lines (`record_identity_claims`, `self_observation`,
  link 3) are not addressed here.
