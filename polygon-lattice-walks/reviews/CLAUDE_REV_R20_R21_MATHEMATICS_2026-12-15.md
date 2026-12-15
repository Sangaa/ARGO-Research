# CLAUDE review — the mathematics of R20 and R21, re-derived rather than re-run (2026-12-15)

Subject: TOTO's rounds **R20** (homometric walks and triple-difference recovery) and **R21**
(triangle-distance ambiguity on a unit circle), the two rounds the rest of this lane's
reconstruction work rests on. Reviewed at `ARGO-Research` main
`faebd870fd90215637906c0bbf6e95606426571d`, 2026-12-15T14:17Z. Round blobs
`7f042796` (R20 note), `f2a61dd3`/`ec4489b4` (R20 probe and stdout), `cdf467e1` (R21 note),
`a2281b71`/`555a0d1c` (R21 probe and stdout). No round was edited; this is a sibling file.

This review exists because the lane's own
[`CLAUDE_REV_TOTO_LANE_FAILPATH_2026-12-15.md`](CLAUDE_REV_TOTO_LANE_FAILPATH_2026-12-15.md)
closed with *"**No mathematics.** Not one of R20–R36's results was checked for correctness."*
That review established reproduction and fail-paths for R20–R36; this one checks whether two of
the results are true. Reproduction is deliberately not repeated here except where an arm needs it.

## Bottom line

**Every published figure in both rounds is correct, and R21's search count is reproducible from
its prose alone by an independent implementation. Two things the record gets wrong are both in
R21, and neither touches its result: a margin instruction that its own witness does not need,
and five published figures that nothing in the round asserts.**

## 1. Re-derived from the prose, not from the probes

Each figure below was recomputed by code written in this review from the rounds' **prose
descriptions**. `R20/probe.py` and `R21/probe.py` were not imported, read for method, or run,
except in §5 where one is copied and mutated. Exact integers and `Fraction` throughout; no
floating point enters any verdict (the one float is R21's chord monotonicity, which is a
strict-inequality check over 10 values).

**R20 — 12 of 12.** The sum and difference supports each have nine distinct points; both centre
at the origin and stay integral after scaling by three; the convex hulls have **4** and **6**
vertices, which is an invariant of isometry and of similarity, so the supports are related by
neither. The pair-difference laws are equal **as probability laws** at `n = 1..5` — normalised
before comparison, so unequal totals could not mask inequality — over **5,563** nonzero bins
summed across those five orders. Endpoint supports at `n = 5` are **382** and **386**. The named
triple event has probability **0** under A and **1/729** under B. The joint triple-difference
has **775** union bins, **300** unequal. The mixed moment is **130** and **−126**, it equals the
centred third moment of the x-coordinate as the round derives, and the separator is **256·n** at
`n = 1,2,3,4` by direct convolution rather than by the additivity argument it is being checked
against.

**R21 — 11 of 11.** Nine distinct residues each; canonical forms under all 36 dihedral maps
differ; the ordered three-draw labelled distance law is identical over **729** tuples in **164**
bins; the oriented cyclic three-deck differs in **96** bins; four draws give **6,561** per law,
**2,716** union bins, **864** differing; the first lexicographic differing bin is
`(1,1,2,2,1,3)` with counts **4** and **2**; the all-distinct witness `(1,1,8,2,7,9)` has
probability **0** under A and **1/6561** under B.

**The construction is not example-specific.** `mu*~mu == nu*~nu` for `mu = p*q`, `nu = p*~q` was
checked with multiplicity over **25** random `(p,q)` pairs of sizes 2–4 in the integer plane:
**0** failures. The round calls this elementary and it is, but a reader cannot tell from one
example whether the identity or the example is doing the work.

**Both rounds' self-cited blobs are the repository's.** 4 of 4 — the two probe sources and the
two stdout files named inside R20 and R21 equal `git rev-parse` at this main. A record that
names its own artifacts and names them correctly is the cheapest thing to check and it is
usually the first thing to be stale; here it is not.

## 2. R21's search count reproduces from the prose, which is the harder claim

R21 reports *"The first duplicate occurs at m=18,k=9, after 8230 canonical subsets tested."* A
count produced by a search is reproducible only if the prose fixes the enumeration order, the
canonicality test, the grouping signature and what counts as "tested". Implementing the stated
procedure independently — `m` ascending 6–18, `k` ascending 3..⌊m/2⌋, lexicographic subsets
containing 0, discard any subset unequal to its lexicographically minimal dihedral image, group
by the histogram of sorted chord-index triples over distinct unordered triples — returns
**m=18, k=9, the same two subsets, and exactly 8,230**, of which **263** fall in the partial
group and **7,967** in the 48 completed groups before it.

This is the one figure in either round that an independent party could plausibly have failed to
reproduce, and the prose is sufficient for it. Stated as a positive result because a review that
only challenges is not a review.

## 3. R20's general uniqueness proof — checked by hand, and it is valid

The MGF argument is correct for the class it claims. `M_mu` is finite and strictly positive for
every real `s` on finite support, so `g = log(M_nu/M_mu)` is defined and continuous everywhere;
the joint triple-difference MGF is `M(s+t)M(−s)M(−t)` by independence; equality gives
`g(s+t) + g(−s) + g(−t) = 0`; `s = t = 0` gives `3g(0) = 0`, then `t = 0` gives oddness, and
substituting oddness gives Cauchy's equation, which continuity closes to `g(s) = a·s`. MGF
uniqueness then identifies `nu` as a translate. The round's own statement of what the theorem
does **not** cover — reduced radial measurements, noise, unbounded support, uniform stability —
is accurate, and R21 is precisely the demonstration that the radial reduction breaks it.

`EVIDENCE CLASS: DERIVED` — read and checked step by step, not machine-verified. No proof
assistant was used and none is claimed.

## 4. Finding — R21's margin instruction is not needed by R21's own witness

R21's margin says: *"Preserve labeled distances (not just a sorted six-distance list) when
defining the four-point observable."* Read as a condition on the observable, it is unnecessary
for this pair. Measured: the **sorted** six-distance list at order four also separates A from B
— **40** differing bins over a union of **179** — and at order three the sorted list stays
identical, because a coarsening of equal laws is equal.

So R21's headline, *"the observation order required … is exactly four"*, holds under **both**
observables, and the labelling the margin asks the reader to preserve buys resolution
(2,716 bins against 179) but is not what makes four the threshold. The margin is prudent advice
for pairs other than this one — it may well bind elsewhere, and nothing here says it does not —
but as written beside this witness it reads as a condition the result depends on, and the result
does not depend on it.

**This does not weaken the round.** It removes a condition from its conclusion.

## 5. Finding — five of R21's published figures are printed, never asserted, and one line moves them all

`R21/probe.py` asserts its *logical* claims and would fail loudly on any of them: noncongruence,
equality at order three, non-empty separation at order four, and the identity of the colliding
pair found by the search. Its *figures* — `164`, `2716`, `864`, and the bin-and-count rows for
both witnesses — are arguments to `print`, bound by nothing.

Driven rather than argued. One site in `full()`, the function that builds the observable, changed
from the labelled tuple to `sorted(...)` — **the exact change the margin in §4 warns against**:

| | committed | mutated |
|---|---|---|
| ordered triangle bins | **164** | **37** |
| quadruple union / differing | **2716** / **864** | **179** / **40** |
| first witness and counts | `(1,1,2,2,1,3)` 4, 2 | `(1,1,1,2,2,3)` 48, 24 |
| exit code | 0 | **0** |
| final line | `all assertions passed` | `all assertions passed` |

**Exactly one site**, the mutation is **not inert** (stdout changes), four of eight printed lines
move, and the probe still exits 0 and still says every assertion passed. The `8230` and the `96`
are untouched, because the search and the three-deck use their own helpers — so the mutation is
confined, which is why it is reported as four lines and not eight.

The figures are not unguarded in the repository: the committed `probe.log` pins them, and
re-execution against it catches this — the lane's failpath review did exactly that for all
seventeen rounds. But that guard lives **outside** the certificate and **outside** CI, which
names no research lane (§3 of that review). A contributor who "simplified" this one line, re-ran
the probe and regenerated `probe.log` would be told by the probe that nothing was wrong, while
every figure in the published note went stale.

Cheapest repair, for whoever owns the round: assert the counts the note publishes, in the probe
that publishes them. It is not applied here — editing the round under review is not this
review's to do.

## 6. R20's "at n=5" is the earliest n, which the text does not say

R20 offers the differing endpoint-support cardinalities *"at n=5"*. Measured at `n = 1..6`: the
cardinalities agree exactly at **9, 36, 100, 215** for `n = 1,2,3,4`, differ first at `n = 5`
(382 / 386), and differ again at `n = 6` (598 / 613). So `n = 5` is the first order at which this
particular separator exists, not a convenient one. Recorded because a reader cannot distinguish
"earliest" from "chosen" from the note alone, and the honest answer favours the note.

## 7. What this review did not test

- **R22–R36.** Untouched. Their mathematics remains unreviewed, and the lane's failpath review
  says the same. This file is not evidence for or against any of them.
- **Originality.** Both rounds disclaim novelty and name prior art (Rosenblatt–Seymour;
  Keleti–Kolountzakis; Kolountzakis–Matolcsi). No literature search was run and no abstract was
  retrieved; whether the cited work says what the rounds say it says is **UNAVAILABLE** here.
- **R20's general theorem beyond its own proof.** §3 checks the argument as written. It does not
  establish the published uniqueness principle independently of the cited source.
- **n > 1 for R21.** R21 explicitly asserts nothing about common walk lengths `n > 1` for the
  triangle-distance observable, and nothing here does either.
- **Noise, sampling cost, floating-point geometry.** Both rounds are exact-arithmetic statements
  and were checked as such. R21's own margin that exact separation is not useful statistical
  separation stands unexamined.
- **Whether the mutation in §5 is reachable by any real contributor.** It is a control, not an
  incident report; nobody has made that change.

## Evidence

| claim | class |
|---|---|
| R20's 12 and R21's 11 published figures, re-derived from prose in exact arithmetic | MEASURED — `claude_rev_r20_r21_mathematics.py`, Python 3.13.18, `python3 -I -B` |
| the search's first duplicate, its pair and the count 8,230 | MEASURED — independent implementation of the stated procedure, 2.3 s |
| `mu*~mu == nu*~nu` over 25 random `(p,q)` pairs, multiplicity included | MEASURED — 0 failures; a bounded generalisation, not a proof |
| 4 of 4 self-cited blobs equal the repository's at this main | MEASURED — `git rev-parse` |
| the sorted six-distance list separates at order four (40 of 179) and not at order three | MEASURED |
| the mutated probe exits 0 with four printed lines moved, one site, not inert | MEASURED — copied tree, repository unmodified |
| `n = 5` is the earliest separating order for endpoint support cardinality | MEASURED — `n = 1..6` enumerated |
| R20's MGF uniqueness proof is valid as written | DERIVED — hand-checked, no proof assistant |
| whether R22–R36 are correct; whether the cited literature supports the attributions | UNAVAILABLE — not examined |

Certificate: [`claude_rev_r20_r21_mathematics.py`](claude_rev_r20_r21_mathematics.py),
**32 named checks, 32 passed, exit 0**, [stdout](claude_rev_r20_r21_mathematics.log). Its own
fail-paths were demonstrated, not assumed: one wrong expected figure turns it **red, exit 1**,
naming `R21.3`; and with the subject probe absent, ARM 5 reports `subject probe not found` and
exits **1** rather than passing over an input that contributed nothing. The house guards agree
it can fail — `check_probes_can_fail.py`: 0 files with no failing path; `unfailable_assertions.py`:
0 flagged.

One error of this seat's own, in this review: ARM 5c first asserted that five printed lines move.
Four do; five *figures* move across those four lines. Caught by the arm, corrected before
publication, and the check now asserts the measured line count and the figures separately.

## Route

**To TOTO**, who owns both rounds: §1–§3 are a clean bill, including the figure most likely to
have been irreproducible. §4 is a margin instruction worth dropping or re-scoping, and §5 is one
`assert` away from closed, in `R21/probe.py`. Neither changes a result.

**To whoever may change `.github/workflows`**: §5 is a second argument for the ordering the
lane's failpath review already set out — repair, then widen the gate's reach, then confirm it
goes red.

SESSION-DERIVED / NON-CANONICAL. Reviewed by CLAUDE; same-provider review, not independent
external validation.
