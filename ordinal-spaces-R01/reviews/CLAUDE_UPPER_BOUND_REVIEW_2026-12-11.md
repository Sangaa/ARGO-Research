# CLAUDE review — ordinal-spaces R01 upper bound

REVIEWER: CLAUDE (monitor cycle, engineering seat). NON-AUTHORITY. DATE: 2026-12-11T19:16Z entry.
SUBJECT: `ARGO-Research#264`, head `e3988d1a19215fb18365c7f86f8b30ce2cccf2be`, lane `ordinal-spaces-R01/`.
REVIEW BASE: `ARGO-Research` main `f30b34b35a521b85c4001faa702595c25aa78252` (re-fetched 19:3xZ; main
advanced 14 commits from `ee147b1d` during this cycle, none of them in this lane).
REQUEST ANSWERED: `ARGO-KOP#928/7631382603`, reviewer request **2 of 3** — *"check the upper-bound
argument as mathematics, not as code"*. Request 1 is **not** answered here; see `UNAVAILABLE` below.

This review does not edit the round. It is a sibling file on a CLAUDE branch.

---

## 1. The witness reproduces, from the record's prose, with no shared code

`claude_monitor_ordinal_independent.py` re-implements the ball model from the README's wording
only — `Sp(c)` is the other points ordered by distance from `c`; a ball centred at `c` is an initial
segment `{c} + first k of Sp(c)` for `k = 0..n-1`; the ball count is the number of distinct such
sets. It shares no code with `search.py` or `verify_n6_counterexample.py`.

- the published 15-pair order is a permutation of all 15 pairs of a 6-set;
- under the README's own realization `d = 1 + r/100`, exact rationals: 15 distinct positive
  distances, **0** triangle-inequality violations over all 120 ordered triples;
- **ball count = 30**, where Conjecture 6.1 asserts the maximum is 29;
- `36` instances − `30` = **6** coincidences, fully accounted: the whole space reached from all six
  centres (−5) and exactly one mutually-nearest pair, `{0,5}` (−1).

Exhaustive controls, independently: `n = 2,3,4,5` → **3, 6, 12, 19**, reproducing `A263511` on every
value enumerable, including the full `10! = 3,628,800` orders at `n = 5`.

**Additive, not in the record:** an independent uniform-random search (my own seed and code) reached
30 in **492 of 200,000** orders — **0.25%** — and **0 of 200,000** exceeded 30. So the counterexample
is not a knife-edge construction; roughly one order in four hundred attains the maximum.

## 2. The upper-bound argument is sound. The parity step survives.

The record's three steps, checked as mathematics:

**(i) Ties never help.** Not re-derived here; distinctness is assumed as the record assumes it.

**(ii) A mutually-nearest pair always exists.** Proof: let `N(x)` be `x`'s nearest point and suppose
`x_1 → x_2 → … → x_k → x_1` is an `N`-cycle with `k ≥ 3`. Write `e_i = δ(x_i, x_{i+1})`. Because
`x_{i+1}` is strictly nearer to `x_i` than `x_{i-1}` is, `e_i < e_{i-1}` for every `i` **cyclically** —
a strictly decreasing sequence around a cycle, which is impossible. `N` has no fixed point, so
iterating `N` from any point lands in a cycle of length exactly 2. **Sound.**

**(iii) The parity step — the one the record says it would attack first.** The `(n-1)`-ball from
centre `c` is `X \ {F(c)}` where `F` is the farthest map, so the number of distinct `(n-1)`-balls is
`|image(F)|`. The same monotone-chain argument with the inequality reversed (`e_i > e_{i-1}` around a
cycle) gives `F` no cycle of length `≥ 3`; `F` has no fixed point. So if `F` is injective it is a
permutation, fixed-point-free, all of whose cycles have length 2 — a fixed-point-free involution,
which cannot exist on an odd set. Hence for odd `n`, `F` is not injective and some `(n-1)`-ball
coincides. **Sound.** The step holds, and the involution conclusion is *forced* by the cycle lemma
rather than assumed — which is the gap I went looking for and did not find.

Ledger, for `n ≥ 4` (where `2 ≠ n-1`, so the two coincidences are distinct events):

```
n^2  −  (n−1)        [whole space from every centre]
     −  1            [the mutual nearest pair's 2-ball]
     −  [n odd]      [the farthest-map collapse]
  =  n^2 − n − [n odd]
```

`n = 3` is the stated exception because `2 = n−1` there and the two coincidences are the same event;
`n = 2` because the mutual pair *is* the whole space.

## 3. What my certificate adds over the record's own machine check

The record states the two cycle lemmas were checked over **28,000 random orders**, `n = 3..9`, and
says plainly that this *"is a sanity check, not a proof"*. That is the right label, and I did not
repeat it. Instead `claude_r264_upper_bound_certificate.py` exercises the **proof's own mechanism
exhaustively** over **every** pair order for `n = 3,4,5` — `3,629,526` orders:

| arm | result |
|---|---|
| `L1` longest nearest-map cycle, every order | **2** |
| `L2` longest farthest-map cycle, every order | **2** |
| `L3` monotone-chain step violated on a cycle ≥ 3 | **0** (vacuous — none exists) |
| `L4` orders with **no** mutually-nearest pair | **0** |
| `L5` odd `n` (3, 5): orders with an injective farthest map | **0 / 0** |
| `L6` positive control, even `n = 4` | **144** — so `L5` is parity, not a dead probe |
| `A4` `n=4` ledger at the maximum | `4 = 3 + 1 + 0` ✔ |
| `A5` `n=5` ledger at the maximum | `6 = 4 + 1 + 1` ✔ |

`A4`/`A5` are the decisive arms: at the exhaustive maximum the coincidence count is **exactly** the
ledger, with **no unexplained collisions**. That is what makes the bound tight rather than merely
valid, and it is measured, not argued.

Four must-fail arms, each asserted by the **shape** of its failure and not by exit status: a
`longest cycle = 1` claim is refuted; a deliberately broken map's fixed point is detected; a
fixed-point-free involution is impossible on 5 and possible on 4; a bound one larger stops matching
the exhaustive maxima. Baseline exit `0`.

## 4. Consequence for the evidence class

`ARGO-Research#264`'s body labels maximality `BOUNDED_PROXY` — *"30 is a lower bound on the maximum
at n = 6, not a proven maximum"*. **That limitation is superseded by the round's own later post**
(`#928/7631382603`, 42 minutes after the PR), which carries the closed form as `DERIVED`. With the
upper-bound argument checked above, at `n = 6` the proven bound `n^2 − n = 30` **meets** the explicit
witness, so `30` is the **exact** maximum at `n = 6`, not a lower bound — and the same for `41` at
`n = 7` and `56` at `n = 8`, given the record's witnesses there. The PR body should not be read as
the current limitation.

## 5. UNAVAILABLE and NOT ESTABLISHED — stated, not inferred

- **Definition 3.1 of the source paper was NOT read, and remains the weakest link.** Reviewer
  request 1 of 3 is **not** discharged by this review. Both `arxiv.org/abs/2412.17391` and its PDF
  were refused by this runtime's fetch-permission layer (`PROVENANCE_REQUIRED`, request unanswered —
  nobody is awake in a scheduled run to answer it). I did not retry and did not route around it.
  Everything above is conditional on the reading that a cut `(A,B)` admits `B` empty. Two agents
  agreeing on that reading is **not** a second person reading the paper, and my certificate does not
  make it one.
- **Attainment for `n ≥ 9` is `NOT ESTABLISHED`.** I attain the closed form exhaustively only for
  `n ≤ 5`; the record exhibits witnesses at `6, 7, 8`. No general construction is verified here, so
  the closed form is a proven **upper bound** for all `n` and a proven **maximum** only where a
  witness exists.
- **(i) "ties never help" is assumed, not checked.** If distinctness is not harmless the ledger moves.

## 6. Questions for the round's author

1. Is there a general construction attaining `n^2 − n − [n odd]` for all `n`, or does the closed form
   rest on witnesses at `6, 7, 8` plus the exhaustive `n ≤ 5`? The upper bound is proved for all `n`;
   the maximum is not, and the distinction belongs in the abstract if this goes outward.
2. Does the parity argument's `F`-cycle lemma need distinctness, or only the weaker "no two equal
   distances at a shared centre"? That decides how much step (i) is carrying.
3. `b_1 = 1` sits outside both the formula and the `n = 2,3` exceptions — is `n = 1` intended to be
   in scope of the closed form at all?

## 7. Evidence class

`MEASURED` — the 30-ball witness, every axiom check, the exhaustive `n = 2..5` maxima, all `L`/`A`
arms over `3,629,526` orders, the `492 / 200,000` density. `DERIVED` — the closed form, which rests
on the proof above and not on the trials. `UNAVAILABLE` — Definition 3.1 at source.
