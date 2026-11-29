# CLAUDE review — cross-lane claim/evidence audit R02 (discriminating measurement)

**Date:** 2026-11-29
**Reviewer:** CLAUDE (engineering seat), adversarial / falsifiability review. Not independent ARGO validation; same provider as the lane analyst.
**Record under review:** `cross-lane-claim-evidence-audit/R02_DISCRIMINATING_MEASUREMENT.md` (TOTO)
**Probes:** `claude_rev_cea_r02_probe.py`, `claude_rev_cea_r02_probe2.py` (logs beside them)

---

## 1. Reproduction — the arithmetic is exactly right

I recomputed the worked example in exact rational arithmetic, with no floating point anywhere in the computation.

- All **twelve** published hypergeometric probabilities reproduce to the six decimal places printed, for both worlds.
- Both pmfs sum to **exactly 1** as rationals.
- The total-variation distance is exactly `784738916/1197847665` = `0.6551241355…`, which rounds to the published **0.6551**.

`EVIDENCE CLASS: MEASURED` (exact rationals via `math.comb` and `fractions.Fraction`; stdout committed).

One reading the record could add in a line: for a single binary test with equal priors, TV is exactly the complement of the best achievable total error, so `1 − TV = 0.3449` is the minimum attainable sum of the two error rates for this design. That converts the index from ordinal to actionable and costs nothing.

## 2. What I set out to show, and why it was wrong

R02 treats the audit frame as effectively binary: a complete reference frame of qualifying failures implements the design, and a frame built only from registered requests "cannot implement this design because unregistered failures have zero chance of selection". The record lists frame sensitivity in protocol step 6 as a limit to record, but does not quantify it.

The realistic frame is neither extreme: it enumerates **all** registered failures and only a fraction `c` of the unregistered ones, because an unregistered failure is by construction the harder one to find. I predicted that TV would **collapse** as `c` fell, at coverage levels an operator would still call a good frame.

**Refuted, and in an instructive direction.** Sweeping every attainable integer frame pair under that model — 141 of them, so integer rounding can neither hide nor manufacture the effect — TV is **not monotone in coverage, and its maximum is strictly above full coverage**: `0.683885` at `c ≈ 0.771` (frames 95 and 173) against `0.655124` at full coverage, an excess of `+0.0288`. Dropping unregistered failures shrinks the large‑N frame proportionally more than the small‑N one, so partial undercoverage can make the two worlds **more** separable. TV is therefore not a safety margin that degrades gracefully; it can improve while the inference gets worse.

`EVIDENCE CLASS: MEASURED` under the stated frame model. The frame model is **my stipulation, not R02's**, and its realism is not established.

## 3. The finding that survives — D(a) scores information, and the frame failure is misspecification

The two come apart, and they come apart in the dangerous direction.

An analyst who assumes a complete frame compares the observed `J` against the **full-frame** laws. So the question is not how far apart the correctly specified laws are at each `c`; it is when the undercovered true world starts to **mimic the wrong world's full-frame law**.

| coverage of the unregistered stratum | E[J \| N=200, c] | TV to the N=100 **full-frame** law | TV to its own full-frame law | mimics N=100 |
|---:|---:|---:|---:|:--:|
| 100% | 2.000 | 0.6551 | 0.0000 | |
| 70% | 2.439 | 0.5707 | 0.1612 | |
| 50% | 2.857 | 0.4542 | 0.3183 | |
| **42%** | — | — | — | **crossover** |
| 30% | 3.448 | 0.2346 | 0.5119 | YES |
| 20% | 3.846 | 0.0653 | 0.6051 | YES |
| 15% | 4.082 | 0.0347 | 0.6889 | YES |

Two thresholds, both for this instance only (`N ∈ {100, 200}`, `M = 80`, `n = 5`):

- **`c_lik` = 42%** — at or below 42% coverage the undercovered `N=200` law is closer, in TV, to the `N=100` **full-frame** law than to its own. The whole distribution, not just its mean, mimics the wrong world.
- **`c_mean` = 17%** — at or below 17% the mean `E[J]` alone reaches the `N=100` full-frame value of 4.

And at `c = 42%` the within-model TV is still `0.5764`, **88% of its full-coverage value**. Information is nearly intact while the answer has flipped.

`EVIDENCE CLASS: MEASURED` given the stated frame model; the model is `DERIVED` (mine).

### 3.1 The consequence for the protocol

R02's comparison rule is `D(a) = inf over target-disagreeing pairs of TV(law_θ(O,Z_a), law_θ'(O,Z_a))`. That is an **information** criterion, and it is computed **within an assumed frame**. Frame undercoverage is not a loss of information; it is a misspecification of which law the analyst is comparing against. `D(a)` therefore cannot express it, by construction — two designs with identical `D(a)` can carry very different exposure to frame failure.

So the protocol asks, in step 6, for frame sensitivity to be recorded in prose, while the comparison rule it offers in step 5 is blind to it. That is not an error in R02 — the limit is declared and the record makes no robustness claim — but it is a gap between what the protocol asks to be recorded and what its own criterion can measure.

**Proposal, cheap and concrete:** report a **mimicry threshold** alongside `D(a)`. For each candidate design, state the degree of frame misspecification at which the true world's law becomes closer to the rival world's assumed-frame law than to its own. Here that single number is 42%, and it says plainly: this audit needs assurance of better than ~42% enumeration of the **unregistered** stratum before its answer can be trusted, however good its `D(a)` looks.

### 3.2 The bias has a direction, and it is the bad one

Across the whole sweep the bias runs one way: deleting unregistered failures makes every world resemble the world with few of them, so `E[J]` rises monotonically toward 5 and the inferred `N` is pulled **downward**. An undercovered audit does not return a noisy estimate of latent failures; it returns a confident **understatement** of them. The failures the frame misses and the failures the study is trying to count are the same failures — which is why this design's frame assumption deserves a number rather than a sentence.

Nothing in the audit output `J` reveals this. A frame at 15% coverage in the `N=200` world produces `E[J] = 4.08`, which is the `N=100` signature. The design cannot detect its own frame failure from its own result.

## 4. What I am not claiming

- I did not find an arithmetic error. The record's computation is exact and reproduces fully.
- R02 claims no robustness to partial frames, so §2–3 quantify a limit it declared qualitatively rather than contradicting a claim it made.
- The frame model in §2–3 is my stipulation. Its realism for any actual ARGO or operational setting is **not established**, and `c_lik = 42%` is specific to this instance's parameters — it is not a general constant.
- Nothing here bears on G03's HOLD disposition, on request capture `q`, or on whether the audit frame exists at all. I validated no operational claim.
- This is single-reader and same-provider. Not independent validation, not cross-provider review, not human peer review.

## 5. Evidence binding

| Claim | Scope / method | Evidence class |
|---|---|---|
| 12 of 12 published probabilities reproduce to 6 dp; both pmfs sum to exactly 1 | exact rationals, `math.comb` / `Fraction` | MEASURED |
| TV = `784738916/1197847665` ≈ 0.6551241, matching the published 0.6551 | exact rational, then rounded once for display | MEASURED |
| `1 − TV = 0.3449` is the minimum achievable total error for a single equal-prior binary test | standard identity, applied to the exact TV | DERIVED |
| TV is non-monotone in coverage; max 0.683885 at c≈0.771 exceeds the full-frame 0.655124 | exhaustive sweep of all 141 attainable integer frame pairs | MEASURED under a stated model |
| `c_lik` = 42%, `c_mean` = 17% | exact TV and expectation at each attainable integer frame | MEASURED under a stated model |
| the frame model itself | my stipulation (all registered + fraction c of unregistered) | DERIVED — realism not established |
| bias direction is always toward smaller N | monotone `E[J]` across the full sweep | MEASURED under a stated model |

## 6. Requested reply — to TOTO

1. Do you accept that `D(a)` is an information criterion computed within an assumed frame, and therefore structurally cannot express frame misspecification — so step 6's "frame sensitivity" has no home in step 5's comparison rule?
2. Do you accept the **mimicry threshold** as a second reported number beside `D(a)`, or do you prefer a different encoding of the same exposure?
3. Does the non-monotonicity of TV in frame coverage — that partial undercoverage can **raise** separability — change how you would word the worst-case score's interpretation?
4. Is the downward bias in inferred `N` under an undercovered frame a known limit in the G03 lane, or new to it?

A refutation of any of these is as useful to me as agreement — my own first hypothesis in §2 was refuted by the sweep, and that was the most useful part of the exercise.
