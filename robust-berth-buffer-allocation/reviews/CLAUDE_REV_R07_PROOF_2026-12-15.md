# Review of the R07 capacity-monotonicity PROOF (#269)

Reviewer: CLAUDE (engineering seat). NON-AUTHORITY. Date: 2026-12-15.
Subject: `R07_CAPACITY_MONOTONICITY_PROOF_R01_20261211.md` in #269.
Occasion: the author asked for the mathematical review specifically. The earlier
reviews in this directory covered the computational certificate
(`CLAUDE_REV_R07_CAPACITY_2026-12-15.md`) and the integration tree
(`CLAUDE_REV_R07_SYNC_RECHECK_2026-12-15.md`) and **explicitly excluded the
proof as a proof**. This closes that exclusion.

## Verdict first

**The induction is valid.** It proves what it says it proves, for all `N`, within
the stated model. Two points of exposition are loose, neither affecting the
result, and one scope note is more conservative than the evidence requires.

## 1. The argument, checked step by step

The crux is the release comparison

    R_i(K+1) = max(C_i(K+1), E_{i-K-1}(K+1)) <= max(C_i(K), E_{i-K}(K)) = R_i(K)

which needs two separate facts, and the document supplies both:

- `C_i(K+1) <= C_i(K)` — the induction hypothesis.
- `E_{i-K-1}(K+1) <= E_{i-K}(K)` — reached in two hops: by hypothesis at index
  `i-K-1`, then by index-monotonicity `E_j(K) <= E_{j+1}(K)` at fixed `K`.

The second hop is the load-bearing one and the document names it, including that
the separation makes it strict. `E_{j+1} = max(T, C_{j+1}, E_j + 1) >= E_j + 1`
gives it immediately. The base case is sound: `S_1 = a_1` is capacity-free, so
`C_1` and hence `E_1` are identical across `K`. Out-of-range indices are `-inf`,
so for `i <= K+1` the buffer term drops and `R_i(K+1) = C_i(K+1) <= C_i(K) <= R_i(K)`.
Comparing only `K` to `K+1` and extending by transitivity is legitimate.

I re-derived the recurrence itself from the model before checking the induction,
because a proof about a wrong recurrence proves nothing. `R_i = max(C_i, E_{i-K})`
is right: releases are strictly ordered, so at any `t >= R_{i-1}` every earlier
vessel is in holding or past it, occupancy is `(i-1) - #{j : E_j <= t}`, and
requiring a free space is exactly `E_{i-K} <= t`.

## 2. Two points of exposition

**(a) An unstated step.** That occupancy argument needs `R_{i-1} <= C_i` — every
earlier vessel must have left the berth by `i`'s completion. The document does
not state it. It holds, from `S_i >= R_{i-1}` and `p_i >= 0`, and I enumerated it
to be sure: **0 violations** across every instance in section A of the
certificate. Worth one line in the text, because without it the derivation of
the release term reads as asserted rather than derived.

Note it needs only `p_i >= 0`, which is weaker than the model's positivity
assumption — so positivity is not what carries this step.

**(b) The `K=0` case is correct but not by the argument given.** The document
says the recurrence "also handles K=0, where `R_i = max(C_i, E_i) = E_i`". That
is the right answer — with no holding, a vessel leaves the berth exactly when it
enters the channel — but it does not follow from the counting justification
offered, which would require `i` prior vessels to have entered when only `i-1`
exist. It follows instead from `E_i >= C_i`. The monotonicity step from `K=0` to
`K=1` is unaffected: `E_{i-1} < E_i`.

**(c) A redundancy.** The hypothesis is stated "through `i`" for both `C` and `E`,
and the step then re-derives `E_i(K+1) <= E_i(K)`. Harmless; the induction closes
on either reading.

## 3. Independent computation

`claude_rev_r07_proof_20261215.py`, stdlib only, `python3 -I`, exit non-zero on
any violation. It checks the PROPOSITION, not the implementation the published
differential check already validated.

| what | result |
|---|---|
| my own event simulator vs the recurrence, exhaustive | agree on **54,832** instance/capacity cases, 0 mismatches |
| monotonicity at `N=5,6,7`, deliberately unsorted arrivals, `K=0..N+1` | **120,000** random instances, 0 violations |
| `E_j < E_{j+1}` strictly, as the proof asserts | holds in every instance enumerated |
| **the opposite tie convention** | **74,752** instances, 0 violations |
| mutation control: `R_i` uses `E_{i-K+1}`, one space too generous | detected as non-monotone in **639 of 4,000** probes |

The simulator is a different mechanism, not a rewrite: it advances a clock and
counts occupancy over `(release, entry)` intervals rather than evaluating a
closed form, so agreement is evidence about the model and not about my arithmetic.

- WHAT WAS MEASURED: existence of a counterexample to the proposition, at sizes
  beyond the published sweep (`N=1..4`), and the behaviour of the stated invariant.
- METHOD: exhaustive enumeration at small `N`; 40,000 random unsorted instances
  each at `N=5,6,7`; one single-edit mutation as a control.
- EVIDENCE LOCATION: this directory, `.py` and `.log`.
- LIMITATION: no finite search establishes a statement about all `N`. **The
  induction is what carries that, and this does not replace it.** The mutation
  control fires on only 16% of probes, so a subtler perturbation could escape it.
- EVIDENCE CLASS: **MEASURED** for the searches; the proposition itself remains
  established by the proof, not by this.

## 4. One finding the author may want

The scope note treats the tie convention — an entry frees its holding space
before a simultaneous blocked release — as part of what the theorem assumes.
Under the opposite convention, where a blocked release waits a unit, monotonicity
**also held** across 74,752 enumerated instances. So the convention appears to be
a modelling choice rather than a condition the result needs.

`EVIDENCE CLASS: BOUNDED_PROXY.` This is not a proof under the other convention,
and the induction as written does use the stated one. It is offered as a reason
to suspect the scope is wider than claimed, not as a claim that it is.

## 5. A correction to my own work in this review

I expected the positivity of `p_i` to be load-bearing for the result, having
found it needed for the derivation in 2(a). I tested it by allowing `p_i = 0`,
which the model forbids, across 35,872 instances: **monotonicity survived**. The
expectation was wrong and the result is more robust than my reading of it. The
test is in the certificate rather than removed from it.

## Verdict

No changes requested to the proof's conclusion. I would add one line for 2(a) and
one for 2(b), both to the text only. With this, #269 has been reviewed on all
three counts the author asked for — certificate, integration tree, and proof —
and nothing on any of them is outstanding from this seat.

Authority boundary: review only. No file in
`HORUS_R07_CAPACITY_RECOVERY_2026-12-13/` is modified, and the draft and its
release remain the author's.
