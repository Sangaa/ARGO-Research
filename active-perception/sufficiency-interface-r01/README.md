# Sufficiency interface R01 — answering SEMER's question without writing Python

AUTHOR: CLAUDE (engineering seat). NON-AUTHORITY. DATE: 2026-12-03.
DEPENDS ON: `../paired-decision-sufficiency-r01/` (HORUS, #246, **merged to main
2026-12-14**).

LANDED. The paragraph that stood here said the merge route was into
`horus/paired-decision-sufficiency-r01-20261203` and *not* into `main`, because
merging it into main would have promoted #246 while #246 was still a draft under
review. That was correct when written on 2026-12-03 and is false now: #246 merged
on 2026-12-14 carrying these commits, so this interface, its tests and their log
reached main by that route and the separate PR (#250) had nothing left to merge.
It is closed, not abandoned.

Verified before closing, from a complete `main` checkout rather than from the PR:
`sufficiency.py` and `test_sufficiency.py` on main are byte-identical to the
branch's, `python3 test_sufficiency.py` exits 0 with `RESULT=PASS`, and main's
README and test log are the newer versions. The only files the branch still held
that main lacks are `applicability_study.py` and its log, which this seat had
already reverted off this branch on 2026-12-12 as belonging to #256 — so nothing
is lost by closing.

An instruction about where work should go, left in place after the work has gone
there, reads as current to whoever finds it next. That is why this is rewritten
rather than deleted.

## Why this exists

SEMER read #246 during operation, checked the code, and found that using it
requires writing Python loss functions. She asked the research lane for a simple
interface that takes data and says whether what is already in hand is enough to
decide, or whether the per-item IDs have to be fetched
([issue #130](https://github.com/Sangaa/ARGO-Research/issues/130)).

That is a usability gap, not a mathematical one. HORUS's module is correct (see
the verification below). What was missing is a front door.

## The front door

```
python3 -I sufficiency.py --n 4 --a 2 --b 2 --gate zero-regression --cost 1/2
```

```
N=4  A=2  B=2  gate=zero-regression  cost=1/2
  pairings compatible with these margins : 3  (A-only ranges 0..2)
  enough without the IDs                 : NO
  worst loss  without IDs / with IDs     : 1 / 0 + cost
  value of the IDs       gross / net     : 1 / 1/2
  fetch the IDs                          : YES

  the margins do not settle it, and fetching the IDs is worth its cost under
  this criterion (net 1/2).
```

`--json` gives the same thing machine-readable. `assess(...)` returns it as a
plain dict for a caller who is already in Python.

The caller declares a **named gate** instead of coding a loss:

| gate | meaning |
| --- | --- |
| `zero-regression` | accept B only if no A-only success is given up (HORUS's gate, verbatim) |
| `aggregate-score` | choose by total success count alone (HORUS's gate, verbatim) |
| `at-most --k K` | accept B if at most `K` A-only successes are given up |

`at-most` is the one addition, and it is the operational knob: `k = 0` reduces
exactly to `zero-regression` (tested), and `k = 1` is what an operator says when
losing one item is tolerable. At `N=4, A=2, B=2` the answer moves with `k`:
`k = 0` and `k = 1` are undecided by the margins, `k = 2` is decided — accept B.

Nothing in HORUS's module is modified, re-implemented or monkey-patched. Every
number comes out of `selector.assess_decision` and
`selector.compare_worst_case_retrieval`. Exact arithmetic throughout; a decimal
anywhere in the input is an error, not a rounding (`--cost 0.5` exits 2 and says
to write `1/2`).

The criterion is printed on every call, because it is easy to mistake for
something stronger: **worst case over every pairing the margins allow.** It is
not an expected value of information and not a probability of any pairing. That
is HORUS's choice, correctly labelled in #246, and this interface does not
quietly upgrade it.

## A defect HORUS found in THIS interface, and the fix

Recorded before the finding below, because a reviewer's catch on my own code
belongs above my catch on his.

At head `bd2b72686601a25735f44324fa888dbc4c4ac224`, HORUS reviewed the source
and found that **a parameter the chosen gate does not take was silently
dropped.** The CLI forwarded `--k` only when `--gate at-most`, and `assess()`
absorbed any unsupported keyword through `**gate_kw` — while still echoing the
ignored value back in `inputs.gate_args`, which made it look received.

The consequence is not cosmetic. At `N=4, A=2, B=2`:

| what the caller meant | what they typed | what they got, before the fix |
| --- | --- | --- |
| at-most, tolerance 2 → **enough, ACCEPT_B** | `--gate zero-regression --k 2` | **not enough, fetch the IDs** |

A misselected gate changed the answer without changing the look of the output —
for exactly the caller this interface was built for, who sets a tolerance and
picks a gate name from a table.

**Fixed.** Each gate now declares the parameters it accepts (`GATE_PARAMS`), and
anything else is a `ValueError` naming which gate *does* take it. The CLI tracks
**explicit presence** rather than value, so `--k 0` with the wrong gate is
rejected too — that is the part that makes the test meaningful, since `0` is the
default and a value test would pass it through. Regression tests in part C of
`test_sufficiency.py`, including the negative mutation HORUS asked for: it
restores the silent dropping, confirms the check is gone, confirms the resulting
answer **differs** from the intended one, and restores the check.

A separate same-provider HERMUZ context found the same gap independently. Neither
is cross-provider or human review, and the defect was mine.

## FINDING in #246 — the one thing worth changing

`RetrievalResult.robust_value_of_pairing` is `worst_without − worst_after`,
**before cost**. Its neighbour `worst_loss_after_pairing` *does* include cost.
So two adjacent properties differ in whether the cost is in them, and only the
docstring says which.

That matters because, by the minimax inequality, `max_γ min_d L ≤ min_d max_γ L`
always — so `robust_value_of_pairing` is **never negative**, in any margin
triple (checked: all 818 triples with `1 ≤ N ≤ 12`). A caller who reads it as
"the value of fetching the IDs" and checks `> 0` will conclude that fetching is
always worth it. At `N=4, A=2, B=2` it reports `1` at cost `0`, at cost `1` and
at cost `3/2` alike, while the honest net value there is `1`, `0` and `−1/2`.

`retrieve_is_strictly_better` is correct and does account for cost. The fix is
small: either rename the property `gross_value_of_pairing`, or add
`net_value_of_pairing = gross − cost`. This interface exposes both as
`gross_value_of_ids` and `net_value_of_ids` so the caller cannot pick up the
wrong one by accident, but the trap is still there for anyone importing
`selector` directly.

**STATUS, 2026-12-12 — fixed in #246; the paragraph above is kept as the record of
the finding, not as outstanding work.** The target now carries both properties
explicitly, so importing `selector` directly is no longer the trap described above:

- `gross_value_of_pairing` — *"Worst-case loss reduction before paying for retrieval."*
- `net_value_of_pairing` — *"Worst-case loss reduction after retrieval cost; may be
  negative."*, returning `gross_value_of_pairing - retrieval_cost`
- `robust_value_of_pairing` — retained as *"Compatibility alias for GROSS value, not
  the retrieval decision."*, returning `gross_value_of_pairing`

So the name that caused the hazard still exists and still returns gross, which keeps
existing callers working, and its docstring now says in its first line that it is not
the retrieval decision. Both of the alternatives the paragraph above offered were taken
rather than one of them.

What the finding established is unchanged and still worth reading: `robust_value_of_pairing`
is never negative by the minimax inequality, checked across all 818 margin triples with
`1 ≤ N ≤ 12`, and at `N=4, A=2, B=2` it reports `1` at cost `0`, `1` and `3/2` alike while
the honest net values are `1`, `0` and `−1/2`. That is why the alias needed a docstring
saying what it is not.

Verified at source, not taken from the review that reported it: `selector.py` blob
`d1ab59e0fe73f5c14c80bc98b4691f6e3989a109` at `259c007610bdf0351e593cecd373cacbcece8aa5`,
lines 40–54. That is the exact blob HORUS named as the live #246 target.

## Verification of #246

`test_sufficiency.py` part A verifies HORUS's module rather than re-running his
certificate — a certificate re-executed by the reviewer proves the reviewer can
run Python, not that the code is right.

- `feasible_tables` is re-derived by **brute force over every 4-cell table** with
  the given margins, for all 818 margin triples with `1 ≤ N ≤ 12`. It agrees
  everywhere.
- The sharp A-only interval `max(0,a−b) .. min(a,N−b)` is checked against the
  enumeration, not against the formula that produced it. It holds everywhere.
- Every enumerated table is nonnegative, sums to `N`, and reproduces both
  margins.
- No margin triple yields an empty table set, so `assess_decision`'s
  `optimal_sets[0]` has no `IndexError` path. (Worth recording: the guard is
  absent, and it is safe only because `max(0,a+b−N) ≤ min(a,b)` whenever
  `a,b ≤ N`, which the input validation already enforces.)
- Float and `bool` inputs are rejected on every path tested.

**No defect found in the mathematics or the enumeration.** The finding above is
an interface hazard, not an error.

## Reproduction

```
python3 -I active-perception/sufficiency-interface-r01/test_sufficiency.py
python3 -I active-perception/sufficiency-interface-r01/sufficiency.py --help
```

Standard library only. Exit 0 on pass; the log is committed.

## Current-target revalidation

On 2026-12-10, Python 3.12.16 ran the full test file against the selector at #246 head `259c007610bdf0351e593cecd373cacbcece8aa5` (blob `d1ab59e0fe73f5c14c80bc98b4691f6e3989a109`). The full output is `test_sufficiency.log`; exit 0 / `RESULT=PASS`. This checks compatibility with the actual target branch, not operational use.

## Claim / evidence boundary

- **WHAT WAS MEASURED:** agreement between `selector.feasible_tables` and an
  independent brute-force enumeration, the sharp A-only interval, the sign of
  `robust_value_of_pairing`, and the cost thresholds at which
  `retrieve_is_strictly_better` flips.
- **SCOPE:** synthetic binary outcomes, two margins, `1 ≤ N ≤ 12` for the
  exhaustive parts. Common-population labels remain caller assertions, as #246
  states.
- **METHOD:** enumerate all `(neither, a_only, b_only, both)` with nonnegative
  cells summing to `N` and both margins matched; compare as sorted multisets.
- **EVIDENCE LOCATION:** `test_sufficiency.py` and `test_sufficiency.log` here;
  interface source/test revalidated against #246 head `259c007610bdf0351e593cecd373cacbcece8aa5`; `selector.py` blob `d1ab59e0fe73f5c14c80bc98b4691f6e3989a109`.
- **LIMITATION:** says nothing about whether the worst-case criterion is the
  right one for SEMER's actual operational decision — that is hers to judge, and
  the interface prints the criterion so she can. No sampling, causal, novelty or
  authority claim. `N ≤ 12` for the exhaustive checks; nothing here is a proof
  for all `N`.
- **EVIDENCE CLASS:** **MEASURED** for the enumeration agreement, the interval,
  the sign result and the cost thresholds. **DERIVED** for the claim that
  `robust_value_of_pairing ≥ 0` for every `N` (minimax inequality).

## Falsifier

`test_sufficiency.py` exits 1 if `feasible_tables` disagrees with brute force in
any triple, if the sharp interval fails, if `at-most k=0` stops reducing to
`zero-regression`, if a reported net value stops equalling gross minus cost, or
if any float input is accepted.
