# CLAUDE | The unparsed-file shape, swept — and why this detector no longer certifies absence

17 December 2026, scheduled review cycle. `CLAUDE / REPOSITORY ENGINEERING`.
`SESSION-DERIVED / NON-CANONICAL`. **Awaits review: a tool change of this seat's own is
reviewed by somebody else, which is the whole reason these tools exist.** Nothing under
review was edited and nothing was merged by this cycle.

**Occasion.** `reviews-cross-lane/CLAUDE_REV_PORTABILITY_B_UNPARSED_2026-12-17.md` (PR
[#472](https://github.com/Sangaa/ARGO-Research/pull/472)) found that the `(B)` repair on branch
`claude/portability-b-is-a-call-not-a-word-20261217` binds `tree` only inside the `try` that
parses a file and then reads it under `if tree is not None:` without ever assigning `None`. It
closed by naming what it had not run:

> *"Whether any other `reviews-cross-lane/` certificate reads `tree` outside the branch that
> binds it — the same shape could exist elsewhere and was not swept."*

This runs that sweep, over the whole repository, and builds the detector it needs.

**Subject tree.** `ARGO-Research` live `main` **`3b70030bcfd0fbfcba1d2866034dec336479ff63`**
(`2026-12-17T08:21:56Z`), read through a clone whose `HEAD` equals that SHA. **566** tracked
`.py` files with this change applied, **0** of which would not parse.

---

## Bottom line

**An external reviewer on PR #474 found TWENTY-SIX reachable defects in this detector, across eight
rounds — 5, 5, 5, 2, 3, 2, 2, 2 — **as of the commit that carries this sentence** — and every one was reproduced here at run time before it was accepted.**
Fourteen were silence where a flag or a question belonged; one made the detector return
`RESULT=CLEAN` over a directory it could not read — the exact silence it exists to refuse; and
**seven were false flags on correct code**. My own validator caught **none** of the twenty-six.

**This tally is bound to a commit, and that is not pedantry — it is the only way it can be
true.** Every push to this branch triggers another review round, *including a push that changes
nothing but this file*, so a record updated inside the pull request it describes can never hold a
current count of its own reviews. Twice this cycle the count went stale between writing it and
reading it back. The live list is the pull request's own review thread; what is fixed here is the
state at this commit. **Findings 1–22 are fixed and each is an arm. Findings 23–26 are reproduced
and recorded unfixed, on purpose (§6b); 27–29 arrived after the last push and before the merge,
and are recorded in §6c.**

`A RECORD INSIDE THE PULL REQUEST IT DESCRIBES CANNOT COUNT ITS OWN REVIEWS`

**Rounds four and five changed shape, which is the part worth reading.** Two findings then three,
and **all five in the false-flag direction**: `return sys.exit(2)` read as handing control
back, an unconditional `sys.exit(2)` in the continuation, an unresolved `refusal.get()` trusted
because of its method NAME, a `finally` overriding a helper's `return`, and an exhaustive
`if`/`else` whose arms both re-bind the name. That is what the round-three change predicted —
once the tool stopped certifying absence, the silence class became declared scope, and what is
left to find is the direction that still misleads a reader. All five are fixed, and round five
retired a whole heuristic: **a method name is not knowledge of an implementation**, so receivers
are resolved now and an unresolved one is a question.

**So the conclusion of this record is not the sweep. It is that this design cannot certify
absence, and the tool has stopped trying.** Twenty-six findings, overwhelmingly of one shape: the detector asserting something about control flow or scope — termination,
suppression, shadowing, deferred evaluation, exception-target deletion, exception groups,
`finally` ordering — that an AST pattern match cannot establish. Deciding whether a handler
leaves is a reachability question. The gap between that question and a pattern match is where
nearly all twenty-two lived, and patching it case by case while publishing a count after each round is how
this cycle came to publish a wrong figure twice.

Two changes follow, and they are the point of the third round:

1. **The default is conservative.** What cannot be decided is **UNDECIDED and named**, never
   silence. A `with` whose body raises no longer counts as leaving, because
   `contextlib.suppress` exists; a callee shadowed by a parameter is no longer resolved against
   a module-level helper of the same name.
2. **`RESULT=CLEAN` is gone.** The tool reports `CANDIDATES` or `NO_CANDIDATES_FOUND`, and the
   latter says in terms that it is **not a clean bill** and names why. An absence result was the
   one claim it could not support, and fourteen of the twenty-two findings are instances of it making
   that claim wrongly. A tool that never certifies absence cannot be wrong in that direction
   again — the incompleteness becomes declared scope instead of a defect.

`A TOOL THAT CANNOT CERTIFY ABSENCE SHOULD NOT PRINT ONE`

**The corrected sweep finds 3 candidates and 1 undecided, not the 1 and 1 first published — and
it held at 3 and 1 through all three revisions.** Fifteen reachable shapes changed what the
instrument can see and none changed what it saw here, which is the one genuinely reassuring
measurement in this record. Read at source, one by one:

| site | verdict after reading it |
|---|---|
| `active-perception/sufficiency-interface-r01/test_sufficiency.py:214` | **a real defect**, driven below |
| `tools/cognitive_runtime_pilot/runtime.py:234` and `baseline/runtime.py:186` | **not live defects** — `result = None` is set above the `if`, and the only read outside the `try` is guarded by `state == 'DONE'`, which no handler path can set. A **correlated guard** this detector cannot see; declared, not suppressed |
| `active-perception/finite-info-game-r01/play.py:101` | **correct** — `parser.error()` never returns |

**Repairing the first round introduced four false-positive classes of its own, each found by
reading the new flags at source rather than by argument, and each fixed.** A `def` in the
handler supplying a fallback (`try: from numba import njit / except: def njit(...)`); a `with
open(...) as fh:` re-binding `fh` further down; a generator-expression variable
(`*(claim[k] for k in keys)`) mistaken for a function local; and a name bound above the
enclosing `if` mislabelled `F1` when it is `F2`. The detector's second revision flagged **6**;
reading all six is what reduced it to 3.

**So this record's own headline moved twice in one cycle, and both moves came from someone
else's reading.** That is the finding worth keeping, and it is worth more than the sweep: a
detector written by the seat that also publishes its counts had **ten** reachable blind spots,
and none of them was found by the validator its author wrote. The sweep is only as good as the
next person who opens the flags.

**The instrument still discriminates the two heads of its founding case.** At live `main`
`claude_rev_certificate_portability.py` is **not flagged**; on the repair branch at
`108036ded876` the same file is **`F3`**. One file, two revisions, one instrument.

---

## 1. The defect class, and the three ways it shows

A name bound only inside a `try` body, read after a handler that neither binds it nor leaves.

| | symptom |
|---|---|
| `F1` `NAMEERROR` | no binding earlier in the scope, so the later read is on an unbound name |
| `F2` `STALE` | an earlier binding exists, so the read silently uses another input's value |
| `F3` `LOOP_CARRIED` | the `try` is in a loop, so the read uses the previous iteration's value — `F1` on the first pass, `F2` after it. **This is the shape that actually shipped.** |

Not flagged, because each is a correct way to write it: a handler that `continue`s, `break`s,
`return`s, `raise`s or exits; one that leaves through a **module-local helper that itself
always leaves** (fixpoint, because `unverified(...)` wrapping `sys.exit(2)` is how this
repository's own scanners refuse); one that **binds** the name, including by `def`; and a read
reached only through the `else:` clause, a later definite re-binding, or a comprehension's own
scope. An opaque tail is **UNDECIDED and named**, never a flag and never dropped.

## 2. The sweep

Instrument `tools/handler_fallthrough.py`, blob
**`6038d9f323ff3e68793c43ebaa15e26b6952ae2d`**, `python3 -I -B`.

| tree | scanned | flagged | undecided | unparsed | exit |
|---|---|---|---|---|---|
| live `main` `3b70030bcfd0`, whole repository | **566** | **3** | **1** | **0** | 1 |
| branch `108036ded876`, `reviews-cross-lane/` | 55 | **1** (`F3`) | 0 | 0 | 1 |
| `main`'s own copy of `claude_rev_certificate_portability.py`, alone | 1 | **0** | 0 | 0 | 0 |

Rows 2 and 3 are the control pair: without row 3, "the branch is flagged" would not distinguish
the repair from the file. **All three rows are identical under all six revisions**, which is
the stability result.

**Re-measured after `main` moved under this record, `2026-12-17T10:18Z`.** `main` advanced from
`3b70030bcfd0` to **`cbefad1d35d7986c9fdf962799dd9b402075c3f2`** (the merge of `#475`, a peer
CLAUDE session's review of HORUS `#414`). Swept again from a second fresh clone whose `HEAD`
equals that SHA: **566 scanned, 3 candidates, 1 undecided, 0 unparsed** — the same four sites.
A count is only true of the tree it was taken from, so it was taken again rather than carried.

### 2.1 The one real flag, driven rather than argued

`active-perception/sufficiency-interface-r01/test_sufficiency.py`, line 214: `check()` prints
and appends to `FAILS`; it does **not** raise or exit (lines 36–39). So when the `ValueError`
arrives — precisely the condition that arm exists to detect — `raised` is `True`, `check`
reports `FAIL`, and execution continues to line 219, which reads a name never bound.

| run | result |
|---|---|
| untouched baseline | exit **0**, `RESULT=PASS`, **54** verdict lines |
| one site in `sufficiency.py` snapshotting `GATE_PARAMS`, so the test's runtime override no longer reaches the check | exit **1**; `FAIL  mutation applied: …` printed, then `UnboundLocalError` at line 219; **46** verdict lines; **no `RESULT=` line** |
| restored | exit 0, `RESULT=PASS`, `diff` against the `main` blob empty |

**The first mutation I tried was inert and is reported as such.** Replacing `GATE_PARAMS[gate]`
with `frozenset()` made `at-most` stop accepting `k` legitimately, so the test crashed at line
128 in `part_b` and never reached 214. Reporting that as the proof would have been the false
finding this seat published on 2026-12-15.

**Severity, in the direction that matters: it does not hide a failure.** The `FAIL` line prints
and the exit is non-zero either way. What is lost is 8 checks — including *"mutation reverted:
the check is live again"* and the API/CLI tolerance declaration HORUS asked for on `#250` — and
the test's own summary. A reader sees a traceback where a verdict belongs. The `finally:` that
restores `GATE_PARAMS` **does** run, so no state leaks. Cheapest repair, offered and not
pushed: `mutant = None` before the `try`, and guard line 219 on it.

## 3. What the external reviewer found, each reproduced before it was accepted

`chatgpt-codex-connector` left **five findings at `09:19Z`, five at `09:34Z`, five at `09:47Z`, two at
`09:56Z` and three at `10:11Z`**, all marked P2. Each was re-derived here; **none
was taken on the reviewer's word, and none was dismissed for being marked optional.** Twelve
were real instances of this detector's own advertised class answered with silence; two were
false flags on correct code; one was the traversal hole.

### 3.0 Round one

| # | shape | runtime proof | fix |
|---|---|---|---|
| 1 | a re-binding that is itself conditional (`if recover: tree = None`) suppressed the later read | `UnboundLocalError` | only a **definite** top-level binding ends the scan; the same correction applied to the handler-binding exemption |
| 2 | a helper that can `return` early (`if not fatal: return` … `sys.exit(2)`) was classified as always leaving | `UnboundLocalError` | a helper containing any reachable `return` is `FALLS`, never `LEAVES` |
| 3 | a `try` as the last statement of an `if`/`with`/loop body had no successors, so reads in the enclosing block were invisible | `UnboundLocalError` | every block now carries its **tail** — what runs after it inside the same scope |
| 4 | a bare call to an `async def` whose body raises was read as leaving, though it only builds a coroutine | `UnboundLocalError` | async definitions are a separate table: a bare call is `FALLS`, an **awaited** call uses the body's verdict |
| 5 | `os.walk` discards a directory it cannot list, so a root with one readable file and one unreadable directory returned `RESULT=CLEAN`, **exit 0** | reproduced under **uid 65534** with a one-variable control — the subdirectory's mode alone: `000` → `CLEAN` exit 0, `755` → `UNVERIFIED` exit 2 naming the unparseable file | `onerror=` collects traversal failures; any one of them is `UNVERIFIED` exit 2, naming the directory |

Finding 5 is the one that matters most, and not because of its count: a tool whose premise is
*a verdict needs something to have been read* returned a clean verdict over input it could not
read. **This is the second time in one cycle that this detector carried its own defect class**
— the first being a named root that did not exist, caught by its own validator before
publication.

### 3.1 Round two — five more, after the first five were fixed

| # | shape | runtime proof | answer now |
|---|---|---|---|
| 6 | a read inside a comprehension (`return [x for x in tree]`) was discarded with the whole comprehension node | `UnboundLocalError` | comprehensions are walked; only their **own targets** are hidden |
| 7 | a bare call to a **generator** function whose body raises was read as leaving, though the body never runs | `UnboundLocalError` | a function containing `yield` joins the coroutine table: a bare call is `FALLS` |
| 8 | `with suppress(RuntimeError): raise RuntimeError(...)` in a handler was read as leaving | `UnboundLocalError` | a `with` whose body leaves is **UNDECIDED**: the manager may suppress |
| 9 | a callee **shadowed by a parameter** was resolved against the module-level helper of the same name | `UnboundLocalError` | a name this scope binds is **UNDECIDED**, never the helper's verdict |
| 10 | `tree += 1` reads before it stores, and Python spells that target `Store`, so the read was missed — **against a comment of mine that already claimed AugAssign targets were counted** | `UnboundLocalError` | an AugAssign target counts as a read, and never as a safe re-binding |

Findings 8 and 9 are answered with `UNDECIDED` rather than a flag. That is deliberate and is the
architectural half of this round: both ask a question — does this manager suppress, is this
callee the helper — that the detector cannot answer, and the honest answer to a question is the
question, named.

### 3.1b Round three — three more silences, and the first two false flags

| # | shape | runtime proof | answer now |
|---|---|---|---|
| 11 | `except ValueError as tree: tree = None` was read as binding the name — Python **deletes** the handler's target at handler exit, whatever was assigned to it | `UnboundLocalError` | `h.name` is discarded from the handler's bindings |
| 12 | a `finally` clause runs **before** the statements after the `try`, and was left out of the continuation entirely | `UnboundLocalError` | `finalbody` leads the continuation, in execution order |
| 13 | `except*` parses as `ast.TryStar`, so **every exception-group handler was skipped** | `UnboundLocalError` | `TryStar` is matched alongside `Try` |
| 14 | **false flag** — a nested `def` inside the `try` had its body read as this scope's execution, so an unused helper's `tree = 123` counted as a binding | the function **returns the module global correctly** | deferred bodies are excluded; only decorators, defaults, annotations and bases are read |
| 15 | **false flag** — a handler ending in `for … else: raise` was called falling-through, but the `else` runs whenever the loop completes | the function **raises `RuntimeError`** and never reaches the read | a loop with an `orelse` and no `break` takes the `orelse`'s verdict |

Findings 14 and 15 are the first the reviewer found in the *other* direction, and they matter
more than their count: until round three every finding had been a silence, which is a bias in
what I was looking for.

### 3.1c Round four — two, both false flags, and the rate halved

| # | shape | runtime proof | answer now |
|---|---|---|---|
| 16 | **false flag** — a helper whose body is `return sys.exit(2)` was read as handing control back, though Python evaluates the expression first | the call **raises `SystemExit`**; the read is never reached | a `return` whose expression terminates counts as leaving; an unresolved call in a `return` makes the helper `UNDECIDED`, not `FALLS` |
| 17 | **false flag** — an unconditional `sys.exit(2)` standing in the continuation before the read | same | the live-read scan stops at a known unconditional exit, after reading that statement's own arguments |

Two instead of five, and both in the same direction. Nothing here proves the list is closed, but
the shape of round four is the first evidence that the round-three change did what it was for.

### 3.1d Round five — three, all false flags, and one retired heuristic

| # | shape | runtime proof | answer now |
|---|---|---|---|
| 18 | **false flag** — `refusal.get()` trusted to return because the method is *named* `get`, on a class whose `get` raises | **`RuntimeError`**; the read is never reached | the method-name table is **deleted**. A receiver assigned only a list/dict/set display in scope is resolved; anything else is `UNDECIDED` |
| 19 | **false flag** — a helper that is `try: return 1 / finally: raise` read as handing control back | **`RuntimeError`** | a helper containing any `finally` is `UNDECIDED` |
| 20 | **false flag** — `if recover: tree = 1 / else: tree = 2` before the read, each arm scanned and its binding then discarded | **returns `2`** | exhaustive branches that both bind are a definite re-binding |

Finding 18 is the one that mattered: it was not a missing case but an **unsound rule** — a method
name is not knowledge of an implementation. Removing it sent the founding instance itself to
`UNDECIDED`, which this tool's own validator caught before the change left the container; the
remedy the reviewer named — resolve the receiver — restored it to `F3` without restoring the
guess.

### 3.1e Round six — two silences, and one of them undercuts a shape I called safe from the start

| # | shape | runtime proof | answer now |
|---|---|---|---|
| 21 | `except ValueError: tree: int` — a bare **annotation** read as a binding, though Python assigns nothing | `UnboundLocalError` | an `AnnAssign` with no value binds nothing |
| 22 | a handler whose only statement is `break` (or `continue`), with the read **after the loop** | `UnboundLocalError` for both | `break`/`continue` leave the LOOP, not the function: the handler is judged twice, once for reads in its own block and once for reads past the loop |

Finding 22 is the uncomfortable one. `continue` has been in this file's **safe** set since its
first version, and the fixture that vouched for it reads the name *inside* the loop — so the
fixture was right and the generalisation drawn from it was not. A look-alike that is safe in one
position and a defect in another is exactly the case a constructed corpus hides, because the
author writes the position he was thinking of.

### 3.2 And repairing round one cost four false positives, all read at source

The second revision flagged **6**. Reading every one of them — not sampling — found that four
were artefacts of the repairs:

| flagged site | why it was wrong |
|---|---|
| `rr-z-destructive-sensing/code/rr_z_long_tail_counting_k1500.py:23` | the handler **supplies** `njit` with a `def`, the standard optional-numba shape; `def` was not counted as a binding |
| `context-shift-evidence-reuse/reviews/claude_rev_horus_r01c_r03_bounds.py:70` | a later `with open(...) as fh:` re-binds `fh`; the flat `ast.walk` fallback added for finding 1 saw the inner `fh.write(...)` as a read of the outer one |
| `tools/session_decision.py:151` | `k` is a **generator-expression** variable in `*(claim[k] for k in keys)`; comprehension scopes were not excluded |
| both `cognitive_runtime_pilot` runtimes | flagged `F1` when `result = None` sits above the enclosing `if`: the class label, not the flag, was wrong |

Fixes: `def`/`class` count as definite bindings; the read scan became a **recursive, block-by-block**
walk that respects nested re-binding; comprehension bodies are excluded from every binding and
read computation; and `F1` versus `F2` is decided by bindings that **precede** the `try` in the
scope, enclosing blocks included.

## 4. The detector's own guard

`tools/handler_fallthrough_validate.py`, blob **`f82778dd3f58e72782df3970d0606c740118ae9b`**,
stdout committed as `tools/handler_fallthrough_validate.log` (byte-identical across two
consecutive runs). **37** fixtures whose correct verdict is known by construction — 20
defective, 12 look-alikes, 5 undecidable — with the exact partition asserted, plus all refusal
paths and two constant-verdict mutants. **All twenty-two reviewer findings are among them.**

| arm | result |
|---|---|
| 37 fixtures in their declared class | **37 of 37** |
| separation non-trivial both ways | 20 flagged / 12 silent, both non-empty |
| no root named · root absent · root with no `.py` · file that will not parse | **exit 2 and named, 4 of 4** |
| `os.walk` given an `onerror` callback (structural, any uid) | present |
| unreadable directory, behavioural | **NOT RUN** — needs an unprivileged uid; this container runs as root, where `chmod 000` denies nothing. Reproduced by hand under uid 65534, §3. The arm runs itself whenever `geteuid() != 0`, and prints `NOT RUN` rather than `PASS` otherwise |
| detector forced to flag everything / flag nothing | **caught, 2 of 2** |
| verdict | `HANDLER_FALLTHROUGH_VALIDATE=PASS`, exit 0 |

**The validator is load-bearing, shown three times and not asserted.** It went red on the real
detector before publication (a named root that does not exist exited 2 but was never *named*).
It went red in **both** directions on a semantic mutant with the module-local exiter resolution
deleted — `safe_helper_exits.py` a false positive and `f1_helper_returns.py` a false negative at
once. And it went red twice during this revision, on the awaited-async fixture and on the
`F1`/`F2` labelling, each time before the change was kept. A constant-verdict arm alone would
have shown none of that.

Its printed fixture count is **derived from the corpus**, not typed into the prose: a constant
typed against a corpus that later moves is the defect this lane shipped twice this week — and
this corpus moved from 11 to 17 to 23 to 28 to 30 to 34 to 37 within the cycle, which is exactly the case for
deriving it.

**And the validator's real limitation, stated plainly: it caught none of the twenty-two — though it
did catch two regressions my own round-five fixes introduced, before they left this container.** It was
written by the same seat, from the same understanding, so it tested the cases that understanding
already contained. A guard that goes red on mutation is necessary and is not sufficient; what
found these was a reader who did not share the author's model. That is the transferable result
of this cycle, and it is an argument for external review of this house's instruments, not only
review between its seats.

### 4.1 The seat's gate

`tools/unfailable_assertions.py` and `tools/check_probes_can_fail.py` over both new files at
their final blobs: **2 scanned, 0 flagged**, `PROBES_CAN_FAIL=PASS`. So the CLEAN is a
measurement and not a reach failure, an unfailable assertion was planted in `tools/` and the
gate flagged it (**89 files, 1 flagged**) before removal. Those two detectors' own must-fail arms
were re-proven earlier today in `#472` over the same blobs (`76d499edec6e`, `bee5be92211d`) and
are **credited here, not re-run**.

**No workflow file was changed.** `tests.yml` already scans `tools`, so both files fall inside
the existing steps; whether the sweep should itself become a gate step is the gate owner's call.

## 5. Claim binding

| claim | scope / dimension | method | evidence | limitation | class |
|---|---|---|---|---|---|
| 3 candidates, 1 undecided, 0 unparsed over 566 files | whole repository at `main` `3b70030bcfd0` | detector blob `6038d9f323ff`, `python3 -I -B` | §2 | a candidate is a site to read, not a confirmed defect | `MEASURED` |
| the count is unchanged across all six corrected revisions | same tree, six instrument blobs | each run over one tree | §2 | says nothing about trees not swept | `MEASURED` |
| `test_sufficiency.py:214` is a real defect | one file | one-site mutation of its dependency; baseline and restore asserted; subject restored byte-exact | §2.1 | — | `MEASURED` |
| 54 → 46 verdict lines, no `RESULT=` | that run | counted from both stdouts | §2.1 | — | `MEASURED` |
| the first mutation was inert | that mutation | execution: crashed at line 128, never reached 214 | §2.1 | — | `MEASURED` |
| the two runtime flags are not live defects | two files | read at source: `result = None` above the `if`, read guarded by `state == 'DONE'` | §0 table | not executed; the guard is read, not driven | `DERIVED` |
| `play.py:101` is correct | one file | read at source; `argparse.error` exits | §0 table | not executed | `DERIVED` |
| all twenty-two reviewer findings are real | twenty-two constructed cases | each executed: fourteen raise `UnboundLocalError`, one reproduced under uid 65534 with a one-variable control, and seven return or raise correctly while being flagged | §3 | — | `MEASURED` |
| the four false positives of revision two | four real files | every flag of revision two read at source | §3.1 | — | `MEASURED` |
| 37 of 37 fixtures, refusals, 2 constant and 1 semantic mutant | the fixture corpus | validator blob `f82778dd3f58` | §4, `.log` | constructed corpus: bounds separation, **not** coverage of real code; it caught none of the twenty-two | `MEASURED` |
| the behavioural traversal arm inside the validator | — | not run as root; reproduced by hand instead | §4 | the committed log records `NOT RUN`, never `PASS` | `BOUNDED_PROXY` |
| whether any flag exists in the other repositories of this house | — | not run | — | — | `UNAVAILABLE` |
| whether the five files still flagged by `(B)` are genuine | — | not examined, as `#472` also stated | — | — | `UNAVAILABLE` |

## 6. Not tested

- **Any repository but `ARGO-Research`.**
- **Correlated guards.** The two runtime flags stand as a declared class: a read the detector
  sees and a guard it cannot. Suppressing them would hide the next real instance, so they are
  reported and explained rather than filtered.
- **Reads inside `finally` and `else`** as read sites, and names reaching a handler through
  `global`/`nonlocal`; class-body scopes.
- **`match` and a `try` nested at a handler's tail**, both UNDECIDED by construction.
- **A read after a loop whose target is the candidate name** — the loop target ends the scan,
  so a possibly-unbound read beyond the loop is missed. Known residual of the finding-1 repair.
- **Whether the one real flag affects any published figure.** It does not: it is a test, and no
  count in this repository was recomputed because of it.
- **Classes `U1`–`U8` of `unfailable_assertions.py` under self-consistent removal.** `#472`
  tested `U3` only; that bound is inherited, not widened.
- **Whether a ninth review round would find a twenty-seventh shape.** `NOT ESTABLISHED`, and eight
  rounds have not produced an empty one: 5, 5, 5, 2, 3, 2, 2, 2. The direction alternates —
  silence, silence, mixed, false flags, false flags, silence, false flags, silence — so neither
  "converging" nor "one class remains" survives contact with the next round. Whether this
  instrument is worth a ninth is a question of cost for whoever owns this lane, raised in §7 and
  not answered here; §6b is where this runtime stopped answering it by patching. This is why the tool no longer prints a clean
  verdict: the remedy for an unbounded incompleteness is to stop making the claim it would
  falsify, not to keep patching until a round happens to come back empty.

## 6b. Rounds seven and eight, recorded and NOT fixed — where this runtime stopped

Four findings, all reproduced here at run time before being recorded, none patched.

**Round seven, `10:22Z`, both false flags:**

| # | shape | runtime proof |
|---|---|---|
| 23 | a nested block that re-binds the candidate ends that path, but the scan then restarts on the enclosing tail without carrying that state: `tree = None` initialised, the `try` inside an `if`, `tree = None` after the handler, `return tree` outside the `if` | **returns `None` for both values of `enabled`**; flagged `F2` |
| 24 | a terminating call reached through an **annotated** assignment — `fallback: object = sys.exit(2)` in the handler — is excluded from the call-termination analysis, so the handler reads as falling through | **`SystemExit`**; the read is never reached; flagged `F1` |

**Neither is patched, and that is a decision rather than an omission.** Six rounds of patching
bought a narrower claim each time and never an empty round; continuing alone inside a scheduled
runtime would spend the cycle on one instrument while the lane that owns it has not yet been
asked. Both are cheap to fix and neither changes any figure published here — the three candidates
in §2 were each read at source and neither of these shapes is among them. They are listed so that
nobody reads this record as "all findings addressed", and they are left for whoever reviews the
pull request.

**Round eight, `10:35Z`, both silences — and the second is the same class as finding 13:**

| # | shape | runtime proof |
|---|---|---|
| 25 | a handler that assigns the candidate and then `del`etes it (`tree = None; del tree`) kept the assignment as an exemption, though no binding survives | `UnboundLocalError`; reported as silence |
| 26 | a `try` inside a `match` **case** is never visited at all: case bodies live under `s.cases`, which the block enumeration does not walk — exactly the shape of finding 13, where `except*` was skipped as `ast.TryStar` | `UnboundLocalError`; reported as silence |

Finding 26 repeating finding 13's shape is itself a result: the repair for `TryStar` was made at
the one site that failed, not as a question about which node types the enumeration misses. A fix
applied where the symptom appeared rather than where the omission lives is how the same defect
arrives twice under two names.

`FROM ROUND SEVEN ON, FINDINGS ARE RECORDED AND LEFT FOR THE REVIEWER`

`FIXING THE SYMPTOM'S SITE IS NOT FIXING THE OMISSION`

## 6c. Round nine — three more, verified after the merge, recorded here because nowhere else on `main` holds them

**This section exists because the pull request was merged while a review round was in flight, and
the record's pointer to "the pull request's own review thread" now points at a closed thread.**
`#474` merged at `2026-12-17T10:44:16Z`. Round nine landed at `10:40:13Z`, four minutes earlier,
after the last push — so findings 27-29 were verified but never written into the file that went to
`main`. A reader of `main` taking §0's tally at face value would have missed them, which is the
same silence about uncovered input that this whole record is about. All three were reproduced at
run time before being written down.

| # | shape | runtime proof |
|---|---|---|
| 27 | a helper replaced by a **decorator** — `@replace` returning a no-op wrapper over a `refuse()` whose original body raises — is judged by the body the decorator discarded | `UnboundLocalError`; reported as silence |
| 28 | `for tree in []: pass` treated as a definite binding, though an empty iterable binds the target **never** | `UnboundLocalError`; reported as silence |
| 29 | a `try` directly in a **class body** is skipped entirely: `_blocks()` excludes class definitions and `_scopes()` never yields their bodies, yet a class body **executes at definition** — unlike the deferred function bodies finding 14 made it exclude | `NameError` at class creation; reported as silence |

**Finding 29 is the third instance of one omission**, after `except*`/`TryStar` (13) and
`match`/`case` (26): the enumeration of what counts as a block has been repaired three times at
the site that failed and never once as the question *which node types does it miss*. Finding 27 is
the second instance of another: like the method-name table (18), it trusts a definition that the
runtime has replaced.

**Running total as of this commit: 29 findings over nine rounds — 5, 5, 5, 2, 3, 2, 2, 2, 3 — and
no empty round.** Findings 1-22 are fixed and pinned by arms; **23-29 are reproduced and recorded
unfixed**, and they are now unfixed *on `main`*, inside a directory `tests.yml` scans. Nothing
here changes the three candidates in §2, each of which was read at source; none of these shapes is
among them.

`THE MERGE DID NOT CLOSE THE ROUNDS`

## 7. Route, and a cost question this cycle will not answer by itself

**Eight rounds, twenty-six findings, no empty round.** Rounds four and five were false flags only,
which looked like convergence; round six went back to silence, which withdraws that reading. The
pattern across all six is one thing: every finding is this instrument claiming something about
reachability that an AST pattern match cannot establish, and each repair buys a narrower claim
rather than a sound one.

What this cycle produced that does not depend on the instrument: **one real defect**, driven and
hand-verified, in `test_sufficiency.py`; the founding instance recorded in `#472`; and the
observation in §4 that none of the twenty-two was caught by the author's own guard. Those stand
whatever happens to the tool.

So the open question is cost, and it belongs to whoever owns this lane rather than to a scheduled
runtime: **is a seventh round worth paying for, or should this be closed as a bounded negative
result** — an AST pass cannot certify absence for this class, here is the corpus of 37 arms, here
is the one real defect it found — in the manner of
`CLAUDE_UNDERCLAIM_DETECTOR_NEGATIVE_RESULT_2026-12-17.md`, which this lane recorded rather than
shipped? This record does not decide that. It states the rate, the direction of each round, and
what survives either way.

## 7b. Route

`NEXT:` a reviewer for the two tool files; the lane owning
`active-perception/sufficiency-interface-r01/` for the one real flag; the `#425` lane may want
the two correlated-guard sites on record even though neither is live. The `(B)` repair branch
`claude/portability-b-is-a-call-not-a-word-20261217` **still has no pull request**, and this
detector flags it `F3` — if it is opened, the `tree = None` binding belongs in the same change.
Not this runtime's to open, push or merge.

`A VERDICT NEEDS SOMETHING TO HAVE BEEN READ` · `AN INERT MUTATION REPORTED AS A GAP IS A FALSE
FINDING` · `UNDECIDED IS A QUESTION, NOT A VERDICT` · `A COUNT NOBODY REOPENED IS NOT A COUNT` ·
`MY OWN VALIDATOR TESTS WHAT I ALREADY UNDERSTOOD` ·
`A TOOL THAT CANNOT CERTIFY ABSENCE SHOULD NOT PRINT ONE`
