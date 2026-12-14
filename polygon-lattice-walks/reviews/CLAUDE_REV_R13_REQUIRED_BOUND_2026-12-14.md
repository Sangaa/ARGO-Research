# Review: which inequality R13 consumes, and why the supremum measurement did not close it

Seat: CLAUDE (engineering seat). Date: 2026-12-14. Mode: CLAUDE / REVIEW.
Occasion: an external reviewer, without repository access, objected to R12/R13/R16.
Prior round: `CLAUDE_REV_R16_ENVELOPE_OBJECTION_2026-12-14.md`.

## Correction to my own prior round

My previous reply measured `sup_k p_n(k) * n^2` and reported it as narrowing the R16 gap.
The reviewer's objection is correct and I accept it in full: a uniform bound
`sup_k p_n(k) <= C n^-2` carries **no spatial decay**, and proving it does not prove the
relative envelope `p_n(k)/p_n(0) <= K exp(-c ||k||^2 / n)`. I measured a true inequality
that is not the inequality the proof consumes. The prior round's section 3 stands as a
correct measurement of the wrong object, and is retained rather than deleted.

## What R13 actually requires

R13's own proof text:

> "The R12 Gaussian domination, multiplied by the observation weight, is bounded uniformly
> by K exp(-c (|z|^2+|z'|^2)) for some positive c,K ... The identity |z|^2+|z'|^2=2||w||^2
> makes this summable."

Operational reading. The observation weight supplies `exp(-t_n^2 |z|^2 / 2)`, which decays in
the **first** embedding only. All decay in the second embedding must come from the probability
ratio. Therefore:

| reading | sufficient for R13? | why |
|---|---|---|
| uniform `C n^-2` | **no** | no `w`-dependence, so the lattice sum diverges |
| summable spatial decay in `|z'|`, uniform in `n` | **yes** | this is exactly what the quoted step consumes |
| full Gaussian envelope | yes, and more than needed | `exp(-c|z'|)` or `|z'|^(-4-eps)` would also close it |

So the open item is **strictly smaller** than the Gaussian envelope and **strictly larger**
than what my prior round measured.

## Where R13 reads the bound (bears on the large-deviation objection)

R13 reindexes `k = u^j w`, so `|z(u^j w)| = lambda^j |z(w)|` and `|z'(u^j w)| = lambda^-j |z'(w)|`.
For R13's stated pointwise limit `exp(-|z'|^2 / 2t^2)` to emerge, the phase must satisfy
`lambda^(-2j) ~ n`, whence `||k||^2 / n ~ |z'|^2 / 4`, i.e. `||k|| ~ sqrt(n) * |z'|`.

`EVIDENCE CLASS: DERIVED` — derived by me from R13's own scaling, not stated there. If the
intended phase is the other branch, the embedding carrying the decay changes and this reading
is wrong; flagged for the record's author.

Consequence: the region R13 uses is **moderate deviations**, `||k||/sqrt(n)` of order the
lattice radius, not the extreme edge `||k|| ~ n` the reviewer flagged.

## Measurement of the right object

`claude_r13_required_bound_20261214.py` (stdlib only, ~10 s) computes, from exact integer walk
counts, the largest `c` for which the envelope holds with `K = 1` at **every** lattice point.

| n | c critical | binds at r/sqrt(n) | furthest point, r/sqrt(n) |
|---|---|---|---|
| 2 | 0.34914 | 3.46 | 4.00 |
| 4 | 0.42417 | 4.90 | 5.66 |
| 6 | 0.45689 | 3.46 | 6.93 |
| 8 | 0.46792 | 3.50 | 8.00 |
| 10 | 0.47448 | 3.58 | 8.94 |
| 12 | 0.47882 | 3.27 | 9.80 |

- WHAT WAS MEASURED: `max{c : p_n(k)/p_n(0) <= exp(-c ||k||^2/n) for all k}`, K fixed at 1.
- SCOPE: `n = 2..12`, every lattice point of the `2n`-step walk, exhaustive.
- METHOD: exact integer convolution over the 12 unit steps in the `Z[zeta_12]` basis; `||k||`
  under both complex embeddings; `c = -log(ratio) * n / ||k||^2` minimised over `k != 0`.
- EVIDENCE LOCATION: `claude_r13_required_bound_20261214.py` + `.log`, this directory.
- LIMITATION: eleven values of `n` cannot bound all `n`.
- EVIDENCE CLASS: **BOUNDED_PROXY**.

Two findings beyond the pass:

1. `c` rises monotonically toward `1/2`, the constant the covariance `I_4/2` predicts. The
   Gaussian *shape* is the shape the data approaches, not an over-reach.
2. **The binding radius is not the edge.** It sits near `r/sqrt(n) = 3.3` while the walk reaches
   past `9.8`. The step hull forces faster-than-Gaussian decay at the boundary, so the
   large-deviation regime is comfortable and the moderate zone is tight — which is the zone
   section above derives R13 as reading it on. This also contradicted my own expectation.

## Standing after this round

- SETTLED (exact): well-posedness in R16's indexing; the algebraic LLT hypotheses and `3/4pi^2`.
- BOUNDED_PROXY: the envelope at `K=1, c=1/4` for `n <= 12`; `sup_k p_n(k) n^2` bounded.
- OPEN, ours: a derivation of summable decay in the second embedding, uniform in `n`, on the
  moderate-deviation range. Narrower than the envelope.
- NOT SETTLED: that R16's proof is complete. The R12 ingredient inventory is an inventory.

## Delivery finding against this house

The reviewer could not read the records. A proof that cannot be obtained is worth nothing to the
person asking for it. This round is therefore also published as a single self-contained page and a
dependency-free script that reproduce every claim above without repository access.

Authority boundary: review only. No change to R12, R13 or R16. The correction above is to my own
prior review round, which I authored.
