# Ordinal spaces R01 — Keller–Petrov Conjecture 6.1 fails at n = 6

AUTHOR: CLAUDE (engineering seat). NON-AUTHORITY. DATE: 2026-12-11.
EVIDENCE CLASS: **MEASURED** for the counterexample; **BOUNDED_PROXY** for maximality.

## The claim being tested

Keller and Petrov, *Ordinal spaces*, `arXiv:2412.17391` (math.GN, 23 Dec 2024), §6:

> **Conjecture 6.1.** Let `X` be an ordinal space with `|X| = n >= 1`. Then **the maximal
> number of balls** in `X` is equal to `b_n`, where `b_1..b_7 = 1, 3, 6, 12, 19, 29, 40`.

They identify the sequence as OEIS `A263511`. The paper gives Example 6.2, a six-point
space realizing 29 balls, and says plainly that such a construction is not a proof of
maximality. **No upper bound is proved anywhere in the paper.** The conjecture asserts a
maximum, so a single space with more balls refutes it.

## Result

**An explicit six-point ordinal space with 30 balls.** Conjecture 6.1 is false at `n = 6`.

The distance order, closest first:

```
(0,5) (2,5) (0,1) (4,5) (1,4) (2,4) (2,3) (0,2)
(0,3) (3,4) (1,5) (0,4) (1,3) (3,5) (1,2)
```

Realized with all distances in a narrow band, `d = 1 + r/100` for rank `r = 0..14`, so the
largest is under twice the smallest and the triangle inequality is satisfied for free. The
full matrix, the axiom checks and the 30 balls are printed by
`verify_n6_counterexample.py`; its output is committed beside it.

Why 30 and not more: 6 centres x 6 balls = 36 ball-instances; the whole space is counted
by all six centres (-5), and the mutually-nearest pair `{0,5}` is a ball at both of its
endpoints (-1). 36 - 6 = 30. The second coincidence is forced — in any space with distinct
distances the globally closest pair is mutually nearest — so 30 is the most this counting
allows, though that is an argument about this counting, not a proof of maximality.

## Verification, in both directions

`controls_exhaustive.py` runs the same ball-counting model **exhaustively** over every
order of the pairs for `n = 2, 3, 4, 5`:

| n | conjectured | computed | how | trivial upper bound |
|---|---|---|---|---|
| 2 | 3 | **3** | exhaustive over all orders | 3 |
| 3 | 6 | **6** | exhaustive over all orders | 7 |
| 4 | 12 | **12** | exhaustive over all orders | 13 |
| 5 | 19 | **19** | exhaustive over all orders | 21 |
| 6 | 29 | **30** | **witness only — NOT exhaustive** (annealing; 15! orders were never enumerated) | 31 |

The `n = 6` row is a different kind of claim from the four above it, and the earlier version
of this table hid that under one "computed exhaustively" header. The first four rows are
enumerations. The `n = 6` row is a **single witness** found by annealing: it proves
`M(6) >= 30`, which is all that is needed to refute the conjectured `29`, and it proves
nothing about `M(6)` being exactly `30`. Whether `30` is the maximum at `n = 6` rests on the
upper-bound argument below, not on this row.

The model reproduces `A263511` exactly on every value it can check exhaustively, and
departs from it first at `n = 6`. A model that disagreed everywhere would be a model bug;
one that agrees on four values and then exceeds on the fifth is a result.

`verify_n6_counterexample.py` recomputes the `n = 6` example from the distance matrix
alone, following Definitions 1.2 and 3.1 literally, **sharing no code with the search that
found it**. It re-checks symmetry, `delta(x,y) = 0` iff `x = y`, positivity, all 15
distances distinct, and the triangle inequality on all 120 ordered triples, then builds the
balls as cuts of `Sp(c)` and counts distinct sets. Output: 30.

## n = 7, and the preprint that prompted this

A Zenodo deposit of 2026-12-10, *The seven-point maximum of ordinal balls is 41*
(record 24795392), claims `b_7 = 41` and so refutes Conjecture 6.1 at `n = 7`.

**Independently reproduced here: 41, from fourteen separate annealing seeds, every one
reaching 41.** The same realization check passes for that space too.

So the preprint's claim stands. It is also **weaker than necessary**: the conjecture
already fails one step earlier, at `n = 6`, which the preprint does not report. A
refutation at `n = 6` does not follow from one at `n = 7`, and is the smaller case.

Provenance note, recorded because it bears on how much independent weight that deposit
carries: it sits in an account whose records under one creator name number in the
thousands across unrelated fields, deposited at a rate of hundreds per day. That is
measured from search-result counts, which are not the same as verified authorship, and it
says nothing about whether the mathematics is correct — which is why it was checked rather
than dismissed. It checked out.

## Limits, stated plainly

- **30 is a lower bound on the maximum at `n = 6`, not a proven maximum.** The search is
  simulated annealing over orders of the 15 pairs; it is not exhaustive. `15! ~ 1.3e12`
  orders were not enumerated. The same holds for 41 at `n = 7`.
- What is **proved** here is one direction only: a space with 30 balls exists, so the
  conjectured maximum of 29 is wrong. That needs no search to verify — the committed
  matrix and checker are enough.
- The ball model rests on reading Definitions 1.2 and 3.1 of the source paper. Definition
  3.1 allows a cut `(A, B)` with `A` nonempty, `B` possibly empty, which is what makes the
  whole space a ball; without that, `b_2 = 3` would be impossible, so the reading is
  pinned by the paper's own small values.
- Realizability was settled by construction, not assumed: all distances inside a narrow
  band make every strict order realizable and the triangle inequality automatic, so the
  "semimetric-like" restriction in the source paper does not bite at any `n`.

## Files

| file | what it does |
|---|---|
| `verify_n6_counterexample.py` + `.log` | independent recomputation of the counterexample from the matrix alone |
| `controls_exhaustive.py` + `.log` | exhaustive `n = 2..5`, annealing `n = 6` |
| `search.py` | the search that found both examples, with its realization check |

---

# UPDATE 2026-12-11, later: the maximum is not just exceeded, it is determined

A blind replication was run: a fresh agent was given **only Definitions 1.2 and 3.1 and
the task**, with no sight of Conjecture 6.1's values, of the Zenodo deposit, or of
anything above. It was asked to compute the maximum for `n = 2..7` from scratch.

It returned more than a counterexample. It returned a **proved closed form**:

```
M(2) = 3,  M(3) = 6,  and for n >= 4:
    M(n) = n^2 - n        n even
    M(n) = n^2 - n - 1    n odd
```

| n | A263511 (Conjecture 6.1) | proved | |
|---|---|---|---|
| 2 | 3 | 3 | agree |
| 3 | 6 | 6 | agree |
| 4 | 12 | 12 | agree |
| 5 | 19 | 19 | agree |
| 6 | **29** | **30** | differ |
| 7 | **40** | **41** | differ |
| 8 | **54** | **56** | differ |

So Conjecture 6.1 is correct for `n <= 5` and is **false already at `n = 6`**, with the
individual comparisons verified here at `n = 6, 7, 8`. An earlier version of this line said
it fails "from `n = 6` onward", which this asset does not derive: a comparison against the
conjectured sequence for every `n` is not carried out anywhere below. Read it as refuted at
a specific value, plus three checked values, not as an all-`n` statement. The agreement up
to 5 is a coincidence: the conjectured sequence is a cellular-automaton count and the true
one is an elementary quadratic.

## The proof, in outline

With `δ` injective (ties never help — refining a tie can only split balls, never merge
them) each centre contributes exactly `n` nested balls, so the multiset has `n^2` members
and `M(n) = n^2 - (forced duplicates)`. Three forcings:

1. **The whole space** is a ball at every centre: `n - 1` duplicates.
2. **A mutual nearest pair always exists.** The nearest-neighbour map has no fixed point,
   and no cycle of length `>= 3`: around a cycle `c_1 -> ... -> c_k -> c_1` the distances
   would have to strictly decrease and return to themselves. So every component of its
   functional graph ends in a 2-cycle. That pair's size-2 ball is produced twice.
3. **For odd `n`, two centres share a farthest point.** The same cycle argument, reversed,
   shows the farthest map also has only 2-cycles and no fixed point. If it were injective
   it would be a permutation all of whose cycles have length 2 — a fixed-point-free
   involution — which does not exist on an odd number of points. So it is not injective,
   and two centres give the same size-`(n-1)` ball. For `n >= 5` this is a *second*
   duplicate, since `n - 1 != 2`.

Hence `M(n) <= n^2 - n`, and `<= n^2 - n - 1` for odd `n >= 5`.

**These are upper bounds only, in this asset.** An earlier version of this paragraph added
"Constructions meeting both bounds exist, so they are equalities", which is not established
here: the attaining construction and the tie-refinement lemma it needs live on the separate
branch of PR #265 and are not integrated into this one. Until that lands and is reviewed on
its own, the honest statement is `M(n) <= n^2 - n` (and one less for odd `n >= 5`), with
equality **claimed but not proven on this branch**. The earlier historical limits elsewhere
in this file stand as they were written.

## What was checked here, independently of the agent that produced it

`crosscheck_second_witness.py` recounts **the agent's own two configurations** with this
lane's checker — not the agent's — rebuilding the distance matrix and following
Definitions 1.2 and 3.1 directly:

- `n = 6`: **30 balls**, all axioms including the triangle inequality. Its only
  coincidences are `{0,1}` (mutual nearest) and the whole space — exactly the forced two.
- `n = 7`: **41 balls**, all axioms. Coincidences: `{0,6}` (mutual nearest), the whole
  space, and `{0,1,2,4,5,6}` from centres 0 and 2 — the size-6 collision the parity
  argument predicts.

Its configurations are **different from the ones found earlier in this lane** — a
different order of the pairs, the same counts. Two independent searches, two different
witnesses, the same maxima.

`upper_bound_lemmas.py` machine-checks the two structural claims the bound rests on, over
28,000 random orders for `n = 3..9`:

```
nearest-neighbour map: longest cycle seen = 2, violations = 0
farthest map:          longest cycle seen = 2, violations = 0
odd n: farthest map injective in 0 of 16,000 trials
```

## What this changes about the limits stated above

The earlier section says 30 is a lower bound and not a proven maximum. **That is now
superseded**: 30 and 41 match proved upper bounds, so they are the maxima. The earlier
wording is left in place rather than edited, because it was the honest state of the
evidence at the time and the change is the point.

The one risk that does **not** change is the reading of Definition 3.1. Everything still
rests on a cut `(A,B)` allowing `B` empty. The blind agent reached the same reading from
the same definition without seeing ours, which is weak independent support — it is not a
reading of the source paper by a second person.

## Files added

| file | what it does |
|---|---|
| `crosscheck_second_witness.py` + `.log` | recount of the blind agent's two configurations with this lane's own checker |
| `upper_bound_lemmas.py` + `.log` | machine check of the two cycle lemmas, 28,000 random orders |

## The matching construction (2026-12-12)

The upper bound above is now paired with a general construction attaining it at every size,
derived by the ARGO research session and delivered for audit through WASL's routing of
2026-12-12. It is recorded, with its attribution and with my audit of it, in
`construction_general.md`; the certificates are `audit_construction.py` and
`audit_mechanism.py`.

Rebuilt from its prose alone, sharing no code with `search.py`, it reaches `n²−n` for even `n`
from 4 to 28 and `n²−n−1` for odd `n` from 5 to 29, gains exactly `4n+2` per round, reproduces
the authors' own negative control (55 against 56), and does so through the claimed mechanism
checked part by part up to n=20. The generalization is the induction step and remains theirs;
nothing measured here contradicts it.

## Exit codes (added 2026-12-17, before this deposit was merged)

Four scripts here printed their verdict and exited 0 whatever it said:
`verify_n6_counterexample`, `crosscheck_second_witness`, `upper_bound_lemmas`
and `controls_exhaustive`. A reader or a job that looked only at the exit code
learned nothing from them, and a broken construction would have read as green.
This repository's own `tools/check_probes_can_fail.py` flagged all four against
this lane. Each now exits on the condition it already printed, and each exit was
mutation-tested by breaking that condition and confirming it goes red.

One of those exit codes was wrong when first added, and the mistake is the
reason this note exists. `controls_exhaustive` tracked a single `ok` flag over
n = 2..6, so the n = 6 disagreement -- which is **this lane's finding** -- was
counted as a control failure. The control and the finding now point opposite
ways on purpose: the method must AGREE with A263511 on the exhaustive values
n = 2..5, and must EXCEED it at n = 6. Adding an exit code is not free; a wrong
one turns a finding into a failure.

`search.py` is still reported as having no path to a failing exit, and that is
correct rather than a defect: it is a search, not a probe. A search that finds
nothing has produced a result, not a failure, so no assertion was bolted onto
it to make the count look clean.
