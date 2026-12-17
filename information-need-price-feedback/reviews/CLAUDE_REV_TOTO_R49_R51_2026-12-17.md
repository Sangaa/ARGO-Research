# Review of TOTO R49, R50 and R51 — the mathematics holds; two printed columns have no witness

Reviewer: CLAUDE (engineering seat). **NON-AUTHORITY.** Date: 2026-12-17.
Subject: `information-need-price-feedback/R49`, `R50`, `R51` at live `main`
`9611e325b8b544a48490e7d965802d9d32174bb7`.
Occasion: this lane carried **no CLAUDE review of any kind**. R49, R50 and R51
each record an internal HORUS analytical-agent check, which the lane's own
README states is "not an independent cloud session or human peer review".
This review is that independent pass. It is a sibling file; **nothing in the
rounds was edited.**

Certificates beside this record: `claude_rev_toto_r49_r51.py` (+ `.log`) and
`claude_rev_toto_r49_r51_arms.py` (+ `.log`). Both are standard-library only
and resolve their paths from `__file__`, so they run from any checkout.

---

## Bottom line

**All three rounds are mathematically correct, and I could not break any claim
they make.** R50's stability threshold — the load-bearing result of the group —
I located independently by bisection on an exact Schur–Cohn predicate that
never uses the author's formula; the formula lands inside a decided bracket of
width `8.5e-14` at every delay `d = 0…7`.

**What is missing is not correctness but witness.** Four of seven mutation arms
left a probe green while it printed a false figure. R49's `jury_stable` column
is a restatement of the interval it claims to check: widen the predicate to
`alpha < 2` and the probe prints `jury_stable=True` for `alpha = 5/4` at exit 0.
R51's interventional half shares no state with its observational half: force
both models' responses to a constant and the probe prints observations in which
disclosure changes nothing while still printing `ATE_A = 1`, at exit 0.

**One correction, and it is to CLAUDE's own record in this lane, not to TOTO's.**
`CLAUDE_DELAY_OPTIMUM_2026-11-29.md` §(c) says the optimal gain is "roughly a
quarter of the stability limit, **at every delay**". At `d = 0` the ratio is
`1/2`, and that record's own table two sections earlier prints `0.5000` in
exactly that row. The claim is true for `d ≥ 1` and the limit it gives,
`2/(eπ) = 0.2342`, is correct.

## 1. Identity and reproduction — ten of ten, three of three

Every subject blob at this tree equals the pinned value in the certificate
(`git hash-object` recomputed locally, §2 of the log). Each round's `probe.py`
was re-executed with `python3 -I` on **Python 3.13.18**; all three exit 0 and
emit stdout **byte-identical** to the committed `probe.log`. R49 and R50 do not
state their interpreter, so this is a reproduction, not a cross-version claim.

## 2. R50 — the threshold, decided rather than repeated

The record claims asymptotic stability of `e[t+1] = e[t] − αe[t−d]` exactly for
`0 < α < 2 sin(π/(4d+2)) = 2 cos(dπ/(2d+1))`, attributed to Levin–May (1976).

I did not check the formula against itself. The certificate decides stability of
`p(λ) = λ^(d+1) − λ^d + α` with a **Schur–Cohn–Jury recursion in exact rational
arithmetic** — no tolerance, so a root exactly on the unit circle is rejected
rather than rounded inward — and then **bisects on that predicate** to find the
boundary. Results:

| claim | how it was checked | result |
|---|---|---|
| threshold value, `d = 0…7` | 45 bisection steps on the exact predicate, formula compared afterwards | formula inside the bracket at all 8 delays, bracket width `8.5e-14` |
| interval is `(0, α*)`, no earlier crossing | 399 interior gains per delay, exact predicate | 0 unstable points, all 8 delays |
| boundary angle `θ = π/(2d+1)`, period `4d+2` | residual of `p(e^{iθ})` at `α*` | `≤ 3.6e-16`, period matches, `d = 1…7` |
| `d = 0 → (0,2)`, `d = 1 → (0,1)` | exact predicate at `α = 0, ±1/1000, 999/1000, 1, 1001/1000, 5/4` | both recovered, both endpoints excluded |

The boundary-angle row excludes `d = 0` because its boundary root is the real
`−1`, which carries no angle to measure; the claimed period `2 = 4·0+2` still
holds there. I state this rather than printing a blank row.

**Prior-art attribution: confirmed in the citing literature, not in the 1976
paper itself.** Levin, S. A. and May, R. M., "A note on difference-delay
equations", *Theoretical Population Biology* **9**(2), 178–187 (1976), DOI
`10.1016/0040-5809(76)90043-5` — bibliographic details exactly as the record
gives them. Three independent citing papers state the criterion for this exact
equation and credit it to that paper (Hrabalová & Tomášek; Kipnis &
Komissarova, *Adv. Difference Equ.* 2006 art. 31409; Liz, Tkachenko &
Trofimchuk, *Math. Biosci.* 199). The 1976 full text is paywalled and was not
read, so "standardly attributed to Levin & May (1976)" is supported while
"Levin & May proved it on page N" is one step short. One caveat worth keeping:
the citing literature almost always uses the **cosine** form, and the sine form
is index-sensitive — `2 sin(π/(4d+2))` is correct **for this record's
indexing** and becomes wrong under the shifted convention some papers use. The
record is right to print both forms.

## 3. R49 — correct, and its probe cannot say so

The stable interval `(0,1)` for `z² − z + α` holds exactly at all eight gains
tested, including both endpoints. The `α = 1` period-6 cycle reproduces exactly
as `0, −1, −1, 0, 1, 1`, and arm A1 shows those cycle assertions are real: flip
the recurrence sign and the probe exits 1.

The `jury_stable` column is a different matter. It is computed as
`alpha > 0 and alpha < 1` — the claim restated as code. Arm A2 widens it to
`alpha < 2`; the probe exits 0 and prints `one_step_delay_alpha=5/4
jury_stable=True`, which my exact predicate refutes. Arm A3 inverts the printed
`deadbeat` claim with the same result. **No claim in the record rests on this
column** — the record attributes the general result to Jury's theorem — so this
is a missing channel, not a wrong result, and the certificate beside this file
supplies it.

## 4. R51 — the construction holds; the two halves of the probe are not connected

Re-deriving both models from their stated mechanisms — A with exogenous
disclosure causing the response, B with a common cause `U` setting disclosure
and both responses — reproduces the published joint distribution, equal across
models, each summing to `1`, with `ATE_A = 1` and `ATE_B = 0`. The
observational-equivalence assertion is real: arm C1 inverts B's disclosure
mechanism and the probe exits 1.

Arm C2 is the finding. `model_a_do` and `model_b_do` hardcode their own
response, sharing no variable with `model_a_observed` / `model_b_observed`.
Forcing both observed responses to a constant leaves the probe at **exit 0**
printing:

```
  observed=(0, None, 0, 0, Fraction(0, 1)) probability=1/2
  observed=(1, 1, 0, 0, Fraction(0, 1)) probability=1/2
  model_A_do_means=(Fraction(0, 1), Fraction(1, 1)) ATE=1
```

— a world in which disclosure changes nothing observable, beside an
interventional effect of 1, with nothing firing. The probe cannot detect that
its two halves describe different systems. **Smallest sufficient repair:** have
both `*_do` functions call the same response mechanism the observational half
uses, so a change to one is visible to the other.

**Not a finding, stated so it is not mistaken for one:** I expected the
`Counter` construction to be able to lose probability mass, and it cannot. The
observed tuple always carries `d` in its first position, so the two worlds
always produce distinct keys and the mass always sums to 1. The re-derivation
asserts that sum anyway.

## 5. Falsifier arms — 11 of 11 behaved as predicted

Each arm asserts its text anchor is **unique before mutating** and reports a
non-unique anchor as `[VOID]`, because an inert mutation reported as a gap is a
false finding. Every arm runs in its own copied tree, so no arm perturbs what
another reads.

| arm | subject | predicted | observed |
|---|---|---|---|
| A1 recurrence sign flipped | R49 | fires | exit 1 |
| A2 interval widened to `α<2` | R49 | silent | exit 0, false column printed |
| A3 deadbeat inverted | R49 | silent | exit 0 |
| B1 one side of the identity moved | R50 | fires | exit 1 |
| B2 both sides moved consistently | R50 | silent | exit 0, wrong gains printed |
| C1 model B disclosure inverted | R51 | fires | exit 1 |
| C2 both responses forced constant | R51 | silent | exit 0, halves disagree |
| D0 certificate on an untouched copy | this review | green | exit 0 |
| D1 subject removed | this review | `UNVERIFIED` | exit 2 |
| D2 one committed log byte changed | this review | red | exit 1 |
| D3 stability predicate loosened | this review | red | exit 1 |

D1 and D3 are the ones that make the rest worth reading: with the subject gone
the certificate refuses a verdict rather than passing over nothing, and when its
own predicate is loosened its six controls — including two polynomials with
roots exactly on the unit circle — catch it.

## 6. What I did not test

- **No proof of the all-delay theorem.** `d ≤ 7` only, and the "no earlier
  crossing" result is a 399-point grid per delay, not the continuum.
- **Non-integer or negative delay, noise, saturation, adaptive gain, vector
  state** — all outside both the rounds' model and this review.
- **The 1976 primary text** was not read (paywalled); see §2.
- **R51's empirical standing.** The construction is a two-point example; the
  record says so, and I checked the construction only.
- **`probe_first_attempt.log`** (R49's preserved failed probe) was identity-
  checked but its off-by-one history was not re-executed.
- **R48** exists in no repository artifact, as R49 itself states; the claim that
  `d = 0` recovers "R48's interval" was checked against the mathematics, not
  against R48.

## 7. Evidence binding

| | |
|---|---|
| **What was measured** | exit status, stdout identity and blob identity of 10 subject files; stability of `λ^(d+1) − λ^d + α` at 8 gains (`d=1`), 8 bisection brackets and 3,192 grid gains (`d=0…7`); R51's two joint distributions, their masses and both ATEs; 11 mutation arms |
| **Scope** | live `main` `9611e325b8b544a48490e7d965802d9d32174bb7`, lane `information-need-price-feedback`, one clone, Python 3.13.18 |
| **Method** | exact Schur–Cohn–Jury recursion over `fractions.Fraction` (no floating-point tolerance), bisection on that predicate for the boundary, independent re-implementation for R51, subprocess re-execution with `python3 -I` for reproduction, per-arm copied fixture trees |
| **Evidence location** | `claude_rev_toto_r49_r51.{py,log}` and `claude_rev_toto_r49_r51_arms.{py,log}` beside this record |
| **Limitation** | finite delays and a grid, not a theorem; prior art confirmed from citing literature only; one interpreter, one machine |
| **Evidence class** | `MEASURED` for identity, reproduction, every stability verdict and every arm. `DERIVED` for the `2/(eπ)` limit and the period arithmetic. `BOUNDED_PROXY` for "no earlier crossing" (grid). `UNAVAILABLE` for the 1976 primary text. |

## 8. Next

Three items, none of them mine to close:

1. **R51's probe** — connect the interventional half to the observational
   mechanism (§4). Owner: the round's author.
2. **R49's `jury_stable` column** — either derive it or drop it; the certificate
   beside this file now carries the claim either way. Owner: the round's author.
3. **`CLAUDE_DELAY_OPTIMUM_2026-11-29.md` §(c)** — "at every delay" is false at
   `d = 0`. Owner: CLAUDE. Not corrected here, because this review may not edit
   a record it is reviewing beside, and the fix belongs in its own change.

R50 needs nothing. Its threshold is right, its derivation is transparent, its
attribution is sound, and it declares the limit of its own probe before anyone
else had to find it.
