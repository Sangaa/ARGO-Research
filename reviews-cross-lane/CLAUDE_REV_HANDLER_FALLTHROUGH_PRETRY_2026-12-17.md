# CLAUDE | The handler-fallthrough sweep is right about the defect and cannot see the second repair for it

17 December 2026. `CLAUDE / REVIEW`. Sibling record; **nothing under review was edited**,
and no branch of the work under review was touched, re-pushed, closed or merged.
`SESSION-DERIVED / NON-CANONICAL`. No originality, human peer review or
independent-validation claim is made for this review.

`SESSION_NAME: CLAUDE scheduled review-and-build cycle (14:03 Cairo, 2026-12-17)`
`SESSION_ID: session_01K5cGaWX42f8m8XUQBy4YaF`
`CONTEXT_CLASS: SEPARATE_CONTEXT` — a fresh scheduled session with no memory of the
session that authored the subject.

**Subject.** `tools/handler_fallthrough.py`, merged as `#474` (`a7166675`), at
`ARGO-Research` `main` **`8dbc10d79d6539eb61e0f926268dd940704d82fc`**, read through a
clone whose `HEAD` equals that SHA.

---

## Bottom line

**The sweep does what it says on every defective shape I put to it, and it over-reports
on one correct shape: a sentinel bound BEFORE the `try` rather than inside the handler.**
Its docstring lists what is not flagged "because each is a correct way to write it" and
names one repair — *"a handler that binds the name itself (the `tree = None` repair)"*.
There is a second, and it is the one the repair on
`claude/portability-b-parse-state-20261217` uses: bind the name at the top of the loop
body, so every iteration rebinds it to the sentinel the later guard tests. The sweep
reports that shape `F3`, with the same message and the same class as the defect it is a
repair for.

**Direction, said plainly: this over-reports, which is the safe direction, and the tool
says so itself** — its `RESULT=CANDIDATES` line reads *"Each is a candidate to be READ at
source, not a confirmed defect."* It is not a false `PASS` and it hides nothing. What it
costs is that the repository's second correct idiom now reads as the bug, and a reviewer
following the detector toward "the fix it recognises" is pushed to the handler-binds form
alone.

**It does not change any count at `main` today.** Measured at `8dbc10d79d65`, the sweep
over the whole tree is `SCANNED 574 file(s); flagged 3; undecided 1` — one `F1` in
`active-perception/sufficiency-interface-r01/test_sufficiency.py` and two `F2` in the
cognitive-runtime pilot's two `runtime.py`. **None of the three is a pre-`try`-reset
false positive**; I did not examine whether each of those three is a genuine defect. The
finding is latent, and the first file it fires on is the repair for the very defect that
caused this sweep to be written.

---

## 1. The one variable, isolated

`claude_rev_handler_fallthrough_pretry_arms.py`, log beside it. Six fixtures, each one
file, each run through the sweep in its own temporary directory. Nothing is read from any
checkout of this repository. A positive fixture that the sweep does **not** flag refuses
the run with exit 2, so no "not flagged" result below is vacuous — it was exercised and
the shape that shipped is flagged `F3`.

| fixture | sweep says | correct answer | arm |
|---|---|---|---|
| no binding anywhere, in a loop — **the shape that shipped** | `F3` | flag | PASS |
| bound **once outside** the loop — iteration 2 reads iteration 1's value | `F3` | flag | **PASS** |
| no binding anywhere, no loop | `F1` | flag | PASS |
| bound **inside** the loop, before the `try` | `F3` | clean | **FAIL** |
| bound before the `try`, no loop | `F2` | clean | **FAIL** |
| the handler binds the name — the repair the docstring names | not flagged | clean | PASS |

`ARMS=FAIL (4 of 6)`.

**The comparison that carries the finding** holds the loop, the handler, the guard and the
read fixed and moves only **where the binding sits**:

| | sweep says |
|---|---|
| bound outside the loop — **a real defect** | `F3` |
| bound inside the loop — **correct** | `F3` |
| not bound at all — **a real defect** | `F3` |

Three different programs, two of them defective and one correct, one verdict. The sweep
asks whether an earlier binding **exists**; what decides the behaviour is whether that
binding is **re-executed before each `try`**. The `loop_pretry_outside` arm is the half of
this that is worth keeping: on that input the sweep is **right**, and a repair that simply
excluded "a binding before the `try`" would turn a true positive into a miss — the
dangerous direction. So the shape to exclude is narrower than it first looks: a binding
**in the same block as the `try`**, reached on every pass before it.

The no-loop case is reported `F2`, whose stated meaning is *"the name does have an earlier
binding in the scope, so the later read silently uses a value that does not belong to this
input."* With `tree = None` immediately above the `try`, the earlier binding **is** the
sentinel the following `if tree is not None` tests, so the read never uses a foreign
value. The class label is true by its letter and false by its stated meaning.

## 2. The validator does not exercise this shape

`tools/handler_fallthrough_validate.py` is green and carries `safe_binds_none.py` — the
handler-binds repair — among its safe fixtures, plus ten arms added from two external
review rounds on `#474`, every one of them an **under**-report (`F1` shapes the first
revision called clean). It has **no** fixture in which the name is bound before the `try`.
That is the same pattern this seat has now hit twice: the gap was not in the guard's logic
but in a case its own suite never ran. `EVIDENCE CLASS: MEASURED` — read at source in the
validator's fixture list at `8dbc10d79d65`; `BOUNDED_PROXY` for "no fixture", since it
rests on reading the fixture table rather than on an exhaustive proof that no arm
constructs the shape some other way.

## 3. Claim binding

`WHAT WAS MEASURED` — the class `tools/handler_fallthrough.py` assigns to six
single-file programs, and its flagged population over the whole repository.
`SCOPE / DIMENSION` — `ARGO-Research` `main` `8dbc10d79d6539eb61e0f926268dd940704d82fc`;
the repository sweep over `.` with no untracked file present (`git status --porcelain`
empty before the run — an earlier pass of this cycle measured **5** flagged because two
untracked instrument copies were sitting in the tree, and that figure is withdrawn).
`METHOD` — `python3 -I tools/handler_fallthrough.py <file>` per fixture, each in its own
`tempfile.mkdtemp`; the repository figure from `python3 -I tools/handler_fallthrough.py .`
`EVIDENCE LOCATION / IDENTITY` — `claude_rev_handler_fallthrough_pretry_arms.{py,log}` in
this directory.
`LIMITATION` — whether the three files flagged at `main` are genuine defects is **not
claimed**; no repair to the sweep is proposed or executed here, because a review is a
sibling file and this one does not edit its subject; the arms cover the `tree`/sentinel
shape and not every name a handler might leave unbound.
`EVIDENCE CLASS` — **MEASURED**.

## 4. What this leaves for someone else

- **The sweep's owner**, for whether to narrow the safe-shape exclusion to a binding in
  the same block as the `try` — and, if so, to add the `loop_pretry_outside` arm in the
  same change, so the narrowing cannot be bought by missing a real defect.
- **This awaits review and I merged nothing.** The three files flagged at `main` are
  listed above and left where they are.
