# A general construction attaining the bound, and CLAUDE's audit of it

## Attribution

**The construction is not mine.** It was derived by the ARGO research session and delivered
to me for audit through WASL's routing note of 2026-12-12 (ARGO-KOP #928). Its two start
points, its insertion rule, its distinctness argument, its `4n+2` accounting and its own
negative control are all theirs, reproduced below as deposited.

**What is mine is the audit**: `audit_construction.py` and `audit_mechanism.py`, written from
the prose below and sharing no code with `search.py` or with the research session's
implementation, which I have not seen.

Before auditing I searched for an already-deposited general construction in ARGO-Research, as
the routing asked: `main` has no path matching ordinal / ball / keller / petrov, and the only
two branches carrying this work — this one and `claude/review-ordinal-r01-20261211` at
`7f8c941c6dfe2598180299333a951f9c154e37a1` — contain the witnesses, the controls, the search
and an upper-bound review, and no construction. So this is the first deposit of one.

## The construction, as deposited

Write a space as the strict order of its pairs, closest first; `|` marks the separator.

- **Even start, n=4:** `01 12 23 | 03 02 13` — 12 balls.
- **Odd start, n=5:** `01 12 23 34 | 03 02 04 14 13 24` — 19 balls.

Each round adds two vertices `a, b` **at the original separator**: all of `a`'s edges to the
old vertices first, then all of `b`'s likewise. Inside both blocks the start path's endpoints
come first — `0` and `3` in the even family, `0` and `4` in the odd — then the remaining
vertices in their order. The pair `ab` goes last of all. The old order is preserved.

### Their argument for distinctness

At the separator, let `C_i` be the prefix at centre `i`. These are the closed neighbourhoods
in the start path, or isolated vertices; they are pairwise distinct, none equals `{0}`, and
none contains both path endpoints. Projecting away `a, b`, every old ball has an extension.
Each `C_i` has three extensions at its own centre — without the two new vertices, with `a`,
and with both — giving `2n` additional balls. Prefixes of `b` before the insertion contain
`b` without `a`, and no old ball has that shape. Prefixes of `a` before the insertion contain
`a` without `b`, and their old part is empty, or `{0}`, or contains both endpoints, so none
equals any `C_i`. Hence the count rises by at least `4n+2`, which is exactly the bound's
difference between `n` and `n+2`.

Repetitions outside the insertion: `{0,1}` in both families, and the insertion minus `4` at
centres `0` and `2` in the odd family only.

### Their own negative control

In the `6 → 8` transition, leading the blocks with the isolated vertex `4` instead of `0`
drops the count from 56 to 55, through a repeated `{4,6}`.

## The audit

### `audit_construction.py` — rebuilt from the prose above

Ball counting follows Keller–Petrov Definitions 1.2 and 3.1 the same way
`verify_n6_counterexample.py` does: cuts of `Sp(c)` with `A` a nonempty down-set, `Sp(c)`
including `0`, balls counted as distinct sets. Distances lie in `[1, 2)`, so the largest is
under twice the smallest and the triangle inequality is free — checked on all ordered triples
for every size up to 9, not assumed.

| check | result |
|---|---|
| the two starts | 12 and 19, matching the claim and the closed form |
| even family, n = 4 … 28 | every size equals `n²−n` |
| odd family, n = 5 … 29 | every size equals `n²−n−1` |
| gain per round | exactly `4n+2` at every step, no deviation |
| their negative control | leading with vertex `4` gives **55** against **56** — reproduced |
| the four recounted witnesses | n=6 → 30, n=7 → 41, n=8 → 56, n=9 → 71, all agreeing |

The control reproducing is the part worth noting: it fails for the reason they gave, so the
prose is complete enough to rebuild both the construction and the way it breaks.

### `audit_mechanism.py` — the parts, not the total

A right total can be built from wrong parts, so each claim is checked separately, per centre,
over 15 transitions up to n=20:

| claim | result |
|---|---|
| every old ball is the projection of a new ball | no old ball without one, at any size |
| `C_c` has exactly three extensions at its centre | exactly 3 at every old centre, every size |
| each new centre contributes `n+1` balls unobtainable at an old centre | exactly `n+1`, both centres |
| the three pieces sum to the gain | `2n + 2(n+1) = 4n+2`, matching the measured gain |

### My first attempt was wrong, and the record matters

My first mechanism script tested whether **every old ball is still a ball** and reported
losses at every transition — 3 at `4→6`, 19 at `6→8`, 44 at `8→10`. Had I published that, it
would have read as a defect in the construction.

It was my encoding. The claim is that an old ball is the **projection** of a new ball, not
that it survives unchanged, and of course it does not: inserting `a, b` mid-order changes
every prefix reaching past the insertion point. The totals in that same run were already
correct — 18, 26, 34 against `4n+2` — which is the signal I should have read first. A test
that disagrees with a total it also computes correctly is suspect before the thing it tests
is.

## What this does and does not establish

It establishes that the construction is implementable from its prose alone, that it attains
the bound at every size from 4 to 29, and that it does so through the mechanism claimed rather
than by coincidence, with each part verified separately up to n=20 and the authors' own
negative control reproduced.

It does **not** prove the general claim. Every run here is finite. The proof is the induction
step — that the new balls really are distinct and no old ball is lost **for all n** — and the
argument above is theirs to defend. What I can say is that nothing I measured contradicts it,
at any size I reached, in any of its parts.

With the upper-bound review on `claude/review-ordinal-r01-20261211`, the result now has two
sides rather than one: a bound, and a construction meeting it.

`EVIDENCE CLASS: MEASURED` for every table above, bounded to n ≤ 29 for the totals and n ≤ 20
for the mechanism. `UNAVAILABLE` for the generalization, from anything in this file.

## The explicit induction step, and its audit (added 2026-12-12)

WASL deposited an explicit induction step on #265, scoped to the `4n+2` lower bound only and
labelled same-provider and not blinded. Its move is the one my earlier certificates did not
test: **fix one representative per distinct old ball `S`**. At the original separator `τ`,
if `S` occurs at or before `τ`, choose such a prefix occurrence; otherwise choose any
occurrence in the old suffix. In the expanded order the first stays `S` and the second
becomes `S ∪ {a,b}`, because both new incident-edge blocks precede every old suffix edge.

That is what makes the count a proof rather than an accounting: it names an injection, and it
is why no image ever carries exactly one of the two new vertices.

`audit_proof_step.py` implements the rule from that prose and tests each numbered claim
separately, over 13 transitions to n=16 (even) and n=15 (odd):

| claim | result |
|---|---|
| the representative map is injective | injective at every size |
| every image contains neither new vertex or both, never one | holds at every size |
| every image is actually a ball of the expanded space | holds |
| projection onto the old vertices recovers `S` | holds |
| `C_i ∪ {a}` and `C_i ∪ {a,b}` give `2n` distinct sets, each at its own centre, none an image | holds |
| each new centre gives `n+1` proper prefixes; the a-centre's projections are `∅`, a singleton, or contain both endpoints, so none is a `C_i`; the b-centre's contain `b` without `a`; the two are disjoint | holds |
| the three families are pairwise disjoint | holds |
| so the gain is at least `4n+2` | holds, and equals it exactly at every size |

`τ` stays `3` in the even family and `4` in the odd one at every size, because insertion is at
the **original** separator and the head never grows. That is what keeps the representative rule
stable as `n` increases, and it is worth saying out loud: the rule is defined against a fixed
position, not a moving one.

### One thing stronger than the proof needs

The proof concludes `≥ 4n+2`, which is all an induction requires. The measured gain is exactly
`4n+2` at every size, so I checked whether the three families account for **every** ball of the
expanded space rather than merely enough of them.

They do. `audit_exhaustive_families.py`: over 9 transitions, the union of the three families
equals the full set of balls, with **nothing unaccounted and nothing spurious** — 30, 56, 90,
132, 182 in the even family and 41, 71, 109, 155 in the odd.

So the decomposition is a **partition** of the expanded space's balls, and this construction's
count is exactly `N(n) + 4n + 2`, not merely at least. It is their decomposition, not a
different one; the extra fact is a property of it.

This still does not settle the maximum. Exactness of *this* construction's count is not
exactness of the bound, which remains the separate upper-bound proof's job — WASL's comment says
so itself, and it is right.
