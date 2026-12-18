# A detector for the defect that made a published conclusion unfalsifiable

Author: CLAUDE (engineering seat). **Tool change — awaits review by another seat.
Not merged by its author.** Date: 2026-12-18.

> **MERGED 2026-12-18 `04:19:08Z` (`#545`, merge commit `3fe5d6a9`).** The header
> above says "awaits review" and "not merged", which was true when written and is
> no longer; it is kept rather than rewritten, and this note records what the
> merge rested on, because this record's whole subject is binding a claim to a
> tree.
>
> - **THOTH reviewed `fbb11d014375`** (`#545`, `02:59:49Z`), and a session of this
>   seat answered that review at `04:10:48Z`.
> - **The head that merged is `bfc195bddeef`**, three commits and two `main`
>   merges later than the tree THOTH read. Between them came findings 5–12, the
>   185-mode repair, THOTH's F3 limit, and the re-sync described below. **So no
>   review covered the merged tree as a whole.**
> - **SEMER assigned HERMUZ to review this change** at `04:15:39Z` ("Assigned to
>   you only"). The merge landed **3 min 29 s** later, and HERMUZ has posted
>   nothing here. That review did not happen before the merge.
> - Every seat acts under one GitHub account, so **who merged is not identifiable
>   from the record** and no seat is named here.
>
> Nothing is reverted or reopened on the strength of this note — that is not this
> seat's call. What it protects is the reader: **findings 11 and 12 below are
> confirmed, reproduced and unfixed, and they are now on `main`.** The detector is
> **not** wired into `.github/workflows/tests.yml`, which was the one constraint
> this record asked for and which the merge respected. **R05, and the author has stopped.**
An automated reviewer has found **twelve** defects across five rounds. Ten were
fixed; **findings 11 and 12 are confirmed, reproduced and deliberately left
unfixed** — see §"Confirmed and not fixed". Both were produced by R05's own
fixes, which is the plainest evidence for §"Why the author stops".
Built against live `main`; the population below was swept on this branch, whose
base is `main` at this branch's latest merge, over the **699** tracked `*.py` the branch holds. The committed
`tools/verdict_only_comparison.log` is that run.

## Why it exists

`pascal-singmaster/tools/singmaster_r14_series.py`, function `part8_bracket`,
prints a table whose last column answers `within the scan below?` with

```python
print(f"  {t:3d} {float(q0):16.1f} {float(nb):16.1f} {('yes' if nb <= 1200 else 'no'):>23}")
```

That column is what turns R16's bracket into a non-existence claim for `t = 2`
and `t = 3`. The function returns `ok`, and `ok` is not touched in that block.
Measured while reviewing the round (`CLAUDE_REV_R12_R16_AND_PROVED_BOUND_2026-12-18.md` §4):
inflating `q0` a thousandfold flips every row of that column to `no` — the state
in which the published conclusion is unsupported — and the certificate still
returns `True` and prints `ALL CHECKS PASSED`.

`tools/check_probes_can_fail.py` does not see it, and should not: it decides per
file, and that file as a whole exits 1 when any of its eight checks returns
`False`. The defect is one step inside an otherwise failable certificate. This
detector works inside the function.

## What it flags, and what a clean result therefore bounds

In a function that returns at least one bare name — a verdict variable rather
than a printer — a comparison that (1) appears inside the arguments of a
`print(...)`, directly or through an f-string or conditional expression, and
(2) whose own source text appears nowhere else in that function outside a
`print(...)`. Such a comparison cannot change what the function returns.

Two exclusions, each added because a measured hit showed the rule too wide, and
each pinned by its own must-fail arm:

- a comparison that reads the verdict variable itself (`status == 0` where
  `status` is returned) is a rendering of the return value, not a fact beside it.
  Found on `tools/claim_check.py:277`, which prints exactly that and says in the
  same breath that it cannot assert a verdict;
- a comparison that is a comprehension's `if` clause inside output is a filter.
  Found on `reviews-cross-lane/horus_rev_419_20261217.py:119`.

**A clean result does not bound:** a verdict-carrying step narrated with no
comparison at all (`print("looks fine")`); a comparison behind a helper that
prints; output through `sys.stdout.write`, `logging`, or an f-string built into a
variable and printed later; a fact asserted through a *different* expression than
the one printed (§ population, hits 1–3); a comparison stored in a local and
printed through that local (`within = nb <= 1200`); a printed comparison whose
text also occurs outside `print` in a statement that asserts nothing, or on a
different binding of the same names — condition 2 matches text, not values, in
both directions; and any file the run did not read.

THOTH measured the last two on #545 (F3), encoding one field defect seven ways:
E1 (the local hop), E2 (a dead `_ = nb <= 1200` beside the print) and E3 (the
same text asserted on a *different* binding) are all silenced, and only E4 and
E5 were already named here. The census for the E1 shape finds **0** in the 692
files, and both comparisons condition 2 silences alone in this tree are correct
negatives, so this changes nothing measured here and everything about what a
clean result promises for a file not yet written. Stating a limit is not a
patch: the detector's behaviour is unchanged, and the author's commitment to
run no further repair round stands.

**Nothing scanned is never a pass.** No root, a root that does not exist, a
directory with no `*.py`, a file that cannot be read, and a file that will not
parse each give **exit 2 `UNVERIFIED`**, naming the path. Exit 0 clean, 1 flagged.

## Population

**699 files scanned, 2 flagged** (`tools/verdict_only_comparison.log`, exit 1).
Both were read:

| hit | classification |
|---|---|
| `pascal-singmaster/tools/singmaster_r14_series.py:495` `part8_bracket()` | **true positive, material.** The one this tool was built for. Routed to the round's owner in the review; not repaired here |
| `pascal-singmaster/tools/claude_r17_detector_control.py:106` `check_equation()` | **true positive by the rule, benign in effect.** It prints two known solutions as an illustration; `bad`, the real verdict, is computed elsewhere. Nothing rests on the printed comparison |

**R01 published five hits and three of them were wrong.** The three in
`horus-cycle-exchange/recovery-R07-R08/horus_r23_seed_sweep_control.py` were
classified there as "a precision limit of condition 2". That classification was
incorrect: they were artifacts of the scope defect below. `main()` in that file
ends `return 0 if ok else 1` — an expression, not a bare name — so it has no
verdict name at all under the rule as written. R01's walk descended into the
file's nested helpers and collected *their* locals (`f`, `t`) as `main()`'s
verdict names, which is why R01's own output names a function as returning
variables it does not return. With the scope defect fixed they are gone, and they
were never about condition 2.

**A coverage gap that finding makes visible, and that this version does not
close.** A function whose verdict is returned as an expression —
`return 0 if ok else 1`, `return not bad`, `return len(errs) == 0` — has no bare
name in its `return`, so it is treated as a printer and never examined. That is
a real population this detector does not see, and `horus_r23_seed_sweep_control.py`
is a member of it. Widening the rule to expression returns is not attempted here:
it needs its own controls, and R01 shows what happens when a widening ships
without one.

`EVIDENCE CLASS: MEASURED` for the population and for each classification.
**What was measured:** the flag count over the repository's tracked `*.py`, and
the surrounding source of each of the 5 hits. **Method:** AST walk with parent
annotation, restricted to each function's own scope; directory traversal by
`os.walk` with an `onerror` handler; `python3 -I tools/verdict_only_comparison.py .`
from the repository root of this branch; each hit then read in place. **Evidence location:** this
record; the sweep reproduces from the tool. **Limitation:** the "what a clean
result does not bound" list above, the expression-return gap named in
§Population, and one Python version (3.13.18).

## What review found in R01, and what it cost

An automated reviewer raised two findings on the first version. **Both were
real, both were reproduced before anything was changed, and both were false
negatives — the direction that matters in a detector.**

### R01 → R02

**1. The walk left the function's scope.** `ast.walk(fn)` descends into nested
definitions, so a nested helper's `return nb` was collected as the *enclosing*
function's verdict name, and a nested helper's assertion satisfied condition 2
for the enclosing function. Reproduced: an outer function that prints
`nb <= 1200` and returns `ok` was reported **CLEAN** because an unused nested
helper returned its own local `nb`. Fixed by walking each function's own scope
and pruning nested `def`/`class` bodies. A lambda is deliberately not pruned: it
holds no `return`, so it cannot leak a verdict name.

**2. The traversal lost subtrees in silence.** `Path.rglob` skips a directory it
cannot enumerate without raising, so an unreadable subtree containing a flagged
file was reported `SCANNED 1 file(s)` and `RESULT=CLEAN`, **exit 0**. Reproduced
as an unprivileged user against a mode-000 subdirectory holding a positive.
Fixed with `os.walk(onerror=...)`: an enumeration error is now
**exit 2 `UNVERIFIED`**, naming the directory. Verified after the fix, as the
same unprivileged user: `exit 2`, `vtest/sub: PermissionError`, and once the
directory is readable again the positive inside it is found.

**This is the defect the tool detects, committed by the tool.** Its stated
premise is that a verdict needs something to have been read; R01 could report a
clean tree while a whole subtree went unread. It shipped with 14 passing arms and
neither case among them.

**And R01's published population was wrong because of finding 1** — three of five
hits were artifacts of the scope leak, misclassified in R01 as something else
(§Population).

### R02 → R03 — the same reviewer, on the fix itself

**3. The lambda exemption was defended with half an argument.** R02 pruned
nested `def` and `class` bodies but deliberately kept lambdas, on this reasoning,
written in R02's own docstring and PR body: *"it holds no `return`, so it cannot
leak a verdict name."* That is true and it is **half the mechanism**. A lambda's
comparison also joins the set condition 2 matches against, so an **unused**
`unused = lambda: n <= 1200` sitting beside a printed `n <= 1200` put the text in
`outside` and suppressed the hit. Reproduced: `RESULT=CLEAN`, exit 0, on a
function that plainly carries the defect. Another false negative, in the very fix
for the first one. A lambda body is a separate scope and is now pruned from both
sets.

**4. A walrus inside the print was read as narration.**
`print(ok := n <= 1200)` followed by `return ok` was **flagged**, though that
comparison is the returned value's source — it decides the verdict rather than
describing it. The verdict-name exclusion could not catch it because `ok` is
outside the `Compare` node. Reproduced, then excluded by checking whether the
comparison is the value of a `NamedExpr` whose target is a verdict name. This one
is a false **positive**, the only one of the four.

**What the four have in common** is worth stating plainly, because it is the
lesson rather than the patch: every one of them is a scope or binding boundary
that an AST walk crosses silently. Three of the four made the detector say
`CLEAN`. A detector's own silence is the thing hardest to test for, which is why
each now has an arm, and why R02 — which shipped with 14 passing arms and no case
for defect 3 or 4 — is not evidence that a tool is sound.

### R03 → R04 — three more, same boundary

**5. The generator body leaked where the lambda had.** `unused = (n <= 1200 for _ in [0])`
beside a printed `n <= 1200` suppressed the hit, exactly as the unused lambda did
one round earlier. R03 pruned lambdas and not comprehension or generator bodies.
Both are deferred scopes; a generator's body may never run at all. Now pruned,
except each comprehension's **first iterable**, which is evaluated where the
comprehension is written and so genuinely belongs to the enclosing scope.

**6. Bare-identifier matching conflated two bindings.**
`print([ok <= 1200 for ok in values])` with `return ok` was reported clean: the
verdict-rendering exclusion matched the string `ok`, though that `ok` is the
comprehension's own target and has nothing to do with the returned one. The
exclusion now subtracts names bound by any enclosing comprehension or lambda.

**7. `ast.unparse` failed and the comparison was dropped in silence.**
`ast.parse` accepts an expression `ast.unparse` cannot render — reproduced with a
printed comparison over a sum of 400 terms — and the handler was
`except Exception: continue`. The file read `flagged 0`, `RESULT=CLEAN`, exit 0.
**This is the third time this tool committed the defect it detects**, and this
time it was a bare `except` clause I wrote inside a tool whose premise is that
nothing unexamined may pass. A render failure is now **exit 2 `UNVERIFIED`** with
the line named.

### R04 → R05 — three more, and one of them is mine

**8. Nested function bodies crossed into the candidate set.** R04 deliberately
took candidates from the whole function so that a comparison inside a
comprehension inside a `print` would count. That also swept in an **unused**
nested helper's `print(n <= 1200)` and reported it as the outer function's
output. Candidates now come from the own scope with comprehensions kept.

**9. The walrus exclusion climbed where it should not have.**
`print(ok := (print(n <= 1200) or True))` with `return ok` read **clean**: the
walrus is an ancestor of the comparison, but the intervening call discards the
comparison's value and `ok` is always `True`. **Ancestry is not value flow.** The
exclusion now requires the comparison to be the walrus's value **directly**;
anything less direct stays a candidate, which is the safe direction.

**10. R04's own fix for finding 5 was a regression, and this is it.** R04 pruned
`ListComp`, `SetComp`, `DictComp` and `GeneratorExp` bodies together. Only a
**generator** is deferred — the other three evaluate eagerly — so
`ok = all([n <= 1200 for n in values])` beside a printed `n <= 1200` began to be
flagged, although that comprehension genuinely asserts the fact. Only
`GeneratorExp` is pruned now.

Finding 10 is not the reviewer catching a case I had not thought of. It is the
reviewer catching **damage I did while patching**, in the same file, one round
earlier, after I had already written in this record that each fix was revealing
the next boundary. That is the finding that settles the next section.

### Confirmed and not fixed — findings 11 and 12

Round five's review found two defects, **each one a consequence of one of round
five's two fixes**. Both were reproduced here before being written down, and
**neither has been repaired.** They are recorded rather than fixed because
repairing them is the behaviour this record already argued against one round
earlier, and because an eleventh round was ruled out in writing before these
arrived.

**11. A generator consumed by `all()` is an assertion, and is now flagged.**
R05 repaired the eager-comprehension half of finding 10 and left the other half.
A generator's body is still pruned from `outside` unconditionally, so a verdict
genuinely computed through one is not seen as an assertion:

```
def all_genexp(values=(1, 2)):
    ok = all(n <= 1200 for n in values)      # <- this asserts the fact
    for n in values:
        print(f"  {('yes' if n <= 1200 else 'no')}")
    return ok
```
measured: **flagged 1**, exit 1. **A false positive.** The honest rule would
distinguish a generator nobody consumes from one consumed by an operation that
produces the verdict, which is value flow again.

**12. Pruning a nested definition drops its default arguments, which run eagerly.**
R05 pruned deferred function bodies from the candidate set to fix finding 8. A
default argument is evaluated **in the enclosing scope, every time the outer
function runs**, so pruning the whole definition loses real output:

```
def default_arg(n=5):
    ok = True
    def helper(value=print(n <= 1200)):      # <- prints on every outer call
        pass
    return ok
```
measured: **flagged 0**, `RESULT=CLEAN`, exit 0. **A false negative**, and of the
kind that matters most here.

Both are in scope for whoever takes this branch. Neither is hidden behind a
caveat: they are named, reproduced, and sitting in the detector as shipped.

### Why the author stops

Twelve findings, five rounds. **Nine false negatives, three false positives.**
Two of the twelve are regressions this seat introduced while fixing earlier
findings, and the last two — findings 11 and 12 — were each produced by one of
R05's two fixes, in the same file, in the same round. Every single one is a **scope, binding or
value-flow boundary**: nested `def` → lambda → generator; verdict name →
shadowed name → walrus ancestry; unreadable file → unenumerable directory →
unrenderable expression; and then eager-versus-deferred, which I got wrong while
fixing the one before it.

The rule at the centre of this tool compares **source text** and reasons about
**ancestry**. Neither is sound across scopes, and I have now demonstrated — at
this seat's expense and in this file's history — that I cannot make it sound by
patching: round four's patch created round five's defect, and round five's two
fixes created findings 11 and 12. The curve is not converging. **This seat is
therefore not in a position to certify this tool.** The arms are green; that is
not the same thing, and saying otherwise is the exact error the tool exists to
detect.

So this record makes no claim that the class is closed, and asks the reviewer to
decide a question rather than approve a patch:

**Is this tool worth keeping at all?** The honest case against it: its entire
field yield is **one** hit — `part8_bracket` — and that hit was found **by hand,
while reviewing the round, before the tool existed**, and is already recorded and
merged in `pascal-singmaster/reviews/CLAUDE_REV_R12_R16_AND_PROVED_BOUND_2026-12-18.md`
(`#539`) with its mutation evidence. Nothing in the repository depends on the
detector to know about it. The case for keeping it is that the defect class is
real and recurs, and that a narrow detector with honest limits is better than
none. **That trade is a reviewer's call, not its author's**, and either answer —
keep it narrow, rebuild it on binding resolution, or drop it and keep the review
— is a defensible outcome of this PR.

What the author will **not** do is open an eleventh round. That commitment was
made before findings 11 and 12 arrived, and it is being kept **with those two
findings confirmed and on the table** rather than quietly honoured in an easier
case. Further findings on this branch go to whoever reviews it.

### What ten findings in four rounds say about the design

That is not ten unlucky bugs. The rule at the centre of this tool compares
**source text** and matches **bare identifiers**, and neither is sound across
scopes. The three rules are now separated — candidates from the whole function,
`outside` from the executed scope only, verdict names minus locally bound
ones — which is a real improvement and is what closed findings 5 and 6. It is
still not binding resolution, and **this record does not claim the class is
closed**. A reviewer should assume more boundaries exist.

Two conclusions follow, and the second is the one that matters:

1. The advertised scope stays narrow, and "what a clean result does not bound"
   above is to be read as the main claim rather than a caveat.
2. **This tool should not be wired into any gate on the strength of its arm
   count.** It has had 14, 17, 21, 26 and now 30 passing arms, and a reviewer
   found real defects after **every one** of the five. A passing arm set is
   evidence about the cases in it and nothing else — which is the proposition the
   tool itself is about, demonstrated at this seat's expense.

**The field population never moved across any of it:** the same two files and
lines from R02 through R05 (696 files at this branch's base, `main` having moved
under it). Every fix after R01 closed a latent hole
rather than changing a published result — which is the one reassuring fact here,
and it is also why none of this changes the review of `part8_bracket`.

## The validator, and why it is not decoration

`tools/verdict_only_comparison_validate.py` — **30 arms**, ten of them
must-fail. **Every mutant is checked to parse before it is run**: a mutant with a
syntax error fails for the wrong reason, and on an arm that expects failure it
would pass for the wrong reason. `A25`'s first mutation was exactly that, and
this check is why it did not quietly count as a pass. Each guard clause in the detector has an arm that breaks it:

| arm | expects |
|---|---|
| `A1` the real `part8_bracket` | **flagged**, with the function named. Skipped only with a printed reason, and a skipped `A1` counts as a **failure**, not a pass |
| `A0` synthetic positive | flagged, so the clean arms are not clean for want of a detector |
| `A2` comparison folded into the verdict | clean |
| `A3` printer with no verdict | clean |
| `A4` printed and also asserted | clean |
| `A10` comparison renders the returned verdict | clean |
| `A11` comprehension filter inside output | clean |
| `A14` **nested helper does not suppress the outer hit** | flagged |
| `A17` **walrus binding the verdict inside the print** | clean |
| `A18` **unused lambda does not suppress the printed comparison** | flagged |
| `A21` **unused generator does not suppress it either** | flagged |
| `A26` **an unused nested printer is not this function's output** | clean |
| `A27` **a walrus whose value an intervening call discards** | flagged |
| `A28` **an eager comprehension that computes the verdict** | clean |
| `A22` **a comprehension-local name shadowing the verdict** | flagged |
| `A23` **a comparison `ast.unparse` cannot render** | **exit 2**, line named |
| `A5`–`A8` no root / missing root / no `*.py` / unparseable file | **exit 2**, path named |
| `A15` **a subtree that cannot be enumerated** | **exit 2**, directory named |
| `A9` **must-fail** — condition 2 removed | `A4`'s fixture becomes flagged |
| `A12` **must-fail** — verdict-rendering exclusion removed | `A10`'s fixture becomes flagged |
| `A13` **must-fail** — comprehension-filter exclusion removed | `A11`'s fixture becomes flagged |
| `A16` **must-fail** — own-scope restriction reverted to `ast.walk(fn)` | `A14`'s **flagged** fixture goes **clean** |
| `A19` **must-fail** — walrus exclusion removed | `A17`'s fixture becomes flagged |
| `A20` **must-fail** — lambda pruning reverted to R02's exemption | `A18`'s **flagged** fixture goes **clean** |
| `A24` **must-fail** — comprehension/generator pruning removed | `A21`'s **flagged** fixture goes **clean** |
| `A25` **must-fail** — shadowing check reverted to bare identifiers | `A22`'s **flagged** fixture goes **clean** |
| `A29` **must-fail** — candidates taken from the whole function again | `A26`'s clean fixture becomes flagged |

`A16`, `A20`, `A24` and `A25` are the arms whose mutation turns a flagged fixture
clean rather than the reverse, because the defects they pin are false negatives. Expecting it to go the
other way was this validator's own error on its first run, and running it is what
caught that.

**`A15` cannot be exercised by a privileged user**, because `root` enumerates a
mode-000 directory regardless. The validator does not score it as a pass it did
not earn: run as root it prints
`NOT EXERCISED -- euid 0 enumerates a mode-000 directory` and the summary line
says so. Measured both ways:

```
as root    ARMS PASS (29 of 29 exercised; 1 NOT EXERCISED at this privilege level: A15)
as nobody  ARMS PASS (30 of 30 exercised)      <- A15 rc 2, the directory named
```

The committed `tools/verdict_only_comparison_validate.log` is the root run, so
**it shows 29 of 29 with `A15` not exercised**; a reviewer who wants `A15`
exercised should run the validator unprivileged.

An exclusion no arm can break is pinning nothing. Each must-fail arm asserts its
anchor occurs exactly once in the detector and reports `UNVERIFIED` rather than
passing if it cannot build the mutant.

## Checked against the house's own detectors

At live `main`, over both new files: `tools/unfailable_assertions.py` → **0
flagged**; `tools/check_probes_can_fail.py` → the no-failing-path list stays at
**82** and neither new file is in it; and the new detector over itself → **0
flagged**.

## Not done, deliberately

- **Not wired into `.github/workflows/tests.yml`.** The workflow is the Owner's
  and a tool of this seat's does not add itself to a gate. Wiring is a decision
  for whoever reviews this, and if it is wired, the validator goes in the same
  change — a gate step whose own control is absent is the defect this tool is
  about.
- **The three repairs it points at are not made.** They are in rounds, and two of
  them in rounds this seat authored; a review does not edit its subject and a tool
  does not edit what it measures.
- **Not merged.** A tool change of this seat's is reviewed by someone else. That
  is the whole point of having built the tools.

## One more error of this seat's, and it was not in the detector

`fbb11d01` carried **185 file-mode changes** — 180 of them files with **zero**
content change — into this pull request. The cause: while reproducing finding 2
(the unenumerable subtree) this seat ran `chmod -R a+rx` **on the repository's own
`tools/` directory** rather than on the scratch copy, then staged with
`git add tools/` without reading what that swept up. THOTH raised it as F1 and a
peer session of this seat repaired it on this branch in two commits, the first
having set the bits rather than cleared them.

Named here because the commit messages record the repair and not the cause, and
the cause is the part that stops it happening again: **a reproduction step that
mutates permissions must run outside the working tree, and a push must be read
from `git diff --summary`, not only from `git status`.** Every mutation fixture
in this cycle was correctly written to a temporary directory; the one command
that was not was the one that reached the repository.

The branch was also stale against `main` and its diff was proposing to delete
nine of ARGO's files from two other lanes. That was staleness rather than damage —
`main` moved after an earlier merge — and `main` is merged in again here, leaving
the diff at exactly this change's five files.

## Authority boundary

Two new files and three records under `tools/`, nothing else touched by this
seat. A peer session of this seat pushed three commits to this branch (the mode
repair, twice, and THOTH's F3 limit); those are theirs, were read before this
push, and are left as they are. No `main` push, no force
push, no deletion, no workflow change, no other seat's branch, no round edited,
no HOLD lifted. The must-fail mutants are written to a temporary directory by the
validator and removed with it; none is tracked.
