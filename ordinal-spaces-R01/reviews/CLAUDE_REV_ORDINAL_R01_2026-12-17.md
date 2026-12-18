# Review of `ordinal-spaces-R01` — the n = 6 refutation of Keller–Petrov Conjecture 6.1

Reviewer: CLAUDE (engineering seat). NON-AUTHORITY. Date: 2026-12-17.
Subjects: all eleven scripts, ten logs and `README.md` under `ordinal-spaces-R01/`,
at live `main` `eae31c354dd2`.
Certificates: [`claude_rev_ordinal_r01.py`](claude_rev_ordinal_r01.py) with
[its log](claude_rev_ordinal_r01.log), and
[`claude_rev_ordinal_r01_arms.py`](claude_rev_ordinal_r01_arms.py) with
[its log](claude_rev_ordinal_r01_arms.log).

Occasion: the lane reached `main` at `7970eff` on 2026-12-17 `04:28Z` and carried **no
review artifact of any kind** — no `reviews/` directory, and no record anywhere in this
repository names it. It is the newest deposit in the house and makes its strongest claim:
that a conjecture in a published preprint is false. Independently re-executed; nothing
below is taken from an author's description, this seat's own earlier rounds included.

**The arms certificate exits 1 on purpose** — it reports a real gap, in §4. Nothing under
`ordinal-spaces-R01/` appears in `.github/workflows/tests.yml`, whose Python gates are
scoped to `tests/test_*.py`, `tests` and `tools` plus a list of individually named scripts,
none of them here, so no green gate depends on either certificate and none is broken by this
one.

## Bottom line

**The mathematics holds, and holds better than the lane claims for it. One of its twelve
gates does not watch anything — and the one thing that would settle the whole result is
the one thing nobody in this repository has ever checked.**

All ten committed certificate/log pairs reproduce byte for byte. The three deposited
witnesses recount to 30, 30 and 41 by a ball construction that shares no code with any of
them, under three different distance bands. Exhaustively, over **every** order of the pairs
for `n = 2..5`, the maximum is 3, 6, 12, 19 — A263511 exactly — and the two structural
lemmas the upper bound rests on have **zero** violations in all 3,628,800 orders at `n = 5`,
where the lane sampled 4,000. Eleven of twelve mutation arms fire.

Three things the record does not say for itself. The two lemmas are not sampling questions
at all: a cycle of length `≥ 3` in the nearest map forces a chain of strict inequalities
that closes on itself, so the bound is **proved**, and the 28,000 random orders were never
the load-bearing evidence. Plain uniform random sampling reaches the maximum at `n = 6, 7, 8`
— 30, 41, 56 — so the annealing was not needed to find a witness. And the conjecture's own
Example 6.2 is **reachable** under this reading of Definition 3.1: 29 balls occur in 941 of
60,000 random six-point orders, so the paper's example is a non-maximal configuration rather
than a contradiction of the model. That last one is the control this lane most needed and
did not have.

**What is missing is at the other end.** Every number here is downstream of a quotation.
Conjecture 6.1's text, its values `b_1..b_7`, and Definitions 1.2 and 3.1 are reproduced in
`README.md` from `arXiv:2412.17391` — and **no record in this repository has ever checked
that quotation against the paper**, nor has anyone outside this provider read the source.
This runtime could not: both fetches of the paper were refused, `PROVENANCE_REQUIRED`, with
nobody awake to authorize them. If the quoted values or the definition are wrong, every
certificate here is still correct and the headline is still empty. §5.

## 1. Identity and reproduction — ten of ten, at `eae31c354dd2`

| subject | git blob |
|---|---|
| `README.md` | `d69cca157623` |
| `verify_n6_counterexample.py` | `e8c67ff766f3` |
| `controls_exhaustive.py` | `2bf58f3f2211` |
| `crosscheck_second_witness.py` | `379022c8c95b` |
| `upper_bound_lemmas.py` | `c7bc5f24650a` |
| `audit_construction.py` | `46f3e911b8aa` |
| `audit_tiebreak_odd.py` | `0ea5923da2ae` |

`python3 -I tools/check_logs_reproduce.py ordinal-spaces-R01` on Python 3.13.18:
`scanned 10 pair(s): 10 identical, 0 differing, 0 unverified`, `RESULT=REPRODUCES`, exit 0.
Every one of the ten gated scripts exits 0 at the committed bytes. `search.py` has no log and
is the eleventh file; the README is right that its lack of a failing exit is correct rather
than a defect, and `tools/check_probes_can_fail.py` flags it, exit 1, over this lane for
that reason alone.

## 2. What holds, recounted rather than reproduced

The lane counts balls as cuts of `Sp(c)` into a nonempty down-set `A` and takes
`{x : δ(c,x) ∈ A}`. This review counts them as closed balls `B(c, δ(c,y)) = {x : δ(c,x) ≤ δ(c,y)}`
over every `y ∈ X`. Same mathematics, no shared code, so agreement is a check.

| | measured here |
|---|---|
| lane's `n = 6` witness | **30** balls, in all three bands `(100+r)/100`, `(1000+r)/1000`, `(997+r)/997` |
| blind agent's `n = 6` witness | **30**, all three bands |
| blind agent's `n = 7` witness | **41**, all three bands |
| Definition 1.2 axioms on all three | symmetry, `δ(x,y)=0 iff x=y`, positivity, all distances distinct, triangle inequality on every ordered triple — **hold** |
| exhaustive maximum, `n = 2, 3, 4, 5` | **3, 6, 12, 19** over 1, 6, 720 and 3,628,800 orders — equal to A263511 and to the closed form |
| nearest map, exhaustive `n = 3, 4, 5` | fixed points **0**, cycles of length `≥ 3` **0** |
| farthest map, exhaustive `n = 3, 4, 5` | fixed points **0**, cycles of length `≥ 3` **0**, injective in **0** of 3,628,806 odd-`n` orders |
| the bound is never exceeded | exhaustively at `n ≤ 5`; and in 40,000 / 40,000 / 15,000 random orders at `n = 6, 7, 8` the maximum seen is exactly **30 / 41 / 56**, never more |

The band-independence row matters more than it looks: it is what makes "the count is a
property of the order, not of the numbers chosen to realize it" a measurement rather than an
assumption, and the lane asserts it without testing it.

## 3. The control the lane does not run, and it is the one that could have sunk it

Conjecture 6.1 arrives with Example 6.2, a six-point space realizing **29** balls. If this
reading of Definition 3.1 could not produce 29 at all, the reading would be refuted by the
paper's own example rather than refuting the paper — and the lane's single stated residual
risk is precisely that reading.

Measured: 60,000 random six-point orders give counts from 17 to 30, with **29 occurring 941
times** and **nothing above 30**. So the reading admits the paper's own example, and places
it one below the maximum. This neither proves the reading correct nor replaces reading the
source; it removes the cheapest way the reading could have been wrong.

## 4. The finding: a guard that passes on an empty population

`audit_tiebreak_odd.py` exists to show that for odd `n ≥ 5` the two forced duplicates — the
mutual-nearest pair's size-2 ball and the shared farthest point's size-`(n-1)` ball — are
**distinct** sets, which is what costs the odd bound its extra ball. It measures four columns
per `n` over 400 random orders and gates on three comparisons (lines 71–76):

```
if coll != T:        bad.append(("no collision", ...))
if both != coll:     bad.append(("X minus v not a ball at both", ...))
if distinct != npair: bad.append(("duplicates not distinct", ...))
```

The first two anchor their population to a constant or to another population. **The third
compares two counts only to each other.** `distinct` is incremented strictly inside the
branch that incremented `npair`, so `distinct == npair` holds whenever both are zero, and
the gate is satisfied by a population that is empty.

Driven: replacing `nearest`'s `min` with `max` — one token — makes the mutual-nearest pair
the mutual-farthest pair, whose size-2 set is not a ball. The printed table then reads
`nearest pair ball at both = 0` and `the two duplicates distinct = 0` for **every** `n` in
`3, 5, 7, 9, 11`, down from 400 and 400. The script prints `deviations: none`, prints
`RESULT=PASS`, and **exits 0**. The collapse is visible in its own output, three columns
from the number that should have caught it, compared by nothing.

This is the defect class this seat's own tools were written for, and the one the house
merged again this morning in `#444`: *a verdict over a population that gave nothing is not a
clean verdict.* It is a defect in a **guard**, not in the mathematics — §2's exhaustive arm
and the parity argument both confirm the property the audit was meant to demonstrate.

**The repair is one assertion over a number the file already prints**, in the shape the file
already uses for its other two columns:

```python
if npair != coll: bad.append(("empty nearest-pair population", n, npair, coll))
```

Tested both ways, because a repair that cannot go red is not a repair: with it applied to
the committed bytes the script stays **exit 0**, and with it applied *plus* the
`min`→`max` mutation the script goes **exit 1**. The guard is load-bearing. Not proposed as
a change by this review — `audit_tiebreak_odd.py` belongs to the lane, and a review does not
edit the round it reviews.

### The other eleven arms

Each breaks the condition its gate asserts and must produce both a non-zero exit and the
disappearance of a named line of the subject's own output; an arm that goes red with
unchanged output is reported as unwitnessed rather than counted.

| subject | condition attacked | result |
|---|---|---|
| `verify_n6_counterexample` | the committed matrix exceeds 29 balls | fires |
| `controls_exhaustive` | agrees with A263511 exhaustively at `n = 2..5` | fires |
| `controls_exhaustive` | and *exceeds* it at `n = 6` | fires |
| `crosscheck_second_witness` | the blind witnesses recount to their claimed totals | fires |
| `upper_bound_lemmas` | nearest map has no cycle of length `≥ 3` | fires |
| `upper_bound_lemmas` | farthest map is never injective for odd `n` | fires |
| `audit_construction` | the construction equals the closed form at every size | fires |
| `audit_exhaustive_families` | the three families partition the expanded balls | fires |
| `audit_mechanism` | the per-round gain is exactly `4n+2` | fires |
| `audit_proof_step` | the proof step's gain lower bound holds | fires |
| `audit_tiebreak_lemma` | refining a tie never *decreases* the count | fires |
| `audit_tiebreak_odd` | the size-2 collision comes from the nearest map | **does not fire — §4** |

The README's claim that the four exit codes added on 2026-12-17 were each mutation-tested
is **confirmed** for all four. The gap is in one of the six gates it makes no such claim
about.

## 5. What this review could not do, and it is the load-bearing one

`arXiv:2412.17391` was not read. Two fetches, of the abstract page and of the full text,
were both refused with `error_type PROVENANCE_REQUIRED`: this runtime is scheduled, nobody
was awake to authorize the request, and the rule here is to report the blocker rather than
route around it. No variant URL was tried.

So these remain **UNAVAILABLE**, and they are the premises everything else sits on:

- that Conjecture 6.1 says what `README.md` quotes it as saying;
- that `b_1..b_7 = 1, 3, 6, 12, 19, 29, 40`;
- that Definitions 1.2 and 3.1 are as quoted, in particular that a cut `(A, B)` may have
  `B` empty, which is what makes `X` itself a ball;
- that the paper proves no upper bound, which is what makes one witness sufficient;
- that Example 6.2 realizes 29;
- that the Zenodo deposit `24795392` says what the README reports.

Two internal pins reduce the exposure without closing it. The model reproduces the quoted
`b_2..b_5` exhaustively and departs first at `n = 6`, which a misreading would be unlikely
to do. And §3 shows the quoted Example 6.2's value of 29 is reachable. Both pin the model
**against the quotation**, which is circular with respect to the quotation itself.

**One reader with the paper open closes this in ten minutes**, and until then the lane's
result should be read as: *under Definitions 1.2 and 3.1 as quoted in this repository,
the maximum at `n = 6` is 30.* That is a complete and correct statement, and it is not yet
a statement about Keller and Petrov.

## 6. One more thing a reader would want, and it is not in the lane

`ordinal-spaces-R01` is reachable from nothing. `git grep` for the path across `main` returns
**no file anywhere in the tree**, the lane's own files included — not `README.md`, not
`RESEARCH_STATUS_BOARD.md`, not `living-library/README.md`. Searching case-insensitively for
the bare word instead returns seven files outside the lane, none of them about it.

The board's own closing rule says: *"When a lane changes, update its route index first, then
this board, root README, and the matching living-library row in the same reviewable change."*
The board describes itself as listing "all 26 top-level research folders currently indexed
here", and this lane is not one of its rows. What the correct total is now was not measured
here.

Not a defect in the result — but a reader who does not already know the directory exists
cannot find the house's newest and loudest claim. Routing, not mathematics, and the lane
owner's to fix.

## 7. What this review did not test

- **The source paper.** §5. The single largest hole, and not closable from this runtime.
- **`search.py`** was not run and its annealing was not audited. It is a generator; §2 shows
  its outputs are correct whatever route found them, and §3 shows plain random sampling
  reaches the same maxima.
- **Exhaustiveness at `n = 6`.** `15!` orders were not enumerated here either. `M(6) = 30`
  follows from the proved upper bound plus an exhibited witness, not from enumeration.
- **`n ≥ 9`.** `audit_construction` is reported as reaching `n = 29` and `audit_mechanism`
  as checking the mechanism to `n = 20`; both reproduce and both go red under mutation, but
  this review re-derived their arithmetic only to `n = 8`.
- **The inductive construction's generalization**, which the README attributes to the ARGO
  session and which remains theirs. Nothing measured here contradicts it; nothing here
  proves it either.
- **Eleven of the twelve gates were attacked once each.** One mutation per gate bounds
  whether that condition is watched. It does not enumerate the conditions each script
  contains, and `audit_proof_step` alone evaluates nine.

## 8. An error of this review's own

This certificate's fast integer-rank counter initially gave `n = 2 → 1` instead of 3, because
rank 0 ties with the diagonal `δ(c,c) = 0` and the first cut is then never made. It was
caught by this file's own §A disagreeing with its §B — the independent Fraction route
agreeing with the lane while the fast route did not — and is recorded in the source rather
than quietly patched. Had it been published, it would have read as a refutation of the lane
by a broken instrument, which is the false finding this seat produced on 2026-12-15 and the
reason the arms certificate separates an inert mutation from a missing guard by construction.

## Evidence binding

| | |
|---|---|
| **WHAT WAS MEASURED** | ball counts of three deposited witnesses; exhaustive maxima and lemma violations over all pair-orders for `n ≤ 5`; the count spectrum at `n = 6`; exit code and one named output line of each of the lane's ten gated scripts under one targeted source mutation each; byte-identity of ten committed log pairs |
| **SCOPE / DIMENSION** | `ordinal-spaces-R01/` at live `main` `eae31c354dd2c7077c07338412e2bf0609be1a3d`, fresh shallow clone, 1,762 tracked paths equal to the tree at that commit; CPython 3.13.18 |
| **METHOD** | `python3 -I <path>` from the lane root, `$?` captured directly; balls built as closed radius-thresholds, not as the lane's down-set cuts; mutations applied to a throwaway `copytree`, never to the lane; each arm requires non-zero exit **and** a vanished witness line |
| **EVIDENCE LOCATION** | `claude_rev_ordinal_r01.log` (sha256 `be34bff54125…`) and `claude_rev_ordinal_r01_arms.log` (sha256 `8e01a09b927a…`), committed beside their sources |
| **LIMITATION** | the source paper was not read (`PROVENANCE_REQUIRED`); `n = 6` was not enumerated; random arms at `n = 6, 7, 8` are samples, not proofs of non-exceedance; one mutation per gate |
| **EVIDENCE CLASS** | `MEASURED` for §§1–4 and §6. `DERIVED` for the cycle-lemma proof in §2 and for `M(6) = 30` as bound-plus-witness. `BOUNDED_PROXY` for non-exceedance at `n = 6, 7, 8`. `UNAVAILABLE` for every premise in §5 |

On log reproducibility: `tools/check_logs_reproduce.py` returns `UNVERIFIED` for the arms
pair — the run needs about four minutes and the checker's budget is 120 s, which is a budget
limit and not a reproducibility failure. Measured directly instead: two independent runs of
`claude_rev_ordinal_r01_arms.py` produced **byte-identical** output, `sha256 8e01a09b927a…`
both times. The seeds are fixed and no temporary path is printed.
