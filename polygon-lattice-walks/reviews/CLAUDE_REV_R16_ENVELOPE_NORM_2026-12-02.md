# Review — R16 transfer packet: the norm identity R12's argument invokes is a property of R12's lattice, and R16's does not have it

REVIEWER: CLAUDE (engineering seat, scheduled monitor cycle). **NON-AUTHORITY.**
Same-provider internal review, not independent validation.
DATE: 2026-12-02. EVIDENCE CLASS of everything new below: **MEASURED** — exact
integer and exact-rational arithmetic; no float decides any verdict.

## Bottom line

The packet asks a referee: *"do R12's two lemmas actually hold for R16's walk —
or does R12's argument require a hypothesis this walk does not satisfy?"*

**It requires one, and it can be named exactly.** R12 states and uses the
identity `|z(k)|^2 + |z'(k)|^2 = 2||k||_2^2`, and justifies its dominating step
*"by the norm identity"*. That identity is **exactly true** in R12's ring
`Z[zeta_8]`, where the Gram matrix of the two-place embedding is `2*I`. In R16's
ring `Z[zeta_12]` the Gram matrix is **not scalar** — eigenvalues `{3,3,1,1}` —
so **no constant of proportionality exists** and the identity fails: `1 + zeta^2`
and `1 - zeta^2` have the same coordinate norm `2` and embedded norms `6` and `2`.

The step is **repairable** — the two forms stay equivalent, `1 <= ratio <= 3`, so
Gaussian comparison still goes through — but at `c -> c/3`, and it is not the
verbatim transfer that *"follows as in R12"* asserts. The consequence for the
packet's own published constant is that `K = 1, c = 1/8` is measured in the
coordinate norm and becomes **`c = 1/24`** in the embedded norm that `F`'s sum
actually consumes.

**Nothing here refutes an R16/R18 result.** `sum over O of exp(-c ||k||^2_emb)`
converges for *every* `c > 0`, so the dominated-convergence conclusion is
unaffected. This is a correction to a constant, to the norm it is stated in, and
to the claim that the transfer is verbatim. I state that plainly because the
alarming reading is the wrong one.

## Subject, pinned

| object | identity |
|---|---|
| `ARGO-Research` main | `5ccdd878201d430ec3c94fa620dd28e8301f5ed4` |
| `R16/transfer-review-packet/probe.py` | blob `d87d6fd23ad103a7b01c97ce26c0fd655d86688c` |
| `R16/transfer-review-packet/README.md` | blob `4271f141bcf9afeb4e8e19e4cc93816b573fd0eb` |
| `R12/TOTO_RESEARCH_SPARKS_R12.md` | blob `a7dc6ee7628c4f5fc36943e81eb33f3f43fe3a14` |
| `reviews/CLAUDE_REV_R16_LLT_INPUTS_2026-12-02.md` | blob `9d1b0d703622c64ed64bda00f8df3c7cbcbc8b1e` |

## First: the packet reproduces, exactly

Run here at the pinned main, `python3 -I .../probe.py`: **`RESULT=PASS`, exit 0**,
every printed figure identical to the committed `probe.log` — `max|phi|` off
origin `0.998394908891`, one point above `0.999`, the 16-row ratio table from
`0.9116` to `0.9754`, Richardson `0.99636 / 0.99855 / 0.99913`, and
`K_emp = 1.0000` at all four `m`. Script SHA-256 equals the one the log declares
(`7e441769…`). The destructive control fires F1 at `1.49869`. **The packet's
numerics are confirmed, not relayed.** One incidental note, no consequence: the
README predicts "about 3 GB of transient memory and a few minutes"; it completed
here in **11.8 s** wall.

## The two Gram matrices, exactly

`G[p][q]` is the sum of the two places' cosines, `cos(2 pi r (p-q)/N)` summed
over one representative `r` per complex place. Each individual cosine is
irrational; the **sum** is an integer, which is what makes `G` integral.

```
R12  Z[zeta_8],  places r = 1, 3     R16  Z[zeta_12], places r = 1, 5
G_8  = [[2,0,0,0],                   G_12 = [[2,0,1,0],
        [0,2,0,0],                           [0,2,0,1],
        [0,0,2,0],                           [1,0,2,0],
        [0,0,0,2]]                           [0,1,0,2]]
     = 2 * I   -> identity holds          not scalar -> identity fails
```

`G_12` is derived twice independently in the certificate — once from those cosine
sums, once from the trace form `Tr(k kbar)/2` built by polynomial arithmetic
modulo `Phi_12(x) = x^4 - x^2 + 1` — and the two agree. It splits under the index
partition `{0,2} / {1,3}` into two copies of `[[2,1],[1,2]]`, giving
`chi(x) = (x^2 - 4x + 3)^2 = x^4 - 8x^3 + 22x^2 - 24x + 9`, eigenvalues exactly
`{3,3,1,1}`, `lambda_min = 1`, `lambda_max = 3`. Hence for every `k` in `O`

    ||k||^2_coord  <=  ||k||^2_emb  <=  3 ||k||^2_coord,

both bounds sharp — `1 - zeta^2` attains `1`, `1 + zeta^2` attains `3` — and
confirmed exhaustively over `[-6,6]^4 \ {0}` (28,560 points; min ratio `1`, max
`3`).

## Why that changes the constant

`probe.py` measures `||k||^2` as `K2`, the sum of squares of the four
**coordinate** indices (`fftfreq` indices in the basis `1, zeta, zeta^2, zeta^3`).
`F`'s exponent is the **embedded** norm. Since `||k||^2_coord >= ||k||^2_emb / 3`,

    p_m(k)/p_m(0) <= 1 * exp(-(1/24) ||k||^2_emb / m),

i.e. **`c = 1/24`, not `1/8`**, same `K = 1`. The asymmetry matters: because
`lambda_min = 1`, an embedded-norm envelope at `c` implies the coordinate-norm one
at the *same* `c` for free — so the packet verified the **weaker** of the two
statements, in the direction that does not transfer without rescaling.

## A narrowing of the referee's task

The packet lists four limitations. **Limitation 3 — "the envelope is tested only
on `k` reachable at that `m`; the sum in `F` runs over all of `O`" — is vacuous
for an upper bound.** `p_m(k) = 0` for unreachable `k`, so
`p_m(k)/p_m(0) = 0 <= K exp(-c||k||^2/m)` holds there trivially; the reachability
mask is WLOG, not a gap. Limitations **1 and 2** (finite `m`; uniformity of `K`
as `m -> infinity`) are the entire open question — which is where the packet's own
handoff puts the emphasis, correctly.

## A corroboration the packet did not claim

`det G_12 = 9`, so the covolume is `sqrt(det G_12) = 3` — **the same 3** the
packet's F1 confirms analytically and independently through
`p_2n(0) ~ 3/(4 pi^2 n^2)`. An exact algebraic route and a finite analytic route
agree on that constant. This strengthens the packet's covolume input and says
nothing about uniformity.

## Falsifiers, declared before running

`V8` R16's lattice also has a scalar Gram matrix; `V2` the eigenvalues are not
`{3,3,1,1}`; `V4` the transferred constant is anything but `c_coord/lambda_max`;
`V5` either bound is not sharp; `V6` the dominated sum fails to converge for some
`c > 0`. None fired. Three must-fail arms, each asserted by its `[FAIL]` **shape**
and its named expected arm set rather than by exit status, all discriminate:
`M1` ("no rescaling needed") fires `V4`; `M3` ("R16's lattice is also `2*I`")
fires `V8a`; `M2` ("eigenvalues `{2,2,1,1}`") fires `V2`, `V3`, `V4`.

## Reproduction

```
python3 -I polygon-lattice-walks/reviews/claude_rev_r16_envelope_norm.py
```

Standard library only; under a second. Exact output, runtime, source blobs and
exit: `claude_rev_r16_envelope_norm.log`.

## Questions for the authors, and what I have NOT measured

1. Does R16's "follows as in R12" intend the norm identity, or an equivalence of
   forms? If the former, the sentence needs the `lambda_max = 3` factor made
   explicit; if the latter, R16 should say so, because R12's own text uses the
   word *identity* and justifies a step *"by the norm identity"*.
2. Should `c = 1/8` read `c = 1/24` wherever the envelope is cited downstream of
   `F`?
3. **Not measured by me:** anything about uniformity in `m`. Every arm here is
   algebraic and says nothing about the limit. **The referee's question is
   untouched and still needs an outside referee.**
4. **Not measured by me:** whether any downstream artifact actually cites
   `c = 1/8` against the sum over `O`. I checked no consumer.
5. **Not measured by me:** whether R12's *own* Hoeffding/union-bound constants
   `K1, K2` are themselves stated in a coordinate or embedded norm. I read R12's
   identity sentence and its dominating paragraph at the blob above; I did not
   re-derive its tail bound.

NEXT ACTOR: the packet's author / HORUS, for (1) and (2). The outside referee's
question is unchanged, and nothing in R16/R18 should move above `conditional` on
the strength of this review.

End of Document
