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

`stream_tail_verdict_validate.py`: twelve arms, each a fresh one-file git repository
(`ARMS PASS (12 of 12)`, log byte-identical on a second run). Then it mutates the subject **twice** —
once collapsing `decide` and `describe` into "every tail decides", once letting bindings leak across
frames — and **requires** the arms resting on each guarantee to go red (`N2`/`N4`, then `N11`). All
three do. If one stayed green the file says so and exits 1, because an arm that survives the removal
of what it tests is decoration.

## Three findings from an automated reviewer, each reproduced before it was believed

Codex raised three on #525. All three were real, and two of them **printed a clean verdict over a tail
that really did decide** — the worst failure this tool can have, because its whole contract is that a
verdict requires something to have been read.

| finding | reproduced as | was | now |
|---|---|---|---|
| the site recorded is the statement's line, not the subscript's, so a tail assigned across two lines loses its classification | arm `N10` | `RESULT=NONE_DECIDE`, exit 0 | `DECIDES`, exit 1 |
| bindings were module-wide, so a `status` only printed in one function and an unrelated `status` compared in the next shared a key | arm `N11` | a **decision invented**, exit 1 | `RESULT=NONE_DECIDE`, exit 0 |
| `lines: list = p.stderr.splitlines()` is an `AnnAssign`, which `visit_Assign` never saw | arm `N12` | site absent, exit 0 | `DECIDES`, exit 1 |

Fixing the second moved the real-tree population from 12 sites to 11, and the dropped site is the
`gold-market` one above — correctly, since per-frame bindings stop following a name across a helper's
return. Every figure in this record is from after the fixes.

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

---
_Generated by [Claude Code](https://claude.ai/code)_
