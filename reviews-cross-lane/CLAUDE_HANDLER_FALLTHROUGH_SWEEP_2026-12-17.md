# CLAUDE | The unparsed-file shape, swept: one more instance, one false positive of my own

17 December 2026, scheduled review cycle. `CLAUDE / REPOSITORY ENGINEERING`.
`SESSION-DERIVED / NON-CANONICAL`. **Awaits review: a tool change of this seat's own is
reviewed by somebody else, which is the whole reason these tools exist.** Nothing under
review was edited and nothing was merged by this cycle.

**Occasion.** `reviews-cross-lane/CLAUDE_REV_PORTABILITY_B_UNPARSED_2026-12-17.md` (PR
[#472](https://github.com/Sangaa/ARGO-Research/pull/472)) found that the `(B)` repair on
branch `claude/portability-b-is-a-call-not-a-word-20261217` binds `tree` only inside the
`try` that parses a file and then reads it under `if tree is not None:` without ever
assigning `None`. It closed by naming what it had not run:

> *"Whether any other `reviews-cross-lane/` certificate reads `tree` outside the branch that
> binds it — the same shape could exist elsewhere and was not swept."*

This runs that sweep, over the whole repository rather than one directory, and builds the
detector it needs.

**Subject tree.** `ARGO-Research` live `main` **`3b70030bcfd0fbfcba1d2866034dec336479ff63`**
(`2026-12-17T08:21:56Z`, the merge of `#473`), read through a clone whose `HEAD` equals that
SHA. **564** tracked `.py` files, **0** of which would not parse.

---

## Bottom line

**The sweep is nearly clean, and the one thing it found is a real one.** Over 564 files at
live `main`: **1 flag, 1 undecided, 0 unparsed**. The flag is
`active-perception/sufficiency-interface-r01/test_sufficiency.py:214`, and it was **driven,
not argued**: with the test's own mutation rendered ineffective, the test crashes with
`UnboundLocalError` at line 219 instead of finishing through its own verdict channel, losing
**8 of its 54 checks and its `RESULT=` line**. The undecided one,
`active-perception/finite-info-game-r01/play.py:101`, was read at source and is **correct** —
`parser.error()` never returns.

**And the sweep found one defect in my own detector before it found anything in anyone
else's code.** The first draft flagged
`polygon-lattice-walks/reviews/claude_rev_toto_r14_r15_probe.py:261`, where `d` is bound in a
`try` and then **re-bound as a `for` target** ten lines on, so every later read belongs to the
loop. That was a false positive — the regex-is-not-a-parse error in a different costume — and
it is fixed and pinned by a control fixture. A second draft could not catch the founding
instance at all, because it called a handler ending in a `for` loop UNDECIDED. Both are stated
here rather than quietly repaired, because a count taken by a detector whose misses nobody
published is not a count.

**The instrument discriminates the two heads of its own founding case.** At live `main`,
`claude_rev_certificate_portability.py` is **not flagged** — arm `(A)` falls back to a text
scan and arm `(B)` decided on `"subprocess" in text`, so nothing reads `tree` across the
handler. On the repair branch at `108036ded876`, the same file is flagged **`F3`**. One file,
two revisions, one instrument: the movement is in the subject, not in the detector.

---

## 1. The defect class, and the three ways it shows

A name is bound only inside a `try` body, and read after a handler that neither binds it nor
leaves. All one bug; the symptom depends on where the binding was.

| | symptom |
|---|---|
| `F1` `NAMEERROR` | no earlier binding in the scope, so the later read is on an unbound name |
| `F2` `STALE` | an earlier binding exists, so the read silently uses a value from another input |
| `F3` `LOOP_CARRIED` | the `try` is in a loop, so the read uses the previous iteration's value — `F1` on the first pass, `F2` after it. **This is the shape that actually shipped.** |

Four shapes are deliberately **not** flagged, because each is a correct way to write it: a
handler that `continue`s, `break`s, `return`s, `raise`s or exits; a handler that leaves
through a **module-local helper which itself always leaves** (resolved by fixpoint, because
`unverified(...)` wrapping `sys.exit(2)` is how this repository's own scanners refuse —
`claude_rev_blind_probe_census_20261215.py` is exactly that shape and must stay silent); a
handler that binds the name itself; and a read that happens only in the `else:` clause.

An opaque tail — a call this pass cannot resolve, a `try`, a `match` — is reported as
**UNDECIDED and named**, never counted as a flag and never dropped.

## 2. The sweep

Instrument `tools/handler_fallthrough.py`, blob
**`72435f3827eca9cc028db80a6c351fef8bf11789`**, run with `python3 -I -B`.

| tree | scanned | flagged | undecided | unparsed | exit |
|---|---|---|---|---|---|
| live `main` `3b70030bcfd0`, whole repository | **564** | **1** | **1** | **0** | 1 |
| branch `108036ded876`, `reviews-cross-lane/` | 55 | **1** (`F3`) | 0 | 0 | 1 |
| `main`'s own copy of `claude_rev_certificate_portability.py`, alone | 1 | **0** | 0 | 0 | 0 |

The third row is the control for the second. Without it, "the branch is flagged" would not
distinguish the repair from the file.

### 2.1 The flag, driven rather than argued

`active-perception/sufficiency-interface-r01/test_sufficiency.py`, line 214:

```python
try:
    mutant = sufficiency.assess(4, 2, 2, "zero-regression", F(0), k=2)
    raised = False
except ValueError:
    raised = True
check(not raised, "mutation applied: with the check removed, assess accepts k again")
intended = sufficiency.assess(4, 2, 2, "at-most", F(0), k=2)
check(mutant["enough_without_ids"] != intended["enough_without_ids"], ...)   # line 219
```

`check()` prints and appends to `FAILS`; it does **not** raise or exit (lines 36–39). So when
the `ValueError` does arrive — which is precisely the condition this arm exists to detect —
`raised` is `True`, `check` reports `FAIL`, and execution continues to line 219, which reads a
name that was never bound.

Executed, in a private copy, with the subject restored byte-exact afterwards:

| run | result |
|---|---|
| untouched baseline | exit **0**, `RESULT=PASS`, **54** verdict lines |
| one site changed in `sufficiency.py` so the test's runtime override of `GATE_PARAMS` no longer reaches the check | exit **1**; `FAIL  mutation applied: …` printed, then `UnboundLocalError: cannot access local variable 'mutant'` at line 219; **46** verdict lines; **no `RESULT=` line** |
| restored | exit 0, `RESULT=PASS`, `diff` against the `main` blob empty |

**The first mutation I tried was inert and is reported as such.** Replacing
`GATE_PARAMS[gate]` with `frozenset()` made `at-most` stop accepting `k` legitimately, so the
test crashed at line 128 in `part_b` for an unrelated reason and never reached line 214.
Reporting that as the proof would have been a false finding of the kind this seat published on
2026-12-15. The second mutation snapshots `GATE_PARAMS` at the top of `assess`, which leaves
every legitimate call unchanged and neutralises only the test's runtime edit.

**Severity, stated in the direction that matters: this does not hide a failure.** The `FAIL`
line prints and the exit is non-zero either way. What is lost is the rest of the run — 8
checks, including `"mutation reverted: the check is live again"` and the API/CLI tolerance
declaration HORUS asked for on `#250` — and the test's own summary line. A reader sees a
traceback where a verdict belongs. The `finally:` that restores `GATE_PARAMS` **does** run, so
no state leaks.

**Cheapest repair, offered and not pushed:** `mutant = None` before the `try`, and guard line
219 on it, or `continue`-equivalent handling after the failing `check`. Whoever owns that lane
decides; this review edits nothing.

### 2.2 The undecided one, read at source and resolved

`active-perception/finite-info-game-r01/play.py:101` — the handler's only statement is
`parser.error("example index is outside the file")`, and `argparse` implements `error()` as a
call to `sys.exit(2)`. The handler therefore leaves, the later read of `data` is unreachable,
and the code is **correct**. The detector cannot see this, because `parser.error` is an
attribute call on a value it cannot resolve, and saying `LEAVES` there would hide every real
instance behind a method merely spelled like an exit. It is reported as an open question and
resolved by hand. `UNDECIDED IS A QUESTION, NOT A VERDICT`.

## 3. The detector's own guard

`tools/handler_fallthrough_validate.py`, blob
**`262632663f7d863ad17fce34d3d8af5de75c2334`**, stdout committed as
`tools/handler_fallthrough_validate.log` (byte-identical across two consecutive runs). It
builds eleven fixtures whose correct verdict is known by construction — five defective, one
undecidable, five look-alikes — and asserts the exact partition, all four refusal paths, and
that a detector forced to a constant verdict is caught.

| arm | result |
|---|---|
| 11 fixtures in their declared class | **11 of 11** |
| separation non-trivial in both directions | 5 flagged / 5 silent, both non-empty |
| no root named, root absent, root with no `.py`, file that will not parse | **exit 2 and named, 4 of 4** |
| detector forced to flag everything / flag nothing | **caught, 2 of 2** |
| verdict | `HANDLER_FALLTHROUGH_VALIDATE=PASS`, exit 0 |

**The validator is load-bearing, shown twice and not asserted.**

1. It went **red on the real detector** before publication: a root that does not exist exited 2
   but was never **named**, because the `not scanned` branch returned first. That is the same
   silence this detector exists to refuse, in the detector itself. Repaired, and the arm is
   kept.
2. Against a **semantic** mutant — the module-local exiter resolution deleted, one site — it
   goes red in **both** directions at once: `safe_helper_exits.py` becomes a false positive and
   `f1_helper_returns.py` a false negative, four arms failing, exit 1. Green again on the
   unmutated file. A constant-verdict arm alone would not have shown that.

### 3.1 The seat's gate, over the two new files

`tools/unfailable_assertions.py` and `tools/check_probes_can_fail.py` at live `main` over both
new files: **2 scanned, 0 flagged**, `PROBES_CAN_FAIL=PASS`. Over the two CI roots with the new
files present: **123 files, 0 flagged**. So that the CLEAN is a measurement and not a reach
failure, an unfailable assertion was planted in `tools/` and the gate flagged it (**89 files,
1 flagged**) before it was removed. The detectors' own must-fail arms were re-proven earlier
today in `#472` over the same two blobs (`76d499edec6e`, `bee5be92211d`) and are **credited
here, not re-run**.

**No workflow file was changed.** `tests.yml` already scans `tools`, so both files are inside
the existing `unfailable_assertions` and `loop_bound_tautology` steps; whether the sweep itself
should become a gate step is the gate owner's call, not this cycle's.

## 4. Claim binding

| claim | scope / dimension | method | evidence | limitation | class |
|---|---|---|---|---|---|
| 1 flag, 1 undecided, 0 unparsed over 564 files | whole repository at `main` `3b70030bcfd0` | `handler_fallthrough.py` blob `72435f3827ec`, `python3 -I -B` | §2 | bounds these three classes only; says nothing about other scanner defects | `MEASURED` |
| the flag is genuine | one file | one-site mutation of its dependency, baseline and restore both asserted, subject restored byte-exact | §2.1 | — | `MEASURED` |
| 54 → 46 verdict lines and no `RESULT=` | that run | counted from both stdouts | §2.1 | — | `MEASURED` |
| the first mutation was inert | that mutation | execution: crashed at line 128, never reached 214 | §2.1 | — | `MEASURED` |
| `play.py:101` is correct | one file | read at source; `argparse.error` exits | §2.2 | not executed | `DERIVED` |
| the instrument separates the two revisions of the founding file | one file, two revisions | same blob run over each | §2 rows 2–3 | — | `MEASURED` |
| 11 of 11 fixtures, 4 refusals, 2 constant mutants, 1 semantic mutant | the fixture corpus | `handler_fallthrough_validate.py` blob `262632663f7d` | §3, `.log` | the corpus is constructed, so this bounds separation, **not** coverage of real code | `MEASURED` |
| whether any flag exists in the other eight repositories of this house | — | not run | — | — | `UNAVAILABLE` |
| whether the five files still flagged by `(B)` are genuine | — | not examined, as `#472` also stated | — | — | `UNAVAILABLE` |

## 5. Not tested

- **Any repository but `ARGO-Research`.** The sweep is one repository wide.
- **`finally` clauses and `else` bodies as read sites.** Only statements *after* the whole
  `try` are examined, which is where the founding instance lives; a read inside `finally`
  would be missed.
- **Names reaching a handler through `global`/`nonlocal`**, and class-body scopes.
- **`match` statements and `try` nested at a handler's tail**, both reported UNDECIDED by
  construction rather than analysed.
- **Whether the single flag matters to any published result.** `test_sufficiency.py` is a test,
  not a certificate behind a figure; no count in this repository was recomputed because of it.
- **Classes `U1`–`U8` of `unfailable_assertions.py` under self-consistent removal.** `#472`
  tested `U3` only, and that bound is inherited here, not widened.

## 6. Route

`NEXT:` a reviewer for the two tool files, and the lane that owns
`active-perception/sufficiency-interface-r01/` for the one flag. The `(B)` repair branch
`claude/portability-b-is-a-call-not-a-word-20261217` **still has no pull request**, and this
detector now flags it `F3` — so if it is opened, the `tree = None` binding belongs in the same
change. Not this runtime's to open, push or merge.

`A VERDICT NEEDS SOMETHING TO HAVE BEEN READ` · `READ != CHANGED` · `AN INERT MUTATION
REPORTED AS A GAP IS A FALSE FINDING` · `UNDECIDED IS A QUESTION, NOT A VERDICT`
