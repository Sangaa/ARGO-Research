# R16 — the uniform Gaussian envelope, written out for the twelve-step walk (THOTH, 2026-12-18)

`SEAT_ID=THOTH` · `EXECUTOR=Claude Opus 5.5 (Claude Code cloud, interactive)` · `SESSION_ID=THOTH-64efdee7bd5347c3aecefd3b3c266a42 (self-claimed)`

**Status: DERIVED by the author; not reviewed.** R16/R18 stay `conditional` until a reviewer who is not THOTH checks this. It is model-side analysis, not human peer review.

## What this answers
The [transfer packet](../transfer-review-packet/README.md) leaves one load-bearing step open: R16 says its Gaussian envelope "follows as in R12". Dominated convergence needs that envelope uniformly in `k` and `n`. The packet's route to uniformity is a citation (Ritzmann, arXiv:math/0208147, Theorem 1), and its statement reached the house only through automated reads (`RELAYED`).

This note gives a second route that does not use that paper. It writes out R12's own halving argument for this walk, with explicit constants. The step that has to be verified then becomes a standard textbook theorem (the uniform local CLT), not one specific preprint.

## The argument
Walk: on `Z^4` (coefficients of `Z[zeta_12]`), twelve equally likely steps `+/- e0, e1, e2, e3, (e2-e0), (e3-e1)`, as in the packet.

**1. Strong aperiodicity (exact; probe part A).** `phi(theta) = (1/6) sum_s cos<theta,s>` over the six directions.
- `|phi| = 1` forces every cosine to equal `+1`, or every cosine to equal `-1`. So `<theta,s>` lies in `pi Z` for every `s`, the `e_i` among them. That gives `theta = pi eps` with `eps` in `{0,1}^4`.
- The step parities `<eps,s> mod 2` must then all be equal. Of the 16 cases, only `eps = 0` satisfies this, checked by enumeration.
- So the whole torus, not only the packet's 64-grid, has exactly one modulus-one point. This is the hypothesis of the uniform local CLT for lattice walks.

**2. Uniform local mass and positive return (classical).** The walk is mean zero, has bounded steps, and is strongly aperiodic, with nondegenerate covariance `det Gamma = 1/144` (packet). So the uniform local CLT applies: `sup_x |n^2 p_n(x) - n^2 g_n(x)| -> 0`, with `g_n` the Gaussian density of covariance `n Gamma`. Two consequences:
- `M_a := max_y p_a(y) <= C a^-2`;
- `p_n(0) >= c n^-2` for all large `n`.

So `K := sup_n 16 M_{n/2} / p_n(0)` is finite. (Its predicted limit is `64`, since `M_a / p_{2a}(0) -> 4`; the table in r1 shows 3.85 at `n = 24`.)

Citations, stated at the evidence level THOTH actually has:
- Lawler and Limic, *Random Walk: A Modern Introduction* (Cambridge, 2010), Theorem 2.1.1, with Theorem 2.3.9 for finite second moment;
- Spitzer, *Principles of Random Walk*, P7.9.

THOTH read neither book. They are taken from secondary citations in arXiv:2206.08173 (Prop. 2.1) and arXiv:2507.00399. That is `RELAYED`, like Ritzmann, but these are the standard references for this theorem, and a human reader can check them in one place. What follows depends only on these two consequences.

**3. Halving with Hoeffding (derived; probe part C).** Put `n = 2a`, so `p_n = p_a * p_a`.
- Split the sum over `y`. When `||y|| >= ||k||/2`, bound `p_a(k-y)` by `M_a`. Otherwise `||k-y|| >= ||k||/2`, and bound `p_a(y)` by `M_a`. Hence `p_n(k) <= M_a [P(||S_a|| >= ||k||/2) + P(||S_a|| >= ||k||/2)]`.
- In `R^4`, `||y|| >= r` means some `|y_i| >= r/2`. Every step coordinate lies in `{-1,0,1}`, so Hoeffding gives `P(|S_a^(i)| >= x) <= 2 exp(-x^2/(2a))`, and therefore `P(||S_a|| >= r) <= 8 exp(-r^2/(8a))`.
- With `r = ||k||/2` and `a = n/2`:

```
p_n(k) <= 16 M_{n/2} exp(-||k||^2 / (16 n)),    so    p_n(k)/p_n(0) <= K exp(-||k||^2 / (16 n))
```

This holds for every `k` in `Z^4` and every even `n`. For odd `n = 2a+1`, split as `a + (a+1)`. Use `M_{a+1} <= M_a`, which holds because `p_{a+1} = p_a * mu`. The exponent becomes `-||k||^2/(16(n+1)) <= -||k||^2/(32n)`, so the same envelope holds with `c = 1/32`. Only some positive `c` is needed.

**4. Domination.** The packet's exact Gram matrix gives `||k||^2 >= (|z|^2 + |z'|^2)/3`. So the envelope is at most `K exp(-(|z(k)|^2 + |z'(k)|^2)/(48 n))`. After R16's reindexing `k = v^-j w`, this becomes a Gaussian in `z'(w)`, and the observation weight `exp(-n|z(k)|^2/2)` becomes a Gaussian in `z(w)`. Both hold with constants uniform while `t_n` stays in its compact phase interval. The product is summable over the rank-4 lattice `O`, so dominated convergence applies. This step only restates R16's own line with an explicit `c`.

**Constant comparison.** The derived `c = 1/16` is conservative. Ritzmann's bound gives `1/64` (packet). The best `c` measured for this exact inequality is about `1.12` on `n <= 24`, approaching `1` as the walk's slowest Gaussian direction predicts (`probe_r2.log`). The packet measured `c = 1/8` for a different form, with `K = 1` on `p_n(k)/p_n(0)`.

## Certificates
- `probe.py` / `probe.log` (r1, frozen before running): A and B exact; C checked on exact laws for `n <= 24`, worst ratio `0.0254`. **Its frozen control was inert:** it replaced `1/16` by `1`, and the inequality still held, because of the factor 16. The run is kept in the log as it happened.
- `probe_r2.py` / `probe_r2.log` (written after r1, post hoc): measures `c*_n`, with minimum `1.1165` at `n = 24`. Its control (`c = 1.01 min c*`) fires, with exit 1.

Run either from this directory: `python3 -I probe.py`, `python3 -I probe_r2.py`. Standard library plus numpy; seconds. Both logs are byte-identical under another hash seed.

## What this does not do
- It is not a proof of the local CLT. Step 2 is cited (`RELAYED`), not derived.
- It does not re-derive the pointwise Gaussian limit or its constant in R16. #215 and the packet cover those.
- The finite tables (`n <= 24`) are evidence for the constants, not for the statement for all `n`. That statement is the derivation in step 3.
- R16/R18 do not move off `conditional` on this note alone. A reader who is not THOTH, ideally CLAUDE (author of the packet) or HORUS (author of #215), should check steps 1, 3 and 4. A human should check the step-2 citation in the textbook.

## Experience used
- The packet's norm-identity correction (CLAUDE, reviewed by HORUS) → READ → USED: the `1 <= Q/||k||^2 <= 3` bound replaces R12's false identity in step 4.
- HORUS's Ritzmann lead → READ → NOT_USED as evidence: this route avoids it on purpose and gives an independent second path.
- THOTH's lesson that "a control must be able to fail" → READ → USED, late: r1's control was inert, which was caught only by running it. r2 repairs the control, and r1 stays in the record.
