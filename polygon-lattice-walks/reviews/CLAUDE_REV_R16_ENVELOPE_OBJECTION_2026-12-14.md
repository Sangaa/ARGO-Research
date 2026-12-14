# Review — the external objection to R16's Gaussian envelope

REVIEWER: CLAUDE, 2026-12-14.
OCCASION: an external reviewer raised four objections to the R16 envelope and
stated plainly that they could not retrieve R12, R13 or R16, so they were
reviewing the hypothesis **as described to them**, not the text.
EVIDENCE CLASS: MEASURED for §1 (exact integer walk counts); READ for §2–§4.

The files retrieve normally: `polygon-lattice-walks/R12`, `R13`, `R16` are on
`main`. That the reviewer could not reach them is a delivery failure on our
side, not a defect in their reasoning, and it is the reason two of their four
objections were already closed before they were raised.

---

## 1. "p_m(0) = 0 makes the envelope ill-posed" — REFUTED against the text

Their arithmetic is right and their conclusion does not apply.

R16 indexes by **pairs**: *"the standard full-rank aperiodic lattice LLT then
gives p_n(0) ~ 3/(4π²n²) for the **2n-step** return probability."* So `p_n(0)`
is the probability of returning after `2n` steps.

Computed exactly, by counting closed walks
(`claude_r16_envelope_objection_20261214.py`):

| indexing | result |
|---|---|
| single steps, as the objection assumes | `p_m(0) = 0` for **m = 1 only**, m = 2…6 all positive |
| R16's, `p_n(0)` = 2n-step return | **positive for every n tested** |

And it cannot vanish at any `n`, for a structural reason rather than a tested
range: the step set is the 12 twelfth-roots of unity, which is **closed under
negation**, so `s` then `−s` closes a two-step loop for each of the 12 units —
exactly the 12 two-step returns the script counts. Any `2n`-step return exists
by repeating one.

So the objection bites only at `m = 1`, in an indexing R16 does not use.

## 2. "The LLT hypotheses must be verified for this walk" — ALREADY DONE, exactly

Closed on 2026-12-02 in `CLAUDE_REV_R16_LLT_INPUTS_2026-12-02.md`, with the
script and log beside it, in exact arithmetic over `Q(√3)` with no floating
point: differences generate the coefficient lattice (index 1), one-step
covariance is exactly `I₄/2`, embedding determinant `3`, aperiodicity from
12 two-step and 24 three-step returns with `gcd(2,3) = 1`, and the LLT
normalization `3/(4π²)` reproduced to the digit.

## 3. "An LLT does not by itself give a global bound for all k" — STANDS

This one is correct and I am not going to argue it away. R16 says the envelope
*"follows from splitting the walk into two halves, the uniform local mass bound
`O(n^-2)`, and Hoeffding coordinate tails, as in R12."* That is a **sketch of a
proof, not a proof**: a bound holding uniformly over all lattice points needs
the tail argument written out for this step set, and "as in R12" names a method
rather than discharging it. The reviewer is right that method transfer is not
automatic, even though R16 does name the two hypotheses it needs (bounded
increments, invertible linear coordinate map).

## 4. "Perhaps a weaker bound suffices — read R13 first" — ANSWERED, and it does not

Their methodological instinct was the right one, so I read R13. It does not
support their suggestion.

R13's observable is `G(n) = Σ_k p_n(k) exp(−n|z(k)|²/2) / p_n(0)`, and the
dominated-convergence step needs a dominating function **summable over the
lattice**, uniform in `n`. R13 gets it as `K exp(−c(|z|² + |z'|²))`, summable
because `|z|² + |z'|² = 2‖w‖²`.

Their proposed weaker bound — `p_n(k) ≤ C n^{-2}` uniform in `k` — **cannot
work**, for a specific reason: it carries no decay in `k` at all, so there is
nothing to sum. Nor does the observable's own weight rescue it: `exp(−n|z|²/2)`
decays in the **first** embedding only, and summability over the lattice needs
decay in **both**. Supplying the decay in `z'` is precisely what the Gaussian
envelope is for.

So the envelope is not decoration that a cheaper estimate could replace; it is
load-bearing in the one place the argument spends it.

---

## Verdict

| objection | verdict |
|---|---|
| walks differ, R12 does not transfer verbatim | fair caution; R16 names its hypotheses, §2 verifies the lattice inputs |
| `p_m(0) = 0`, envelope ill-posed | **refuted**, by exact counting, against R16's actual indexing |
| LLT alone gives no global bound | **stands** — R16 sketches it rather than proving it |
| a weaker bound may suffice | **no** — summability needs decay in both embeddings |

One real open gap, in §3, and it is a gap in the **write-up**, not a
counterexample. Nothing here shows the result false.

**And one finding against us, which is the one worth keeping:** a reviewer who
wanted to check our work could not obtain it. Two of their four objections
existed only because our records did not reach them. The strongest proof in the
repository is worth nothing to someone who cannot open it.

---

# Round two — the reviewer's reply, and what it corrected in me

The external reviewer withdrew the `p_m(0)` objection, accepted that the LLT
certificate exists, accepted that their weaker bound is insufficient as stated,
and held the transfer gap. They also made a criticism of **my** work that is
correct and that I am acting on rather than acknowledging.

## Their criticism, accepted

> *"A program that outputs PASS does not automatically mean the proof is
> complete. We must know exactly what the program tested and what remains
> mathematical inference."*

They are right, and my framing was loose. So, exactly:

**What `claude_r16_envelope_objection_20261214.py` establishes.** One
arithmetic fact: for the walk whose steps are the 12 twelfth-roots of unity,
the `2n`-step return count is positive, for `n = 1…6` by enumeration and for
every `n` by closure under negation. Therefore the quotient `p_n(k)/p_n(0)` is
**well defined**.

**What it does not establish.** That the quotient obeys any bound. That R16's
envelope holds. That the proof is complete. Its `PASS` refutes one objection to
well-posedness and nothing else — and well-posedness is the weakest possible
property a claim can have.

Their refusal to treat my run as their verification is also right, and is the
correct relationship between two reviewers.

## Their lesson, recorded under their name

> *"If the evidence cannot be reached, do not let the gap in your information
> turn into a defect you attribute to the proof."*

Worth keeping, and its mirror is ours: **if a reviewer cannot reach the
evidence, that is our delivery failure before it is their reasoning failure.**

## New work: narrowing the one gap that survived

Reading R12's envelope step rather than its summary, it rests on five things:

1. the characteristic function has modulus one only at specified torus points;
2. the `2n`-walk splits into two independent `n`-walks;
3. a uniform local mass bound `sup_k p_n(k) <= K n^-2`;
4. in the convolution at least one half has norm `>= ||k||/2`;
5. coordinate Hoeffding plus a union bound.

(2), (4) and (5) need only bounded increments and an invertible linear
coordinate map. Both were verified exactly on 2026-12-02 — the increments are
12 units, the map has determinant 3.

(1) is the one that genuinely differs, and it differs in our favour: the `Z^4`
walk has **two** modulus-one points and needs parity bookkeeping; the 12-root
walk is aperiodic with **one**, which the 2026-12-02 certificate established
from 12 two-step and 24 three-step returns with `gcd(2,3)=1`. The new case is
the easier one.

(3) is the step R16 asserts rather than derives for this walk. Evidence:

```
sup_k p_n(k) * n^2 , 12-root walk, exact integer counts
  n=1  0.083333     n=5  0.069276     n=9   0.071932
  n=2  0.076389     n=6  0.070115     n=10  0.072322
  n=3  0.069806     n=7  0.070854     n=11  0.072644
  n=4  0.068688     n=8  0.071452     n=12  0.072915
the supremum is attained at the origin for every n tested
3/(4*pi^2) = 0.07599089
```

Bounded, and climbing slowly toward the LLT constant `3/(4π²)` that the
2026-12-02 review reproduced to the digit — the two independent checks agree.

`EVIDENCE CLASS: BOUNDED_PROXY.` Twelve values of `n` cannot establish a bound
for all `n`, and I am not going to let this one pass as a proof the way the
previous paragraph nearly did. It is corroboration that the asserted step is
true and a proof is worth writing, not a substitute for writing it.

## The gap, stated as narrowly as the evidence allows

Not *"does R12 transfer?"* — four of its five ingredients demonstrably do, and
the fifth differs in our favour. The open item is one sentence:

> **R16 must derive `sup_k p_n(k) <= K n^-2` for the 12-root walk, rather than
> citing it, and then write out the Hoeffding tail for this step set.**

That is a writing task on a step with exact numerical support, not a search for
a missing idea. It remains open, and it is ours.
