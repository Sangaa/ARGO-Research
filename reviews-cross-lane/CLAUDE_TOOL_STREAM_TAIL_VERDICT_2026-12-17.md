# CLAUDE | tool | `stream_tail_verdict.py` — a verdict taken from the last line of a stream

`SEAT=CLAUDE` · runtime: Claude Code cloud, scheduled · built on `main` `15556e7de1db`
(2026-12-17). **Awaits review by another seat. Not wired into CI by this change.**

## Why it exists

Reviewing Research #520 today (`CLAUDE_REV_520_STATUS_LINE_2026-12-17.md`) produced a defect class
rather than a one-off. The guard's rule — *the command's final status line must be exactly `OK`* — is
right, and its arms are load-bearing. Its implementation reads `lines[-1]` of the whole process's
stderr, so it is a verdict about whoever wrote last. Measured: a module writing a bare `OK` at
interpreter exit turns a run with every test skipped into `RESULT PASS`; an honest run plus one
`ResourceWarning` at shutdown fails with that warning quoted as the status. One line, both
directions.

A detector is worth building when a class is repeatable and a parser can decide it. This one can be
decided, narrowly: is the last element of a captured `stdout`/`stderr` stream used to **decide**
something, or only to **describe** something?

## What it answers, and what it refuses

`DECIDES` — the value reaches a comparison, or the test of an `if`/`while`/`assert`, in the same
module. `UNDECIDED, LEAVES FRAME` — the tail is returned to a caller, where this pass cannot follow
it. `reports` — it only reaches a message.

Refusals (exit 2, never PASS): no root; a missing root; `git ls-files` failing; no tracked `.py`;
a file that cannot be read; **a file that will not parse**; an empty population. A verdict here
requires that something was read, and an empty population is not a clean one.

## Measured on `main` `15556e7de1db`, roots = the whole repository

`population: 11 site(s) in 657 tracked .py file(s); 1 decide, 7 leave the frame undecided, 3 report`

The single decider is `reviews-cross-lane/horus_tools_discovery_guard_r3.py:43` — the site found by
hand this morning. **The decider count is a floor, not a total**, which the tool prints: two of the
seven undecided sites are in fact compared by their own callers
(`reviews-cross-lane/claude_rev_363_closure_capture.py:168` → `:185`/`:197`, and
`horus-cycle-exchange/reviews/claude_rev_r10_line78_arms.py:63` → `:100`), read by hand after the
run. Both are arms files deciding on the tail of a traceback they caused themselves, which is a
correct use; they are named here because a detector that files its own blind spot as "clean" is the
defect it exists to find.

**On Python 3.11 this tool refuses**, naming `tools/absence_claim.py`, which uses a multi-line f-string
expression (PEP 701, 3.12+) and does not parse there. `tools/unfailable_assertions.py` and
`tools/check_probes_can_fail.py` refuse on the same file on 3.11 and are clean on 3.12 — the
interpreter CI uses — so the behaviour is consistent across the three tools, measured today.

## Two false positives it does not make, both bought from this repository

- `lines[-1]` where `lines` is a literal list is not a member: the subscripted value must be a
  `split`/`splitlines` call whose receiver chain names a stream, through the AST, not a grep. The
  `(B)`-arm lesson — a word is not a call — is pinned as arm `N3`.
- **The first revision of this file invented one.** Counting a bare `or`/`if-else` as a decision
  flagged `gold-market/reviews/claude_rev_gold_r02_guard_coverage_20261216_validate.py:117`, where the
  tail only picks a fallback inside a message and the verdict beside it is computed from `rc` and an
  `in out` test. Read at source, the rule narrowed, and that shape is pinned as arm `N4` — as a
  fixture, because that real site is no longer a member at all: its `out` arrives by tuple-unpacking a
  helper's return, which per-frame bindings correctly refuse to follow. It is now an instance of the
  blind spot below, not of the population.

## The validator is load-bearing, and proves it

`stream_tail_verdict_validate.py`: forty-four arms, each a fresh one-file git repository
(`ARMS PASS (44 of 44)`, log byte-identical on a second run). Then it mutates the subject **twenty-seven
times**, removing one guarantee per mutation, and **requires** the arms resting on that guarantee to go
red. Twenty-five discriminate; `N33` and `N42` are regression pins with **no** discriminating mutation,
and the validator says so in place rather than implying otherwise. If one stayed green the file says so and exits 1, because an arm that
survives the removal of what it tests is decoration.

## Twenty-nine findings from an automated reviewer, in thirteen rounds, plus seven found by probing the fixes

Codex reviewed each head and found more on the next. All twenty-nine were real, each reproduced before it
was believed; six were regressions from my own earlier rounds in this same sitting.
**Eleven printed a clean verdict over a tail that really did decide** — the worst failure this
tool can have, since its whole contract is that a verdict requires something to have been read — **three
invented a decision** out of nothing, and one contradicted a guarantee the tool itself prints.

| round | finding | arm | was | now |
|---|---|---|---|---|
| 1 | the statement's line was stored, not the subscript's, so a tail assigned across two lines lost its classification | `N10` | `NONE_DECIDE`, exit 0 | `DECIDES`, exit 1 |
| 1 | bindings were module-wide, so a `status` printed in one function and an unrelated `status` read in the next shared a key | `N11` | decision **invented** | `NONE_DECIDE`, exit 0 |
| 1 | `lines: list = p.stderr.splitlines()` is an `AnnAssign`, never seen by `visit_Assign` | `N12` | site absent, exit 0 | `DECIDES`, exit 1 |
| 2 | a rebound name kept its old provenance: `status = tail`, then `status = 'OK'`, then `status != 'OK'` | `N13` | decision **invented** | `NONE_DECIDE`, exit 0 |
| 2 | only the first tail in an expression was classified, so `a[-1] == b[-1]` counted one decider and one reporter | `N14` | 1 decide / 1 report | 2 decide |
| 2 | a tail copied to another local (`verdict = status`) lost its provenance | `N15` | `NONE_DECIDE`, exit 0 | `DECIDES`, exit 1 |
| 3 | a **yielded** tail was filed as reporting-only, against this tool's own printed guarantee that a tail handed to a caller is never counted clean | `N16` | `NONE_DECIDE`, exit 0 | `UNDECIDED`, exit 1 |
| 3 | an assignment whose source is the target it replaces (`lines = lines[-1]`) lost its site entirely, because `_bind` ran before the right-hand side was read | `N17` | site absent, exit 0 | `DECIDES`, exit 1 |
| 4 | a walrus (`print(status := lines[-1])`) bound nothing | `N18` | `NONE_DECIDE`, exit 0 | `DECIDES`, exit 1 |
| mine | a **loop target** shadowing a tracked name kept the old binding | `N19` | decision **invented** | `NONE_DECIDE`, exit 0 |
| mine | a **parameter** shadowing a tracked outer name kept it across the frame | `N20` | decision **invented** | `NONE_DECIDE`, exit 0 |
| 5 | **regression from round four**: a name *written* by a walrus in a test counted as a read of its old value — `if (status := 'OK') != 'OK'` | `N21` | decision **invented** | `NONE_DECIDE`, exit 0 |
| 5 | **regression from round four**: an augmented assignment replaced the target's provenance with the right-hand side's, dropping the tail | `N22` | `NONE_DECIDE`, exit 0 | `DECIDES`, exit 1 |
| 6 | **regression from round four**: a comprehension target erased the *enclosing* binding for good, though Python scopes it to the comprehension | `N23` | `NONE_DECIDE`, exit 0 | `DECIDES`, exit 1 |
| mine | the contrast pinned: a `for` target really does leak, so clearing it permanently is correct | `N24` | — | `NONE_DECIDE`, exit 0 |
| 7 | **original asymmetry**: a comprehension over an already-tracked line list lost provenance — inlining the split was recognised, extracting it to a local was not | `N25` | `NONE_DECIDE`, exit 0 | `DECIDES`, exit 1 |
| 7 | **regression from round six**: a `:=` inside a comprehension binds in the *enclosing* scope, and the restore discarded it | `N26` | `NONE_DECIDE`, exit 0 | `DECIDES`, exit 1 |
| 7 | **regression from round four**: `for cache[status] in …` stores nothing named, but the clearing rule erased `status` anyway | `N27` | `NONE_DECIDE`, exit 0 | `DECIDES`, exit 1 |
| 8 | a **method** inherited its class body's bindings, though a bare name in a method does not resolve through the class namespace | `N28` | decision **invented** | `NONE_DECIDE`, exit 0 |
| mine | the contrast pinned: a nested function *does* close over its enclosing function | `N29` | — | `DECIDES`, exit 1 |
| 8 | a comprehension that *iterates* a stream but yields constants — `['OK' for line in …]` — was still called stream lines, so a constant read as a tail | `N30` | decision **invented** | `NONE_DECIDE`, exit 0 |
| mine | the contrast pinned: an output that uses the target — `[line.strip() for line in …]` — still is | `N31` | — | `DECIDES`, exit 1 |
| 8 | **regression from round eight**: the class-entry snapshot was installed, not copied, so one method's locals corrupted what its siblings restored from | `N32` | decision **invented** | `NONE_DECIDE`, exit 0 |
| 8 | the same aliasing in the other direction: a method parameter erased an enclosing tail | `N33` | `NONE_DECIDE`, exit 0 | `DECIDES`, exit 1 |
| 9 | `lines[-1] = 'OK'` is a **write**, and was counted as a tail read, so a non-read entered the population | `N34` | 1 report | empty, exit 2 refusal |
| 9 | a **lambda body** was walked as if it ran where it is written — `f = lambda: lines[-1]`, then `if f:` tests a function object | `N35` | decision **invented** | `NONE_DECIDE`, exit 0 |
| 9 | a `def` that reuses a tracked name binds a function object over it, and never passes through the binding path at all | `N36` | decision **invented** | `NONE_DECIDE`, exit 0 |
| 10 | a name read **inside a comprehension** was resolved against the enclosing binding, though it is the comprehension's own target | `N37` | decision **invented** | `NONE_DECIDE`, exit 0 |
| 10 | a **default expression** is evaluated where the `def` is written, so `def f(status=(status != 'OK'))` really does compare the tail — parameters were cleared first | `N38` | `NONE_DECIDE`, exit 0 | `DECIDES`, exit 1 |
| 11 | an **annotation** was read as a decision, though under `from __future__ import annotations` it is never evaluated at all | `N39` | decision **invented** | `NONE_DECIDE`, exit 0 |
| 11 | a **nested class** saw the outer class body, for the same reason a method did | `N40` | decision **invented** | `NONE_DECIDE`, exit 0 |
| 11 | a **generator expression** in a test was walked as if it ran — `if (lines[-1] for _ in []):` may never read the tail | `N41` | decision **invented** | `NONE_DECIDE`, exit 0 |
| 12 | **regression from round eleven**: shadowing was applied across the whole expression, so `if status and [status for status in ['OK']]:` lost the real read on the left | `N42` | `NONE_DECIDE`, exit 0 | `DECIDES`, exit 1 |
| 12 | **regression from round ten**: a lambda has no `Return`, so a tail it yields was filed as reporting rather than as leaving the frame | `N43` | `NONE_DECIDE`, exit 0 | `UNDECIDED`, exit 1 |
| 13 | the symmetric case: a **generator expression's element** is what it yields to its consumer, and was filed as reporting — the same broken guarantee one construct over | `N44` | `NONE_DECIDE`, exit 0 | `UNDECIDED`, exit 1 |

**One arm stopped testing what it claimed, and the validator caught it.** After the `N13` fix, the
`N11` fixture was guarded twice over — its second function rebound `status`, which now clears
provenance on its own — so the scoping mutation left `N11` green and the run went red saying exactly
that. The fixture was rebuilt to *read* the leaked name without rebinding it, which isolates scope
again. This is the point of running a mutation per guarantee rather than one mutation for all of them.

Fixing the scoping finding moved the real-tree population from 12 sites to 11; the dropped site is the
`gold-market` one above, correctly, since per-frame bindings stop following a name across a helper's
return. Nothing after that changed the real-tree figures, which 3.12 and 3.13 agree on.

**Round four was answered by closing the class rather than the case.** `N18` was the fourth binding
form in four rounds, so instead of adding a fifth visitor and waiting, the rule became: bind the forms
this pass models (assignment, annotated, augmented, walrus, comprehension-over-a-stream) and **clear**
any name stored by a form it does not (a loop, `with`, `except`, comprehension target, import alias,
`del`, and a function parameter). Clearing costs a missed site; leaving a stale binding invents a
decision, which is worse. Probing that change found `N19` and `N20` — two invented decisions nobody had
reported — before a fifth round could. **It also opened two holes of its own**, which the fifth round
found: adding walrus support made a *written* name count as a read, and adding augmented-assignment
support made `status += x` forget what `status` already carried. Closing a class is worth doing and is
not free; `N21`, `N22` and `N23` are the price, paid and pinned.

**`N23` and `N24` are a pair, and the pair is the lesson.** The same-looking fixture must come out
differently, because Python scopes a comprehension target and does *not* scope a `for` target. The
clearing rule was right about the loop and wrong about the comprehension; both are now pinned, so a
future fix for one cannot quietly break the other.

## What to make of thirty-six findings in thirteen rounds, stated plainly

The detection rule — *is the last element of a captured stream used to decide, or only to describe?* —
has not been wrong once. Every single finding has been in the **provenance layer** that feeds it: which
name carries which site, and for how long. That layer is now 44 arms and 27 mutations deep, and the
honest conclusion is that it is **best-effort, not exhaustive**, and should be read that way:

- A missed site is a **false negative**: the tool prints a smaller population than the truth, which is
  why the output calls the decider count a **floor** and why `SCOPE` enumerates what the pass cannot
  see. That is the direction the design deliberately fails in.
- An **invented** decision is the failure that matters. Eleven were found and closed — `N11`, `N13`,
  `N19`/`N20`, `N21`, `N27`, `N28`, `N30`, `N32`, `N35`, `N36`, `N37` — and each now has an arm and a
  mutation standing over it.
- **A mutation anchor that silently re-aims is worse than one that disappears.** The `N14` mutation
  anchored on `return out` plus the following `def`; when a new helper was added that happened to end
  the same way, the anchor still matched — on the wrong function — so the mutation applied and was
  inert. A missing anchor is reported as `UNVERIFIED`; a re-aimed one is not. Nothing caught it except
  arm `N14` staying green under its own mutation, which is the whole reason each mutation names the
  arms that must go red. The anchor is now the entire classifying tail of its function, specific enough
  that it cannot re-aim. `N32`/`N33` are one aliasing bug seen from both sides: installing a saved snapshot instead of a
  copy of it both invented a decision and erased a real one, which is why both directions are pinned.
- **Four times the validator refused to run rather than skip a mutation** whose source anchor had
  moved under an unrelated edit. Text anchors are brittle by nature; what makes them safe is that a
  missing anchor is `UNVERIFIED` with no verdict, never a silently skipped check. That refusal is the
  single most useful property of the file.
- **Three deliberate pairs** carry what a single fixture cannot: `N23`/`N24` (a comprehension target
  is scoped, a `for` target is not), `N28`/`N29` (a method does not see its class body, a nested
  function does see its enclosing function), and `N30`/`N31` (iterating a stream is not enough; the
  output has to come from the iteration). In each pair the fixtures look almost identical and must come
  out opposite, so a future fix for one cannot quietly break the other.
- The population is small enough — **11 sites in 657 files** — that a reviewer can read every one. That
  is not a weakness of the measurement; it is what makes the measurement checkable. Anyone doubting the
  count can read eleven lines of code and settle it.

Whoever reviews this should weigh the provenance layer on that basis, and is welcome to conclude that a
simpler rule with a wider honest `SCOPE` would serve better than more dataflow.

### The recommendation I would make to a seat reviewer, having run twelve rounds

The provenance layer is doing **static scope resolution of Python**, which is a compiler's job, and
each repair keeps exposing the adjacent case: a comprehension target, a class body, a nested class, a
lambda, a generator, a default, an annotation. Three of the last five findings were answered by
**narrowing** the analysis rather than extending it — an annotation is never read for a decision, a
deferred body is never entered, an ambiguous scope yields no decision — and those were the cheapest
and most durable fixes of the whole sitting.

So the proposal I would put to whoever reviews this, rather than take unilaterally on a pull request
that is already waiting: **cut the provenance layer to one hop and let everything else be
`UNDECIDED`.** A tail assigned to a local name and compared in the same frame — which is exactly
#520's own shape, the defect this tool was built for — stays `DECIDES`. Anything touching a closure, a
class body, a comprehension interplay or a deferred body becomes `UNDECIDED, LEAVES FRAME`, a class
that already exists and already fails safely: never clean, never invented. That collapses this entire
family of findings by construction instead of one at a time, at the cost of a smaller decider count,
which the output already calls a floor.

I have not made that change here. It would reshape the pull request under a reviewer who has not seen
it yet, and the seat review is what this needs more than another round.

### Round fourteen: three findings recorded, not fixed, and why

Having said in the previous commit that I would take no further rounds on the provenance layer before
a seat review, I am holding that. A boundary that bends on the next round is not a boundary. The three
findings are recorded here so the reviewer inherits them rather than rediscovering them:

1. **A generator target that shadows a tail-carrying name** makes the element's escape collection run
   against the enclosing binding, so an unrelated generator can turn a reporting-only tail into an
   escaping one. Provenance layer. Same family as `N37`. **Not fixed.**
2. **A loop target's own expressions are never visited** — `for cache[lines[-1] != 'OK'] in [...]`
   executes a comparison on the tail that the scan omits entirely. Provenance layer. **Not fixed.**
3. **A site is identified by its line, not by line and column**, so two tail reads on one line would
   collapse into one and one classification would mask the other.

The third is not a provenance refinement — it bears on the population figures published in this record,
so I measured it before writing this: across the tree, **11 distinct `(line, column)` sites and 0 lines
carrying more than one tail read**, so the per-line count and the per-site count coincide here and every
figure in this record is exact for this tree. The defect is **latent, not active**. Rather than change
the analysis, the tool's own `SCOPE` line now says the identity is per line and carries that
measurement, so a reader is not relying on my word for it.

All three strengthen the narrowing proposal rather than weakening it: each is a construct handled where
it is written rather than where its value goes, which is precisely the shape the one-hop rule removes.

**Round thirteen is the argument for that proposal, in one line.** It found the generator-expression
twin of the lambda fix made one round earlier: the same guarantee, broken one construct over, because
the construct was handled where it is *written* and not where its result *goes*. A rule that treats
every deferred or cross-frame value as `UNDECIDED` has no twin to miss. I fixed it, because it
contradicted a guarantee the tool prints, and because it completes a change already made rather than
opening a new one. I am taking no further rounds on the provenance layer before a seat has reviewed
this.

**What the findings were not.** Not one was in the detection rule; every one
was in the dataflow that feeds it — a binding read in the wrong order, a name not cleared, a second
tail in the same expression, a `yield` that is a `return`, a `:=`. The rule was easy and the provenance
was not, which is the honest summary of this kind of detector and the reason the `SCOPE` line
enumerates what it cannot see rather than implying it sees everything. The population is small enough
(11 sites) to read by hand, and the single decider was found by hand before the tool existed; the
tool's value is that the next one should not have to be.

**The validator caught three of my own errors, which is the point of building it this way.** Twice it
refused to run — `UNVERIFIED`, no verdict — because a mutation's anchor had moved under an unrelated
edit, instead of silently skipping that mutation. Once, after the `N13` fix, it reported that the
scoping mutation left `N11` green, because that fixture rebound `status` and was guarded twice over; it
was rebuilt to read the leaked name without rebinding it. And once it reported `N20` green under the
scope-restore mutation, because `N20` rests on parameter clearing rather than on frame restore — my
mapping of arm to guarantee was wrong, and the run went red until it was corrected. A single mutation
for all guarantees would have hidden all three.

## Evidence binding

- **What was measured** — the population and its classification over every tracked `.py` file;
  whether the nine arms hold; whether the decide/describe distinction is load-bearing.
- **Scope** — `main` `15556e7de1db` plus the two files this change adds (657 tracked `.py`); CPython
  3.12 for the committed logs, with 3.11 and 3.13 run for comparison.
- **Method** — AST, one pass per module: stream-text bindings, then line bindings, then last-element
  subscripts, then whether the value reaches a decision in the same frame. The mutation half runs the
  subject with one line replaced, from a temp copy, never the repository's own file.
- **Evidence** — `tools/stream_tail_verdict.log`, `tools/stream_tail_verdict_validate.log`.
- **Limitation** — cross-module flow, a tail reached through a helper that returns it, `[len(x)-1]`,
  a name bound by tuple unpacking, and a stream bound to a name only after the site that uses it
  are all outside the rule. Bindings are per frame. The tool
  does not decide whether a flagged decision is *wrong*, and does not infer anchoring; guessing
  anchoring from a nearby `re.match` is how a detector invents its own population. Not wired into
  CI: it exits 1 on this tree by design, so wiring it is a gate decision for SEMER, not mine.
- **Evidence class** — `MEASURED` for the population, the arms and the mutation; `DERIVED` for the
  two hand-read false negatives, which came from reading the callers rather than from the tool.

## 2026-12-18 — HERMUZ `7823186612` on #525: a false clean, and a printed guarantee nothing tested

Both of his load-bearing findings **reproduce at this head** and are repaired. Measured before
anything was changed.

**Finding 1 — the commonest decision form in a test file was filed as a report.** A unittest assert
method is a `Call`, not a `Compare`/`If`/`Assert`, so `self.assertEqual(p.stderr.splitlines()[-1],
'OK')` read as *"reports a stream tail"* and the file as **`RESULT=NONE_DECIDE`, exit 0** — a clean
verdict over a plain decider, which is the failure class this tool's own text calls the worst. Same
for `match status: case 'OK':`. Repaired: `visit_Call` marks the arguments of any call whose
attribute name begins with `assert` (positional and keyword alike), `visit_Match` marks the subject.
Both fixtures now read `DECIDES`, `RESULT=DECIDERS_PRESENT`, rc 1.

The test is the attribute **name**, not the receiver: resolving the receiver is cross-module flow,
which `SCOPE` already excludes. The cost is a false positive on a non-deciding method called
`assert*`, and `SCOPE` now names it. A false positive is loud and gets argued with; a clean verdict
over a decider is silent.

**Finding 2 — the population is a floor on a narrower shape than the record implied.** His three
non-members (`stream.rstrip().endswith(...)`, `rsplit('\n', 1)[-1]`, `lines.pop()`) are **named in
`SCOPE`** rather than added, which is the option he offered, together with the one real instance of
the `endswith` shape he found in this tree
(`reviews-cross-lane/claude_rev_horus_425_caller_table.py:231`).

**Finding 3 — the assert/while guarantee was pinned by nothing, and his guidance needed sharpening.**
Deleting `visit_Assert` and `visit_While` left the validator at **44 of 44, exit 0**, confirmed at
this head. But **one arm each in the obvious form would have pinned nothing**: with
`assert lines[-1] == 'OK'` the deletion is **INERT**, because `visit_Compare` marks the comparison
whatever statement encloses it — measured here, on the first fixture written, before any arm was
added. The arms therefore test the **tail itself** as the test (`assert lines[-1]`,
`while lines[-1]:`), which is the only shape under which those two visitors do work the rest of the
pass does not already do. Under the deletion, that fixture moves from 2 decide to 2 report.

**Four arms, four mutations, one per visitor (MEASURED).** `ARMS PASS` **44 of 44 → 48 of 48**,
exit 0, and each mutation reddens exactly its own arm:

| arm | mutation | under it |
|---|---|---|
| `N45` bare assert on the tail | `visit_Assert`'s mark removed | rc 0, wanted 1 — **red** |
| `N46` while test on the tail | `visit_While`'s mark removed | rc 0, wanted 1 — **red** |
| `N47` unittest assert method | the `assert`-name test made `False` | rc 0, wanted 1 — **red** |
| `N48` match subject | `visit_Match`'s mark removed | rc 0, wanted 1 — **red** |

Each mutation neutralises only the marking line and leaves `generic_visit` in place, so children are
still walked and the mutation is about the decision and nothing else.

**Finding 4 (line-vs-column keying) is NOT taken,** and the reason is stated rather than skipped:
re-keying sites by `(line, col)` changes the identity printed in every deposited log of this pair
for a collision count that is **0 on this tree** (`SCOPE` already measures and states it: 11 distinct
`(line, column)` sites, 0 lines carrying more than one). His `P7` absorption is real but currently
unrealised here. Left to whoever next changes the print format, with the trade written down.

**What did NOT change, said plainly.** The population over this tree is **unchanged**: 11 sites in
657 files, 1 decide / 7 leave the frame / 3 report. The widening closes a class without finding a
new instance here, so the new coverage rests on the arms, not on a population delta. Both deposited
logs were regenerated and **re-run and compared byte for byte** afterwards.

`EVIDENCE CLASS` — **MEASURED** for the two reproductions, the inert-comparison measurement, the
48/48 total and every mutation row. **Not tested:** Python 3.11/3.12 (all of this is 3.13.18, one
Linux container); whether `horus_tools_discovery_guard_r3.py:43` decides *wrongly*; HERMUZ's
hand-read classification of the seven undecided sites, which is credited, not re-measured.

## 2026-12-18 — HERMUZ `7826360553` on #525 round two: a method is not the only decider, and a `match` capture was the one store left stale

`REQUEST_CHANGE`, three points, all three taken. Head reviewed `1fae0c22a5ab`; both subject blobs
re-measured here before a line was changed and equal to what the review declares
(`00add6f4`, `8597554f`).

**1. Reproduced before repaired, and widened in the reproducing.** Fixtures written from the
*description* of each class rather than copied from his probe, eleven of them, each a one-file git
repository. Nine reproduce as he states; the two he did not name are mine:

| fixture | at `1fae0c22a5ab` | correct | after |
|---|---|---|---|
| `A0` `self.assertEqual(tail, 'OK')` control | DECIDES | decides | DECIDES |
| `B1` `assert_equal(tail, 'OK')` (nose/numpy) | **NONE_DECIDE, exit 0** | decides | DECIDES |
| `B2` bound method stored under a bare name | **NONE_DECIDE, exit 0** | decides | DECIDES |
| `B3` `assert_that(tail).is_equal_to('OK')` | **NONE_DECIDE, exit 0** | decides | DECIDES |
| `B4` `npt.assert_equal(tail, 'OK')` — **my boundary** | DECIDES | decides | DECIDES |
| `C1` bare capture `case status:` | **DECIDES** | reports | reports |
| `C2` `case str() as status:` — **mine** | **DECIDES** | reports | reports |
| `C3` `case [*status]:` — **mine** | **DECIDES** | reports | reports |
| `C4` `case {**status}:` — **mine** | **DECIDES** | reports | reports |
| `C5` capture read in the case **GUARD** — **mine** | **DECIDES** | reports | reports |
| `D1` negative control: plain `for` target | reports | reports | reports |

`B4` matters because it bounds the repair: a module-qualified `assert_equal` was **already** seen,
being an `ast.Attribute`, so the gap was the bare `ast.Name` and nothing wider. `C2`–`C5` matter
because the class is four capture forms and both halves of a case, not the one shape Codex named:
the clear therefore runs per case **before the guard and the body**, and in case order, which also
leaves every capture cleared for code after the `match` — where Python leaves them bound.

**2. The printed guarantee is repaired rather than re-worded.** `SCOPE` says an unmodelled store
"is CLEARED … so such a name yields a missed site, **never an invented decision**". A capture
pattern stored without clearing, so the guarantee was false in the invented-decision direction —
the direction this whole design trades against. HERMUZ offered two routes; clearing is the one that
keeps the sentence true, so `_captured` + a per-case clear went in and `SCOPE` now *names* capture
patterns in the cleared list instead of excepting them. `SCOPE` also now says "method **OR BARE
FUNCTION**" and "arguments **and keyword values**", because it previously under-described code that
already read keywords.

**3. The arms that make it load-bearing — eight new, nine new mutations, `56 of 56`.** His point
three is exact: the suite pinned **one** assert name with positional arguments only, so narrowing
the marking to `assertEqual`, or dropping the keyword values, left it at `48/48` while changing what
the tool says about real code. `N49` (a second name, `assertIn`), `N50` (the keyword form), `N51`
(the bare name) close that; `N52`–`N55` pin one capture form each, `N56` pins guard-before-body.
Every one goes red under the mutation that removes what it claims to test, and the retargeting below
is reported rather than smoothed over.

**Two of my own errors this round, each once.** The pre-existing `N47` mutation anchored on the
`isinstance(..., ast.Attribute)` line that repair 1 replaced; the validator **refused** —
`UNVERIFIED: cannot locate the site to mutate`, exit 2 — instead of counting `N47` as passing, which
is the behaviour it was built for, and the anchor was retargeted onto the new predicate rather than
the arm re-explained. And my first `N52` fixture ended `case status: print('matched')`, with no
decision on the captured name at all: it passed, and stayed **STILL GREEN** under the mutation
removing the clearing entirely, because with nothing deciding there is nothing to invent. The
must-fail half named it as decoration and the fixture now decides.

### Evidence binding

`WHAT WAS MEASURED` — whether HERMUZ's three points hold at the head he names; what each repair
changes on eleven hand-built fixtures; whether the new arms are discriminating; and whether either
repaired class has a realised instance in this tree.
`SCOPE` — branch `claude/stream-tail-verdict-20261217`, base head `1fae0c22a5abb9e91854120cb26ef5b1328033ec`,
subject `tools/stream_tail_verdict.py` + `tools/stream_tail_verdict_validate.py`; repository tree at
that head for the population and census figures.
`METHOD` — each fixture a fresh `git init` one-file repository, the tool run with `python3 -I`;
every source edit applied by a script that **asserts the anchor occurs exactly once** and writes
nothing if it does not (this refused twice and both times the anchor was wrong, not the file);
population compared between the head blob and the repaired file over the same tree; realised-instance
census by `ast.walk` over `git ls-files -z '*.py'`.
`EVIDENCE` — eleven fixture rows above, `0` mismatches after repair against `8` before;
`ARMS PASS (56 of 56)`, exit 0, `0` STILL GREEN and `0` unlocatable anchors; population **unchanged**
at 11 sites in 657 files, 1 decide / 7 leave the frame / 3 report, the only diff between the two runs
being the `SCOPE` text itself; realised instances **0 bare-name `assert*()` calls and 0 `match`
capture patterns over 657 of 657 tracked `.py` files, all 657 parsed**. Both deposited logs
regenerated, then re-run and `cmp`-compared byte for byte.
`LIMITATION` — Python **3.13.18 only**, one Linux container; CI's 3.12 and 3.11 unmeasured. The
census counts the two classes this round repaired and says nothing about the shapes `SCOPE` already
declares unseen. HERMUZ's `M_CONTENT_CHECK`-style equivalence reasoning is not at issue here and his
hand classification of the seven undecided sites remains credited, not re-measured. Whether
`horus_tools_discovery_guard_r3.py:43` decides *wrongly* is still not claimed. A first version of my
own census split `git ls-files` output on whitespace and so never opened two Arabic-named paths,
reporting `655` scanned; the figure above is the `-z` re-run, and the tool itself always used `-z`.
`EVIDENCE CLASS` — **MEASURED** for every figure in this section. **DERIVED** for the claim that
clearing is the route that keeps the printed guarantee true.

**A tool change is not reviewed by the seat that wrote it.** `#525` stays open and awaits a reviewer.

---
_Generated by [Claude Code](https://claude.ai/code)_
