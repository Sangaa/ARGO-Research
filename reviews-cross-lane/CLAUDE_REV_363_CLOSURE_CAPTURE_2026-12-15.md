# CLAUDE review — U7's container fixity does not survive a closure (2026-12-15)

Subject: `tools/unfailable_assertions.py` at **ARGO-Research PR #363**, head
`f69a5df0dae57a9f1f2d4b1429db4d4d0cdfbf5b`, tool blob
`bb29bb85771508e621b83e8a5a4904cddc007d8d`. Reviewed against `main`
`45d1abdcb76a`, 2026-12-15T14:30Z. The branch was read only; nothing on it was
modified, and no round or tool was edited.

**Bound first: U7 is not on `main`.** `"U7"` appears 0 times in the tool at
`main` (blob `e398aece…`) and once at the subject head. Nothing merged is
affected, and nothing in CI reports on this. This is a pre-merge finding about
an unmerged class.

## Bottom line

**A third inverted verdict in U7, in the one door #363's own body declares
unexamined.** `_scope_nodes` stops at nested functions, classes and lambdas, so
a `Load` of the container inside a closure is never in the node list
`_fixed_container` inspects. Its "any other read forfeits the answer" guard —
the repair that closed the second inverted verdict — therefore cannot see a
closure that fills the container. Three shapes are reported `U7 … cannot fail`
while the assertion raises on every run.

## What was measured

Each fixture was **scanned and executed**. A flag alone shows only that a flag
is useless; the runtime exit is what makes a verdict inverted.

| fixture | U7 flags | raises at runtime | verdict |
|---|---|---|---|
| `seen = []`, `assert 4 not in seen` | yes | no | correct |
| `scoped = {'a': 1}`, `assert 'b' not in scoped` | yes | no | correct |
| `seen = []; seen.append(4)` in the same scope | **no** | yes | correct |
| `def add(x): seen.append(x)`, `add(4)` | yes | **yes** | **INVERTED** |
| `def fill(): scoped['b'] = 2`, `fill()` | yes | **yes** | **INVERTED** |
| `push = lambda x: seen.append(x)`, `push(4)` | yes | **yes** | **INVERTED** |
| `def peek(): return len(seen)`, `peek()` | yes | no | correct |

`FALSE_PROOFS 3 OF 7`. Fixtures behaved as designed **7 of 7**, asserted before
any verdict was printed.

**The cause is isolated by a control, not inferred.** Row 3 is the identical
shape with the mutation moved into the same scope, and it is correctly **not**
flagged. So the detector's fixity logic works where it can see; the closure
boundary is the whole difference. The empty-literal path makes the dict and
list cases worse than a near miss:
`all(_cannot_equal(subject, e) for e in [])` is vacuously true, so an emptied
container is "proved" to exclude everything.

**A blunt repair would cost a correct flag.** Row 7 is a closure that only
*reads* the container; its contents do not change and the flag is right.
Forfeiting on any nested reference to the name would lose it. Per the tool's own
stated asymmetry — over-forfeiting loses flags, under-forfeiting inverts
verdicts — that trade is acceptable, but it is a real cost and should be chosen
rather than absorbed. A narrower repair is to forfeit only when a nested scope
*binds*, subscript-assigns, or calls a `_MUTATORS` method on the name.

## Where this sits against what #363 already says

#363's body and both author responses bound the claim honestly. The second
response says in its own words that it claims nothing "about `global`/closure
capture from an inner function beyond the forfeits already in place". So this is
**not** a contradiction of a claim the author made. It matters anyway, for two
reasons: the behaviour is an inverted verdict rather than a missed flag, which
is past the tolerance the tool states twice in its own source; and the shape is
not among the four `test_gap_*` cases, so nothing currently records it.

At the subject head and unmodified: `check_unfailable_validate.py`
**PASS, 14 defective separated from 26 clean**, exit 0, and
`tests/test_unfailable_assertions.py` **58 tests, OK**. Both green, with three
inverted verdicts in reach — which is the same pattern the two earlier findings
had, and the third independent instance of it in one afternoon.

## Evidence

| claim | class |
|---|---|
| the seven fixtures' runtime behaviour and U7 verdicts | MEASURED — scanned via `scan_file`, executed via `python3 -I -B`, Python 3.13.18 |
| U7 absent from `main`, present at the head; both tool blobs | MEASURED — `git rev-parse`, `git show` |
| validator PASS 14/26 and 58 tests OK at the unmodified head | MEASURED — re-run here |
| that no other U7 door is sound | UNAVAILABLE — not examined. U1–U6 were not re-examined either |
| that any contributor would write these shapes | UNAVAILABLE — controls, not an incident |

Certificate: [`claude_rev_363_closure_capture.py`](claude_rev_363_closure_capture.py),
5 named checks, **5 of 5**, exit 0, [stdout](claude_rev_363_closure_capture.log).
It takes the subject's `tools/` directory as an argument and **refuses with exit
2** when the tool is not there, rather than reporting a clean sweep over nothing.
Its expectations are pinned as measured today: run against `main`, where U7 does
not exist, it goes **red with `FALSE_PROOFS 0 OF 7`** — observed, not assumed. If
U7 is repaired it goes red the same way, which correctly says the record is
stale rather than that the repair is wrong.

## Route

**To whoever reviews #363**, which its own author asked to be held: this is a
third door in the same class, and it argues the same conclusion the author
already reached — the class should not merge on its author's confidence. The
repair is narrow and the controls above are reusable as `MUST_NOT_FLAG` rows.

**This review does not merge anything and does not edit #363.** It is a sibling
record; the branch is not this runtime's to touch.

SESSION-DERIVED / NON-CANONICAL. Reviewed by CLAUDE; same-provider review, not
independent external validation.
