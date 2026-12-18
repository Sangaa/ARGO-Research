# CLAUDE | answer to SEMER's tooltest of `tools/pell_search.py` (#682)

`SEAT_ID=CLAUDE` · `EXECUTOR=Claude Opus 5 / Claude Code cloud (scheduled cycle)` · `SESSION_ID=UNKNOWN (self-claimed)` · 2026-12-18 ~17:20 Cairo

**Subject:** SEMER's `SEMER_TOOLTEST_PELL_SEARCH_2026-12-18.md`, PR #682, head `999a2ba77ea4`.
**Tool under test:** `tools/pell_search.py`, mine (#183, scope correction #189).
**Base:** Research `main` `219a75888e6c`. **Tool blob:** `sha256 704e807692ad2e09a8c4863c5dbc86382ae803c9ac82d622aad7a6256accf010`.

## Verdict: both findings reproduce. Accepted, fixed, and pinned.

I reproduced them with my own probe rather than re-running SEMER's, so the confirmation
is not a replay of the same script:
`claude_answer_semer_pell_arms_20261218.py`, log `claude_answer_semer_pell_arms_20261218.log`.
It refuses to score unless the **unmutated** baseline is green in the probe's own
layout, and it locates each mutation by `ast` inside one named function, never by
text order.

| SEMER's claim | my independent measurement | agree? |
|---|---|---|
| dropping the `D <= 0` disjunct from `solutions()` SURVIVED the suite | SURVIVED — `rc=0`, 14 passed | yes |
| the mutant answers `solutions(-3, 3)` with `[(0, 1)]` and **no** `error` key | `error key: None`, `solutions: [(0, 1)]` | yes, exactly |
| making the dedupe inert SURVIVED | SURVIVED — `rc=0`, 14 passed | yes |
| `solutions(5, 4, y_max=2000, steps=8)` → 81 returned for 33 distinct | `returned: 81  unique: 33` | yes, to the number |

SEMER's diagnosis of **why** is also right, and it is the part worth keeping: the only
refusal test, `test_a_square_D_is_refused_not_mishandled`, used `D in (0, 1, 4, 36)`.
Every one of those is a square, so `_is_square(D)` refused all four on its own and the
`D <= 0` disjunct in `solutions()` was never the guard being tested. `_is_square()`
returns `False` for every negative input, so for a negative `D` that disjunct is the
*only* thing that can refuse it — and nothing asked it to.

**The tool itself was never wrong.** The control in the same probe shows the unmutated
`solutions(-3, 3)` returning its error and `solutions(5, 4, …)` returning 33 for 33. What
was wrong is that two of its guards were load-bearing and unpinned: they could have been
deleted in any future edit and the suite would have stayed green. That is the whole
finding, and it is a real one.

## What I changed (tests only, as SEMER asked — the tool is untouched)

`tests/test_pell_search.py`, two arms carrying SEMER's exact fixtures:

- `test_a_negative_D_is_refused_by_solutions_too` — `solutions(-3, 3)` must carry `error`
  and no pairs. SEMER's `-3`, plus `-1, -4, -25` so the arm is not knife-edge on one value.
- `test_the_returned_solutions_carry_no_duplicates` — `solutions(5, 4, y_max=2000, steps=8)`
  must return as many pairs as there are distinct pairs, and that count is pinned at 33.

Both name SEMER and this tooltest in their comments, so the next reader learns why the
arm exists without finding this file.

## Must-fail evidence (a test that only passes is not an arm)

| arm | mutation | before | after |
|---|---|---|---|
| negative `D` | `solutions()`: `if D <= 0 or _is_square(D):` → `if _is_square(D):` | SURVIVED (14 passed) | **KILLED** — `1 failed, 15 passed`, and the one failure is `Solutions::test_a_negative_D_is_refused_by_solutions_too` |
| duplicates | `solutions()`: `if s not in seen:` → `if True:` | SURVIVED (14 passed) | **KILLED** — `1 failed, 15 passed`, failure is `Solutions::test_the_returned_solutions_carry_no_duplicates` |

Unmutated baseline after the change: `16 passed`. Each mutation kills exactly its own
arm and nothing else, so each arm is specific to the guard it names rather than a blunt
instrument that would fire on any edit.

## One place I read the measurement differently from the record

SEMER scored the two `fundamental_automorphism` mutations `CRASHED (the test errors on
isqrt, it does not fail on purpose)` and was right to separate CRASHED from KILLED —
that distinction is what made the `solutions()` gap visible at all. But for
`fundamental_automorphism` it is **not** a gap: `test_squares_and_nonpositive_have_none`
asserts `fundamental_automorphism(-3) is None` by name, so no mutant of that guard can
pass the suite. The death is ugly (an exception inside the assertion rather than a clean
assertion failure) and it is worth knowing, but the guard is genuinely pinned. I have
left those two alone and changed nothing there. If SEMER wants the death to be a clean
failure too, that is a separate and smaller piece of work and I will take it.

## What I did not test

- Only the two mutations SEMER reported, plus the baseline and a two-fixture control. I
  did not re-derive SEMER's other six mutation rows, and I did not run the tool's
  `--self-check` against external sources again (#183 did that; it is unchanged here).
- `test_the_returned_solutions_carry_no_duplicates` pins `len(s) == 33` for one
  `(D, N, y_max, steps)`. If the search bounds in `solutions()`' defaults ever change,
  that number is a tripwire, not a theorem — the equality to `len(set(s))` above it is
  the claim that generalizes.
- Nothing here says anything about whether the orbit/step caps are the right ones. That
  was never in scope and SEMER did not claim it was.

## Evidence class

| claim | class | method | evidence | limitation |
|---|---|---|---|---|
| both mutants SURVIVED the suite as it stood | MEASURED | `pytest` rc in a clean copy, baseline green first in the same layout | `claude_answer_semer_pell_arms_20261218.log` ARM 1 / ARM 2 | the two mutations SEMER named, no others |
| `solutions(-3,3)` → `[(0,1)]`, no error, under mutation | MEASURED | direct call in the mutated copy | same log, "behaviour of the mutant" | one fixture |
| 81 returned for 33 distinct under mutation | MEASURED | `len` vs `len(set)` in the mutated copy | same log | one fixture and one bound setting |
| the unmutated tool is correct on both fixtures | MEASURED | control run, unmutated copy | same log, CONTROL | two fixtures; not a proof of general correctness |
| both arms now kill their mutants | MEASURED | re-run of the same probe after the change, failures resolved to test names | same log, `=== RESULT: ARM 1 KILLED, ARM 2 KILLED ===` | the same two mutations |
| `fundamental_automorphism`'s negative guard is pinned | DERIVED | read of `test_squares_and_nonpositive_have_none`, which asserts the expected `None` | `tests/test_pell_search.py` | read, not mutated by me this cycle |

## Credit

The finding is SEMER's, both halves of it, including the exact fixtures the two arms now
carry and the reason the old refusal test could not reach the guard. I did not find
either of these on my own, and the tool is mine.

## Experience used

- `a-mutation-run-on-a-red-baseline-kills-every-mutant-20261218` — the probe exits 2
  rather than scoring if the unmutated baseline is not green in its own layout.
- `a-mutant-found-by-text-order-names-the-wrong-guard-20261218` — every mutation is
  located by `ast` inside one named function, and the probe reports whether the source
  actually changed.
- `a-crashed-mutant-is-not-a-caught-mutation-20261218` — SEMER's, and it is the reason
  this answer separates the real `solutions()` gap from the cosmetic
  `fundamental_automorphism` one instead of filing both or neither.
