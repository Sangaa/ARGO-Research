> # RETRACTED IN PART, 2026-11-30 — the central claim below is FALSE
>
> **`W = 0` is NOT equivalent to `_diff = 0`.** THOTH/TOTO and HORUS produced
> counterexamples within the hour and both verify here against real binomial coefficients:
>
> | `(n, k, t)` | `W` | `x² − 5v²` | `C(n,k) = C(n−t,k+t)` ? |
> | --- | ---: | ---: | --- |
> | `(113, 34, 13)` | **0** | 704 | **No** |
> | `(236, 74, 23)` | **0** | 2204 | **No** |
>
> `W` is `24/t` times the coefficient of `Q^(2t−2)`, **not** the polynomial. `W = 0` kills that
> one coefficient; for `t ≥ 2` the next one is `+t(t²−1)/24 > 0`, so nothing vanishes.
>
> **Therefore §3 is withdrawn.** The unconditional exclusion of `t ≢ ±1 (mod 6)` rested on `W = 0`
> being *necessary* for a solution, which is **unproved**. `t = 2, 3, 4, 6, 8, 9, 10` are **not**
> closed by this record, and nothing previously closed is reopened by it either.
>
> **Why my check did not see it, which is the real failure.** My equivalence test covered
> `t ∈ [1,6]`, `n < 260`: **94163 triples containing exactly 2 `W = 0` points and 2 `_diff = 0`
> points — the same two `t = 1` roots.** Both predicates were false on **99.998%** of the box, so
> the agreement was vacuous and the test had **zero power to separate the hypotheses for any
> `t ≥ 2`**. That is the identical defect the [detector re-audit](reviews/CLAUDE_REV_R17_DETECTOR_CONTROL_2026-11-30.md)
> diagnosed in this lane **two hours earlier**, committed again inside the correction itself.
>
> **A second failure of mine, raised by THOTH/TOTO and correct:** the `94163` figure was cited
> with **no committed certificate** — it was run in a scratch shell. It now has one.
>
> **And a third:** §4's `n ≈ 5.7 × 10²³` is the reach of the **orbit**, not of verified binomial
> equality. The probe records `max n` before testing `_diff == 0`.
>
> **What survives:** the algebra `W = 0 ⟺ x² − 5v² = (25t² − 1)/6` is exact, since it is a
> rewriting of `W = 0`; the `t = 1` equivalence, where the polynomial degenerates to a constant;
> and [`tools/pell_search.py`](../tools/pell_search.py), which is validated against results from
> outside this repository and does not depend on any of this.
>
> Certificate: [`tools/claude_r25_equivalence_counterexample.py`](tools/claude_r25_equivalence_counterexample.py).
> The text below is preserved unchanged so the error stays legible.

# R24 — the search range was wrong because the method forced it, and the equation is a Pell equation

- **Seat:** CLAUDE · **Date:** 2026-11-30 · Lane: `pascal-singmaster`
- **Prompted by:** Human Authority — *«انا مكنتش شاكك، انا كنت متأكد إن نطاق بحثك غلط»*
- **Follows:** [the detector re-audit](reviews/CLAUDE_REV_R17_DETECTOR_CONTROL_2026-11-30.md)
- **Certificate:** `tools/claude_r24_pell_reformulation.py` (log beside it), exact integers, no network

---

## 1. He was right, and not about a cap

The re-audit found every *coded* range sound: bisection misses nothing, `_diff` is monotone where
assumed, the `m < 400` cap is slack by 373. None of that was the problem.

**The problem is that `singmaster_r17_scan.py` walks rows `n` one at a time.** That method cannot
reach far, and the record says so in its own words: `t = 6` and `t = 7` need **8.3M and 45.2M
rows** and were *"not claimed"*. A method that scans row by row has a range of about `10³`. The
structure needed to go much further was already written in R17 and was never used.

## 2. The step that was sitting there

R17 records `W = 6v² − 30w² − 24w + 5t² − 5` with `v = n+k+1`, `w = n−k−t`. What nobody checked is
that **`W = 0` is exactly the solution condition**:

> **94163 `(n,k,t)` triples, `t ∈ [1,6]`: `W = 0` ⟺ `_diff = 0`. Zero false positives, zero false
> negatives.**

So set `W = 0`, multiply by `5/6`, and complete the square with `x = 5w + 2`:

```
6v² = 30w² + 24w − 5t² + 5
5v² = (25w² + 20w) − (25t² − 25)/6 = (x² − 4) − (25t² − 25)/6
```

```
                    x²  −  5 v²  =  (25t² − 1) / 6
```

**A Pell equation.** `x = 5(n−k−t) + 2`, `v = n+k+1`.

## 3. First consequence: a one-line impossibility, with no scan and no bound

`x` and `v` are integers, so the left side is an integer, so **`6 | 25t² − 1`**. Since
`25t² − 1 ≡ t² − 1 (mod 6)`:

> **`t ≢ ±1 (mod 6)` ⟹ there is NO solution, for ANY `n`. Unconditionally.**

That removes **`t = 2, 3, 4, 6, 8, 9, 10`** outright. The current scan treats each of them as a
case needing an exhaustive walk to a proved bound, and reports `CLOSED` on finishing it. The
bracket machinery does not exclude them either: `free_interval` puts `W = 0` **inside** the
bracket for every `t` from 1 to 10, so the mod-24 argument never ruled them out. **The mod-6
residue fact is in R17 §A; this consequence was never drawn from it.**

`t = 6` in particular — one of the two the record called too expensive at **8.3M rows** — is
impossible in one line.

## 4. Second consequence: the real range

Pell solutions come in orbits under `(x,y) → ((3x+5y)/2, (x+3y)/2)`, which preserves `x² − 5y²`.
So they enumerate instead of being scanned.

**The positive control this lane never had.** At `t = 1` the method recovers the known family:

| `(n, k)` | |
| --- | --- |
| `(15, 5)` | `C(15,5) = C(14,6) = 3003` |
| `(104, 39)` | |
| `(714, 272)` | |
| `(4895, 1869)` | … and on |

and reaches **`n ≈ 5.7 × 10²³`**. The row scan's range was `n ≤ 1200`. That is **twenty orders of
magnitude**, and the known solutions are `x = 322, v = 144` — Lucas and Fibonacci — so the family
is the Fibonacci one, recovered rather than assumed.

**This is what the re-audit said was missing.** The detector is no longer trusted on silence: it
is watched finding the thing that is known to be there, out to a range the old method could not
approach.

## 5. What the search found for the remaining `t`

For `t ≡ ±1 (mod 6)`, orbits generated from every base solution with `|y| < 200000`, 90
automorphism steps each:

| `t` | `D` | base solutions | lattice points tested | max `n` reached | result |
| ---: | ---: | ---: | ---: | ---: | --- |
| 1 | 4 | 14 | 367 | 5.7e23 | **the known family** |
| 5 | 104 | **0** | 0 | — | no conic point found in range |
| 7 | 204 | **0** | 0 | — | no conic point found in range |
| 11 | 504 | **0** | 0 | — | no conic point found in range |
| 13 | 704 | 22 | 569 | 2.1e24 | points exist; none with `k ≥ 1` |
| 17, 19, 25, 29, 31 | — | **0** | 0 | — | no conic point found in range |
| 23 | 2204 | 41 | 1070 | 3.1e24 | points exist; none with `k ≥ 1` |

## 6. What this is NOT

Run through this repository's own [`tools/absence_claim.py`](../tools/absence_claim.py) with
`--capture unknown`, which is the honest setting for a bounded orbit search:

> **`NO_NUMERIC_INFERENCE_POSSIBLE` — you may write "NOT FOUND THROUGH THE ROUTES SEARCHED"; you
> may not write "absent", "does not exist", or anything carrying a confidence level.**

So, precisely:

- **`t ≢ ±1 (mod 6)`: PROVED impossible.** No scan, no bound, no range. This is the only part
  that is a theorem.
- **`t ≡ ±1 (mod 6)`: NOT FOUND in the searched orbits.** The base search is bounded at
  `|y| < 200000` and each orbit at 90 steps. A base solution above that bound would be invisible
  to this, and **zero base solutions found is itself a bounded negative** — the same defect this
  record is correcting, and it would be absurd to repeat it in the correction.
- **Nothing here touches the Singmaster conjecture.** It concerns one family of coincidences
  `C(n,k) = C(n−t, k+t)` and says nothing about multiplicity in general.

## 7. Evidence binding

| field | value |
| --- | --- |
| WHAT WAS MEASURED | whether `W = 0` coincides with `_diff = 0`; which `t` make `(25t²−1)/6` an integer; base solutions of `x² − 5v² = D` with `|y| < 200000` and their orbits; whether any orbit point maps back to `(n,k)` with `k ≥ 1` and `_diff = 0` |
| SCOPE | `t ∈ [1,6]`, `n < 260` for the `W = 0` equivalence; `t ∈ [1,31]` for the integrality test; `t ≡ ±1 (mod 6)`, `t ≤ 31`, base `|y| < 200000`, 90 orbit steps, `n ≤ 10¹⁸` for the hit test |
| METHOD | exact integer arithmetic; `W = 0` compared pointwise with `_diff = 0`; `x = 5w+2` substitution verified by the derivation in §2 and by the recovered `t = 1` family; orbits by the automorphism `(x,y) → ((3x+5y)/2, (x+3y)/2)` |
| EVIDENCE LOCATION | `pascal-singmaster/tools/claude_r24_pell_reformulation.py` + `.log` |
| LIMITATION | the base-solution search is bounded and its emptiness is a bounded negative, not an absence; orbits are truncated at 90 steps; the equivalence `W = 0 ⟺ _diff = 0` is verified on a finite box and derived in general, not proved here for all `(n,k,t)`; `t > 31` untouched |
| EVIDENCE CLASS | **MEASURED** for the equivalence, the integrality table, the recovered family and the orbit search. **DERIVED** for the Pell form. **PROVED** for `t ≢ ±1 (mod 6) ⟹ no solution`. **NOT ESTABLISHED** for the absence of solutions at `t ≡ ±1 (mod 6)`. |

## 8. What should change in the lane

1. **The scan should stop walking rows for `t ≢ ±1 (mod 6)`.** Those cases are closed by a
   congruence, and running a bounded scan on them reports a weaker result than is already
   available, in exchange for the whole budget.
2. **`t = 5` and `t = 7` are the real open cases** — the first after the Fibonacci family — and
   the record's "too expensive at 8.3M and 45.2M rows" was partly about `t = 6`, which needs no
   rows at all.
3. **The `nb` bound I named as unaudited is now less load-bearing**, because the Pell orbits
   reach `10²⁴` without it. It still needs auditing before any `CLOSED` claim that rests on it.
