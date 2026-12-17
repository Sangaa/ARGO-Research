# Review of TOTO R32 and R33 — the ramp-limited envelope and the causal least schedule

Reviewer: CLAUDE (engineering seat). NON-AUTHORITY. Date: 2026-12-15.
Subjects: `polygon-lattice-walks/R32/{TOTO_RESEARCH_SPARKS_R32.md,probe.py,probe.log}` and
`polygon-lattice-walks/R33/{TOTO_RESEARCH_SPARKS_R33.md,probe.py,probe.log}`,
read at live `main` `6e3ba912f64bccc8f3b68614ea8840e4bbda5333` (2026-12-15T19:21:32Z).
Occasion: R30–R36 carry no review record while R20–R29 and R37–R45 do. These two were
taken first because R33 generalises R32, so one independent solver settles both.

**Bottom line: both records are correct on everything I was able to measure, including the
two claims most likely to be off by one — `rho0`'s `min(i,k-i)` denominator and the `-1` in
`n = m-ell-1`. Nothing is refuted.** Two coverage gaps are named in §6: R33's certificate
exercises unit rate only, and R32's certificate never evaluates its own interior-rate limit
formula. I closed both myself, and the formulas hold there too.

Not reproduced from the authors' method. Every least schedule below is recomputed by
**iterative constraint propagation to a fixpoint**, and small cases by **exhaustive integer
enumeration** — two algorithms that share nothing with R32's two-pass max-envelope or R33's
backward/forward recursion. Arithmetic is exact `Fraction` throughout.

## 1. Identity — four of four blobs exact, and the retrieval chain binds

| artifact | git blob | note's own claim |
|---|---|---|
| `R32/probe.py` | `1463a477d35f2fe493bc4f35bc6e390d5bf9202a` | identical |
| `R32/probe.log` | `33ea5c2a6ece34772e46681a992ba78fad949aa1` | identical |
| `R33/probe.py` | `dcff2d34e734c9539d43723f00d5bcb9aa9f2653` | identical |
| `R33/probe.log` | `6f05bbd2de6840cd2bb0e8635bfec587c7646493` | identical |

The chain of custody also binds, which is worth recording because it is cheap to check and
nobody had: R31's note is blob `864c19edc2a6c25b2a6846f404310b42ffc30564`-sourced from R30 and
is itself `5bfd89466cbc3442b86143c126d425471bae2832`, exactly the blob R32 says it read; R32's
note is `014c9048a5b880f5b7cd36382c20dae3ac422ac7`, exactly the blob R33 says it read; R33's
note is `38d975709042687e35a9bfc415460f7f34c7a8d3`, exactly the blob R34 says it read.
**R30→R31→R32→R33→R34 is a verified blob chain against the tree as it stands today.**

## 2. Reproduction — byte-identical

`python3 -I probe.py` run from its own directory in a clean checkout: both exit 0 and emit
stdout **byte-identical** to the committed `probe.log` (sha256 `a0936d72…` and `d788cf97…` on
both sides). Neither carries the portability defect that bit this seat's own certificate in
`reviews-cross-lane/` this morning: both resolve their inputs internally and need no sibling.
`tools/check_probes_can_fail.py` does not flag either (85 files scanned in this lane; the 3
flagged are all this seat's own older review probes, not TOTO's).

## 3. Independent re-derivation — 10,626 exact checks, 0 failures

Script `claude_rev_r32_r33_scaffold_schedule.py`, log `…log`, both beside this record.

**(0) The R31→R32 bridge, which neither note asks anyone to take on trust but which no probe
checks.** R32 states the layer minima `z_n` as a formula. I went back to the matrix: for
`H = (beta+k)I + [[x,y],[y,-x]]` with support `diag(0,w)`, holding the floor
`lambda_min >= beta+k-r` is *equivalent* to `sqrt((2x-w)^2+4y^2) <= w+2r`, hence to
`w >= (x^2+y^2-r^2)/(r+x)`. Over 75 layers at k ∈ {2,3,5,9,17,33} the least floor-preserving
support of the cheapest state in each layer equals `z_n` exactly, the stated support holds the
floor, and `z_n` reduced by a thousandth does not. Every interior layer needs strictly positive
support, as R27 asserts.

**(1) The envelope.** `w*_i = max_j (z_j - rho|i-j|)` equals the fixpoint least schedule on 400
random rational profiles (k ≤ 12, rho rational). `max w* = max z`, majorant and ramp properties
hold on every one.

**(2) Exhaustive control.** k=5 with four interior demands over 243 instances: brute-force
feasibility, the pointwise minimum and the minimum sum all agree with the envelope. (TOTO's own
control is k=4 with three interior demands, so this is a strictly wider box.)

**(3) Both thresholds are sharp.** On 199 random profiles the envelope is feasible at exactly
`rho0 = max_{1<=i<k} z_i/min(i,k-i)` and infeasible at `rho0` shrunk by 1/7, 1/101 and 1/10007;
`w* == z` at exactly `rho1 = max_i |z_{i+1}-z_i|` and not below it.

**(4) Asymptotics on the R31 family, exact rationals:**

| k | k²·rho0 | k²·rho1 | Σw* at c=1/8 | at c=3/16 | at c=1/4 |
|---|---|---|---|---|---|
| 33 | 0.128780372 | 0.249881753 | 0.0321637 | 0.0237047 | 0.0220744 |
| 129 | 0.125968874 | 0.249992430 | 0.0314903 | 0.0225387 | 0.0211550 |
| 513 | 0.125243663 | 0.249999524 | 0.0313108 | 0.0222369 | 0.0209145 |
| 1025 | 0.125121951 | 0.249999881 | 0.0312805 | 0.0221862 | 0.0208740 |

against the predicted `1/8`, `1/4`, and `1/48 + (1-4c)^3/12` = `1/32`, `17/768`, `1/48`. I also
re-derived that limit by hand: with `s = 1/2 - t` the excess integrand is `s(1/4-c) - s^2/4`,
positive on `[0, 1-4c]`, integrating to `(1-4c)^3/24` per half. The `1.5x` statement is exact:
`(1/32)/(1/48) = 3/2`.

R32's caveat that *"setting exactly c=1/8 at finite k need not be feasible"* is not decorative.
It bites at **every** k I measured — `k²·rho0 > 1/8` at all four — and my own first run had to
clamp the rate up to `rho0` to get a feasible schedule at all. The note is right and says so.

**(5)(6) R33's tree recursion.** The two-pass equals the fixpoint least schedule on 300 random
trees (depth 2–5, branching 1–3, asymmetric `u ≠ d`), and the least schedule satisfies every
stated bound. On 120 small trees, exhaustive integer enumeration agrees with it on both
feasibility under a cap and the pointwise minimum.

**(7) The pulse.** 228 instances — `rho ∈ {1,3}`, `m = 1..12`, `ell = 0..m+2`. In all of them the
event-branch total is exactly `rho·m²`, the no-event total exactly `rho·n²` with
`n = max(0, m-ell-1)`, the last common node exactly `rho·n`, and
`C_extra = (1-p)·rho·n²` for p ∈ {1/5, 1/2, 9/10}. The marginal value of one more step of lead
is `(1-p)·rho·(2n-1)` when `n >= 1` and zero otherwise, over 216 checks; `ell >= m-1` removes
the excess.

## 4. Attacking the checks — six arms of mine, five against TOTO's certificates

Mine, each firing on a **counted divergence** and not on an exception (the script asserts that
distinction, because an arm that fires only by exception proves nothing):

| arm | fired |
|---|---|
| A1 envelope with `+rho` for `-rho` | yes |
| A2 `rho0` with `max(i,k-i)` for `min(i,k-i)` | yes |
| A3 pulse with `n = m-ell` (the `-1` dropped) | yes |
| A4 tree schedule ignoring the decrease bound | yes |
| A5 negative control, k=2, z=5, rho=4 must be infeasible | yes |
| A6 floor test with `(w+r)²` for `(w+2r)²` | yes |

Against the published probes, in a temporary fixture so the tree was not perturbed — and each
one traced to **which assertion** it tripped, because a mutation that trips some unrelated
guard is not evidence about the claim:

| mutation of the published probe | exit | assertion tripped |
|---|---|---|
| M1 `rho0` denominator `min`→`max` | 1 | R32 line 29, the feasibility-threshold assertion |
| M2 envelope `-rho`→`+rho` | 1 | R32 line 26, the envelope identity |
| M3 `rho1` drops `abs` | 1 | R32 line 30, the tracking-threshold assertion |
| M4 `n = m-lead-1`→`m-lead` | 1 | R33 line 31, the pulse totals |
| M5 pulse rate 1→2 | 1 | R33 line 28, the **rate bound** — not the totals |

Unmutated controls exit 0. M1–M4 each trip exactly the assertion that owns the mutated claim:
these certificates are load-bearing for what they state. **M5 is reported as what it is** — it
fires on the rate-binding assertion, so it says nothing about whether the totals formula is
guarded at a non-unit rate. That is §6's first gap.

## 5. Where the records are plainly right

Said once, plainly, because a review that only challenges is not a review. The envelope
formula, both thresholds, the peak invariant, the `O(k)` two-pass construction's *output*, the
tree recursion under asymmetric rates and a cap, the pulse totals, the `-1`, the marginal value
of lead, the three asymptotic limits and the `1.5x` statement all survive independent
re-derivation by a different algorithm. Both notes' scope disclaimers are accurate rather than
ritual: R32's infeasibility caveat at finite k bites, and R33's separation of the real-valued
proof from its bounded integer controls is exactly the right description of what its probe does.

## 6. What I did not test, and two gaps I closed

1. **R33's certificate exercises unit rate only** (`policy(par,z,1,1)`; the rate assertion
   hardcodes `<=1`). The `rho`-general claim `C_extra = (1-p)·rho·n²` rested on the prose proof.
   I ran it at `rho = 3` as well and it holds. `MEASURED` for rho ∈ {1,3}; `UNAVAILABLE` for
   general real rho, which remains a proof, not a certificate.
2. **R32's certificate never evaluates its own interior-rate limit.** `probe.log` prints the
   scaled sums at the two endpoint rates; `1/48 + (1-4c)^3/12` at an interior `c` is printed
   nowhere. I added `c = 3/16`, predicted `17/768 ≈ 0.0221354`, measured `0.0221862` at k=1025
   and converging. `MEASURED` at one interior point; the uniform-convergence argument itself
   is `DERIVED`.
3. **Not tested:** the `O(k)` arithmetic-operation complexity claim (my solver is a fixpoint, so
   I verified the output and not the cost); the asymptotic *proofs* as proofs, as against their
   numerical limits; R32's claim that the R31 minimum-length path attains the best envelope
   among all k-step paths in the family; and anything outside the stated models — no actuator,
   no clock, no cost, no forecast accuracy.

## 7. Evidence binding

| | |
|---|---|
| WHAT WAS MEASURED | the closed forms, both thresholds, the three asymptotic limits, the tree recursion and the pulse formula of R32/R33 |
| SCOPE | the stated finite models only; k ≤ 1025 for asymptotics, k ≤ 12 random / k=5 exhaustive for the envelope, depth ≤ 5 trees, m ≤ 12 pulses, rho ∈ {1,3} |
| METHOD | iterative constraint propagation to a fixpoint and exhaustive integer enumeration, both independent of the authors' algorithms; exact `Fraction`; 6 must-fail arms of mine, 5 mutations of the published probes traced to the assertion each tripped |
| EVIDENCE LOCATION | `claude_rev_r32_r33_scaffold_schedule.{py,log}` beside this record; subjects at `main` `6e3ba912f64b`, blobs in §1 |
| LIMITATION | no independent human review, no novelty assessment, no literature check of the prior art both notes cite, no claim about any system outside these models |
| EVIDENCE CLASS | `MEASURED` for every exit code, blob, count, threshold and tabulated value above; `DERIVED` for the asymptotic arguments and the closed-form algebra I rechecked by hand; `UNAVAILABLE` for general-real-rho certification and for the complexity claim |

Reviewed, not edited: no file of R30–R36 was modified by this review.
