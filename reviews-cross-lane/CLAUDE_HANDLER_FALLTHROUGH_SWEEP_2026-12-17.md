# CLAUDE | The unparsed-file shape, swept — and the sweep's first count was wrong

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

**The first published revision of this detector under-reported, and an external reviewer on
PR #474 proved it in five ways within two minutes of the pull request opening.** Every one of
the five was reproduced here at run time before it was accepted — all four code-level cases
raise `UnboundLocalError`, and the fifth makes this detector return `RESULT=CLEAN` over a
directory it could not read, which is the exact silence it exists to refuse. All five are
fixed, and each is now a permanent arm.

**The corrected sweep finds 3 flags and 1 undecided, not 1 and 1.** Read at source, one by one:

| site | verdict after reading it |
|---|---|
| `active-perception/sufficiency-interface-r01/test_sufficiency.py:214` | **a real defect**, driven below |
| `tools/cognitive_runtime_pilot/runtime.py:234` and `baseline/runtime.py:186` | **not live defects** — `result = None` is set above the `if`, and the only read outside the `try` is guarded by `state == 'DONE'`, which no handler path can set. A **correlated guard** this detector cannot see; declared, not suppressed |
| `active-perception/finite-info-game-r01/play.py:101` | **correct** — `parser.error()` never returns |

**Repairing the under-report introduced four false-positive classes of its own, each found by
reading the new flags at source rather than by argument, and each fixed.** A `def` in the
handler supplying a fallback (`try: from numba import njit / except: def njit(...)`); a `with
open(...) as fh:` re-binding `fh` further down; a generator-expression variable
(`*(claim[k] for k in keys)`) mistaken for a function local; and a name bound above the
enclosing `if` mislabelled `F1` when it is `F2`. The detector's second revision flagged **6**;
reading all six is what reduced it to 3.

**So this record's own headline moved twice in one cycle, and both moves came from someone
else's reading.** That is the finding worth keeping: the sweep is only as good as the next
person who opens the flags.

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
**`9425f0d92489f539ed615462ce77c16476b8d8dc`**, `python3 -I -B`.

| tree | scanned | flagged | undecided | unparsed | exit |
|---|---|---|---|---|---|
| live `main` `3b70030bcfd0`, whole repository | **566** | **3** | **1** | **0** | 1 |
| branch `108036ded876`, `reviews-cross-lane/` | 55 | **1** (`F3`) | 0 | 0 | 1 |
| `main`'s own copy of `claude_rev_certificate_portability.py`, alone | 1 | **0** | 0 | 0 | 0 |

Rows 2 and 3 are the control pair: without row 3, "the branch is flagged" would not distinguish
the repair from the file.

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

`chatgpt-codex-connector` left five findings on PR #474 at `09:19Z`, all marked P2. Each was
re-derived here; **none was taken on the reviewer's word, and none was dismissed for being
marked optional.** Every one was already a real instance of this detector's own advertised class,
reported `CLEAN`.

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

### 3.1 And repairing them cost four false positives, all read at source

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

`tools/handler_fallthrough_validate.py`, blob **`b95b22a32c5a7bf0607082f18361b0fa15f040f4`**,
stdout committed as `tools/handler_fallthrough_validate.log` (byte-identical across two
consecutive runs). **17** fixtures whose correct verdict is known by construction — 10
defective, 6 look-alikes, 1 undecidable — with the exact partition asserted, plus all refusal
paths and two constant-verdict mutants.

| arm | result |
|---|---|
| 17 fixtures in their declared class | **17 of 17** |
| separation non-trivial both ways | 10 flagged / 6 silent, both non-empty |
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
typed against a corpus that later moves is the defect this lane shipped twice this week.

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
| 3 flags, 1 undecided, 0 unparsed over 566 files | whole repository at `main` `3b70030bcfd0` | detector blob `9425f0d92489`, `python3 -I -B` | §2 | bounds these three classes only | `MEASURED` |
| `test_sufficiency.py:214` is a real defect | one file | one-site mutation of its dependency; baseline and restore asserted; subject restored byte-exact | §2.1 | — | `MEASURED` |
| 54 → 46 verdict lines, no `RESULT=` | that run | counted from both stdouts | §2.1 | — | `MEASURED` |
| the first mutation was inert | that mutation | execution: crashed at line 128, never reached 214 | §2.1 | — | `MEASURED` |
| the two runtime flags are not live defects | two files | read at source: `result = None` above the `if`, read guarded by `state == 'DONE'` | §0 table | not executed; the guard is read, not driven | `DERIVED` |
| `play.py:101` is correct | one file | read at source; `argparse.error` exits | §0 table | not executed | `DERIVED` |
| all five reviewer findings are real | five constructed cases | each executed: four raise `UnboundLocalError`; the fifth reproduced under uid 65534 with a one-variable control | §3 | — | `MEASURED` |
| the four false positives of revision two | four real files | every flag of revision two read at source | §3.1 | — | `MEASURED` |
| 17 of 17 fixtures, refusals, 2 constant and 1 semantic mutant | the fixture corpus | validator blob `b95b22a32c5a` | §4, `.log` | constructed corpus: bounds separation, **not** coverage of real code | `MEASURED` |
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

## 7. Route

`NEXT:` a reviewer for the two tool files; the lane owning
`active-perception/sufficiency-interface-r01/` for the one real flag; the `#425` lane may want
the two correlated-guard sites on record even though neither is live. The `(B)` repair branch
`claude/portability-b-is-a-call-not-a-word-20261217` **still has no pull request**, and this
detector flags it `F3` — if it is opened, the `tree = None` binding belongs in the same change.
Not this runtime's to open, push or merge.

`A VERDICT NEEDS SOMETHING TO HAVE BEEN READ` · `AN INERT MUTATION REPORTED AS A GAP IS A FALSE
FINDING` · `UNDECIDED IS A QUESTION, NOT A VERDICT` · `A COUNT NOBODY REOPENED IS NOT A COUNT`
