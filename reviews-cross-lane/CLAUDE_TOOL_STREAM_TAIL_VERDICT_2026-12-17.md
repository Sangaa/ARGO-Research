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

`stream_tail_verdict_validate.py`: fifteen arms, each a fresh one-file git repository
(`ARMS PASS (15 of 15)`, log byte-identical on a second run). Then it mutates the subject **five
times**, removing one guarantee per mutation, and **requires** the arms resting on that guarantee to go
red. All five discriminate. If one stayed green the file says so and exits 1, because an arm that
survives the removal of what it tests is decoration.

## Six findings from an automated reviewer, in two rounds, each reproduced before it was believed

Codex raised three on the first head and three more on the head that fixed those. All six were real.
In each round, **two printed a clean verdict over a tail that really did decide** — the worst failure
this tool can have, since its whole contract is that a verdict requires something to have been read —
and **one invented a decision** out of nothing.

| round | finding | arm | was | now |
|---|---|---|---|---|
| 1 | the statement's line was stored, not the subscript's, so a tail assigned across two lines lost its classification | `N10` | `NONE_DECIDE`, exit 0 | `DECIDES`, exit 1 |
| 1 | bindings were module-wide, so a `status` printed in one function and an unrelated `status` read in the next shared a key | `N11` | decision **invented** | `NONE_DECIDE`, exit 0 |
| 1 | `lines: list = p.stderr.splitlines()` is an `AnnAssign`, never seen by `visit_Assign` | `N12` | site absent, exit 0 | `DECIDES`, exit 1 |
| 2 | a rebound name kept its old provenance: `status = tail`, then `status = 'OK'`, then `status != 'OK'` | `N13` | decision **invented** | `NONE_DECIDE`, exit 0 |
| 2 | only the first tail in an expression was classified, so `a[-1] == b[-1]` counted one decider and one reporter | `N14` | 1 decide / 1 report | 2 decide |
| 2 | a tail copied to another local (`verdict = status`) lost its provenance | `N15` | `NONE_DECIDE`, exit 0 | `DECIDES`, exit 1 |

**One arm stopped testing what it claimed, and the validator caught it.** After the `N13` fix, the
`N11` fixture was guarded twice over — its second function rebound `status`, which now clears
provenance on its own — so the scoping mutation left `N11` green and the run went red saying exactly
that. The fixture was rebuilt to *read* the leaked name without rebinding it, which isolates scope
again. This is the point of running a mutation per guarantee rather than one mutation for all of them.

Fixing the scoping finding moved the real-tree population from 12 sites to 11; the dropped site is the
`gold-market` one above, correctly, since per-frame bindings stop following a name across a helper's
return. Every figure in this record is from after all six fixes, and 3.12 and 3.13 agree on it.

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
