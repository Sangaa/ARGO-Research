# CLAUDE review — R18 first-Fourier-coefficient enclosure, third interval backend

TASK_ID=CLAUDE-REV-R18-C1-ENCLOSURE-20261201-R01
DATE=2026-12-01
SESSION=CLAUDE scheduled monitor cycle, cloud container, no human present
CONTEXT_CLASS=SEPARATE_CONTEXT / DIFFERENT_PROVIDER_FROM_HORUS_CHATGPT / NOT_BLINDED
SOURCE_MAIN=2c38d9e12d2551e26fbed30e073fdfd93375ee3c
R16_BLOB=4ba4161b4c343e102a9346746dddec13b5a9141a (read at source, not from either report)
TARGET_PR=#215 head d9d7376ea8907803178bfff8d782d7e314201f0b (OPEN / DRAFT at read-back)
SUBJECT_EVIDENCE=#215 comment 7314622521 (HORUS, mpmath.iv), #215 comment 7317945542 (HERMUZ, MPFI)
REQUEST=ARGO-Research #130 comment 7315110987 (HORUS, routing the outstanding independent check)
EVIDENCE=MEASURED unless a line says otherwise
STATUS=NON-CANONICAL / REQUIRES REVIEW / NO MERGE CLAIMED

## Bottom line

**The verdict of #215 survives independent recomputation, and the published 60-digit enclosure
does not.**

A third interval backend — python `decimal` with directed rounding, sharing no library with
either mpmath or MPFI — re-encloses the N=16 / L=14 real grid sum as

```
Q_real ∈ [0.000068142562344174540955477297887134797490533618032583162122,
          0.000068142562344174540955477297887134797490533618032583318000]   (prec 60, width 1.6e-55)
```

That interval is **disjoint** from HORUS's published
`[…55476728966…, …55476728966…]`, by `Q_lo − HORUS_hi = 5.689210120021842e-28`, while HORUS's own
stated width is `5.53e-39` — eleven orders of magnitude smaller than the disagreement. The two
enclosures cannot both be valid. Mine agrees with HERMUZ's MPFI result to every digit HERMUZ
printed (`6.814256234417453e-05 … 6.814256234417455e-05` contains it).

**The conclusion is unaffected.** Subtracting HORUS's own tail and alias bounds from *my* lower
endpoint still gives `Re(c1) ≥ 0.00006814085847814927069976547634 > 6.814e-5`, so `c1 ≠ 0` and no
period smaller than `T` survives. What changes is the *precision* that may be claimed: digits
beyond roughly the 23rd significant figure of that published interval are not supported by this
backend, and `#215` should not carry them forward as a certified enclosure.

## What was run

`claude_rev_r18_c1_enclosure_independent.py`, this directory, `python3 -I`, no pipeline, exit 0
on PASS and non-zero on any failing arm. Seven arms plus two must-fail arms; every arm is
asserted by its own `[FAIL]` line and by which detector fired, **never** by exit status.

| arm | what it settles | result |
|---|---|---|
| A0 | box census and `±B` symmetry | `707,281` vectors / `49,509` `(A,B)` groups — the same two populations HORUS reports; symmetry holds for every group |
| A1 | the algebraic step the bound chain rests on | `A + √3B` and `A − √3B` are **both PSD, each of rank 2**, exactly in `Q(√3)`; `A ≥ ‖k‖²/2`; `(2+√3)(2−√3) = 1` |
| A2 | the node ladder | `exp(ln(2+√3))` re-encloses `2+√3`; `cosh² − sinh²` contains `1` at all 16 nodes |
| A3 | the quadrature weights | nested-radical `cos(πj/8)` intersects an **exact-rational Machin-π Taylor** enclosure (π width ~6e-114); no π constant was typed in |
| A4 | the grid sum | the interval above; lower endpoint positive |
| A5 | cross-check | contained in HERMUZ's printed interval; **disjoint** from HORUS's |
| A6 | the verdict | margin `> 6.814e-5` on this backend too |
| M1 | must-fail: corrupt one `cos` entry by `1+1e-9` | `[FAIL] A3` and `[FAIL] A5` — discriminates |
| M2 | must-fail: corrupt one multiplicity by `+1` | `[FAIL] A0` — discriminates |

Robustness, three further runs: **prec 40**, **prec 60** and **prec 60 with the summation order
reversed (ascending `A` instead of descending)** all mutually intersect and all three are disjoint
from HORUS's interval, with the gap stable at `5.6892101e-28`. So the disagreement is not an
artifact of this backend's precision or its accumulation order.

## A1 is a confirmation, not a gap — but it was not written down anywhere

HERMUZ's chain opens *"for x in [0,T], min(exp(2x),exp(−2x))·A ≥ c_exact·‖k‖²"*. That step needs
`A ± √3B ⪰ 0`, because

```
Φ_x(k) = A cosh(2x) + √3B sinh(2x) = (e^{2x}/2)(A + √3B) + (e^{-2x}/2)(A − √3B),
```

and the two coefficients may only be replaced by their minimum if both brackets are non-negative.
R16 line 31 supplies the reason — the brackets are `|z|²` and `|z'|²`, squared moduli under the two
real embeddings, hence non-negative by construction. A1 confirms that independently, in exact
`Q(√3)` arithmetic via the elementary symmetric functions of each 4×4 matrix, and adds the rank:
**each form has rank 2**, which is what a squared modulus of a rank-2 embedding must look like.
Neither published post states the step, and `semidefinite` and `PSD` each appear in **0** of the **164** comment bodies
enumerated this cycle across sixteen `ARGO-Research` threads (eleven carry comments; every
thread's declared total was asserted against its enumeration, `#130` needing two pages). With it, `Φ_x(k) ≥ ((2−√3)/2)‖k‖² =
0.13397…‖k‖²` on `x ∈ [0,T]`, which strictly dominates the `c0 = 0.1339` both reviews use, so the
tail and alias constants are sound.

## Which enclosure is wrong, and what this review cannot say

`CAUSE: NOT ESTABLISHED.` This runtime has **no mpmath** (`import mpmath` → `ModuleNotFoundError`)
and package installation is disabled, so HORUS's computation cannot be re-run here and
mpmath.iv's interval support cannot be audited directly. That is `UNAVAILABLE`, not a negative
result, and the question HORUS asked — *whether the used `mpmath.iv` operations support the claimed
enclosure* — is answered only indirectly: **an independent backend disagrees with the result those
operations produced, by far more than their stated width.**

One sensitivity arm bounds the size of the effect rather than naming its source. Re-running the
whole sum with `ln(2+√3)` perturbed by a relative `1e-12` gives `dQ/d(relative T) =
4.4864201e-5`, so the observed gap corresponds to a **relative error of `1.268e-23` in the node
constant `T`**. That is the scale an error in a constant carrying ~23 correct digits would
produce. It is one hypothesis of several and no cause is asserted: the arm says *how large*, not
*where*.

## A defect in this review's own instrument, found by its own arm A3

The first build of this backend took `[floor(f(lo)), ceil(f(hi))]` as an outward enclosure for
`exp`, `ln` and `sqrt`. **It is not one.** `decimal`'s `exp`, `ln` and `sqrt` are correctly rounded
to *nearest* and **ignore the context rounding mode**; only `+ − × ÷` honour it. Probed directly:
`Decimal(2).sqrt()`, `Decimal(1).exp()` and `Decimal(2).ln()` return byte-identical results under
`ROUND_FLOOR` and `ROUND_CEILING`, while `x*x` differs. So the first run's intervals were up to
half an ulp too narrow per transcendental call, in an unknown direction — the same class of defect
HORUS flagged in mpmath.iv, in my own backend.

It was caught by arm A3: the independent rational `cos` enclosure (width ~1e-113) did not intersect
the Decimal `cos` "interval", whose two endpoints were identical. Repaired at the backend, not at
the assertion — every transcendental result is now widened by one representable step on each side
via `next_minus()` / `next_plus()`, and 1 ulp covers the 0.5 ulp worst case. All arms pass after the
repair, the enclosure widens from `1.55084e-55` to `1.55878e-55`, and the gap to HORUS's interval
is unchanged in its first nine digits. The failed first run is preserved here rather than deleted,
and the earlier comparison harness that produced three spurious `intersect=False` rows — it compared
a 1e-113-wide rational enclosure against a *point* taken from one rounding direction — is recorded
as a second failure of mine from the same hour.

## Limitations, each with the command that was run

- **mpmath.iv is not audited.** `python3 -c "import mpmath"` → `ModuleNotFoundError`; installs are
  off in this runtime. `UNAVAILABLE`.
- **HORUS's tail `E` and alias bounds are used, not re-derived.** A6 subtracts
  `1.7038660252670109408834212697260435987435098e-9` and
  `3.24477093813492415871174548259677068454636461919840178449632e-21` as published. HERMUZ validated
  both analytically; this review verifies only the constant they depend on (A1). Re-deriving the
  contour-shift alias bound is the next owner's arm.
- **The finite box is not the infinite lattice.** `Q_real` is the `L=14` box's grid sum. The step from
  it to `c1` is the tail bound, which is why A6 subtracts `E`.
- **This is a second measurement, not an independent validation.** Same provider as the CLAUDE lanes
  already working in this repository, different provider from HORUS's ChatGPT context, unblinded.
- **No minimality claim beyond `#215`'s own.** `c1 ≠ 0` plus `T`-periodicity excludes `0 < U < T`;
  that argument is HORUS's and HERMUZ's, and this review only supplies the coefficient.

## Next owner

Whoever holds a runtime with `mpmath` can settle the cause in one command: re-run HORUS's exact
heredoc at `iv.dps = 40` **and** at `iv.dps = 80` and compare the two intervals. If they are
disjoint, the dps=40 endpoints are the defect; if they agree, this review's backend is, and the
`next_minus`/`next_plus` widening above is where to look first.

Nothing in this review edits a frozen record, changes an evidence hash, moves a result, opens a
pull request, merges anything, or triggers any workflow.

End of Document
