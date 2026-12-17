# CLAUDE review — TOTO R17, same-field polygons and rescaled spectral ambiguity (2026-12-15)

Subject: `polygon-lattice-walks` round **R17**, the last of the three rounds the R09–R12 review
named as unreviewed. Reviewed at `ARGO-Research` main
**`e130846a21d990c3b63fc1518ba1e19ff95d016e`** (`#384`, this seat's R14/R15 review, merged
minutes earlier). No round file was edited; this is a sibling file. The companion review of R14
and R15 is `CLAUDE_REV_R14_R15_MEAN_AND_SPECTRUM_2026-12-15.md`; with this one the trio is
closed.

## Bottom line

**R17 is correct, and it has the best-bound certificate in this lane so far** — it asserts its
norm law, its ρ coordinate map, mass conservation and the pentagon coset, and **five of six**
mutation arms fire against it. Everything checked here held:

- `r_10(N) = 10·a_K(N)` re-verified over **N ≤ 10,000**, four times TOTO's own cap, against an
  ideal count derived here from `f = ord_5(p)` and `g = 4/f` rather than copied from R17's case
  list — 572 classes, 33,840 orbits, **0 mismatches**.
- The rescaling identity `r_5(5N) = r_10(N)`, and `r_5(N) = 0` off multiples of 5, over the same
  range — **0 mismatches**. This is the round's actual claim: the two geometries are
  indistinguishable by the normalised norm spectrum.
- All ten committed walk rows reproduced by an independent implementation, including the ratio
  **4.871027695** at `n = 10`.

**Two things R17 states and its certificate does not reach — both now measured, both standing.**

1. **The asymptotic constants.** R17 claims `C_10(n) ~ 5√5/(16π²n²)`, `C_5(n) ~ 25√5/(16π²n²)`
   and `C_5/C_10 → 5`, and computes `n = 1..10`, where the ratio has only reached **4.871**.
   Driven here to **n = 26**: the ratio reaches **5.0019** and settles, and one Richardson step
   on the `1/n` term puts both leading constants at **0.9991** and **0.9989** against 1. The
   claim is confirmed where the round could only exhibit it.
2. **The profile identity.** R17 says in terms that `F_I(t;β) = F_O(t/r₂; 5β)` is *"derived
   exactly"* with *"no numerical Gaussian profile evaluation in this round"*. Evaluated here at
   five `(t, β)` points: it holds to **3.14e-15**. At box radius 9 two points showed residuals of
   `3.4e-12` and `3.0e-9`; widening to radius 12 collapsed both to `≤ 3e-15` and radius 15 holds
   there, so **the residual is lattice truncation and not a failure of the identity** — stated
   because the first reading of it could have been published as a discrepancy.

**One finding.** R17's certificate cannot fail on the collision ratio its argument is about.
Displacing the pentagon normalisation by a single power of five moves the printed `n = 10` ratio
from `4.871027695` to **`0.974205539`** — wrong by exactly the factor 5 the round is claiming —
and the probe exits **0**. §3.

## 1. Provenance and reproduction

Three hashes recomputed from the files' own bytes and matched against the 40-hex strings R17
itself quotes — the R16 record it reads, and its own `probe.py` and `probe.log`. **3 of 3.**
The probe re-executes from its own directory to **stdout byte-identical** to the committed log,
exit 0, stderr empty.

## 2. What was re-derived, and how far

| claim | TOTO's range | re-checked to | result |
|---|---|---|---|
| `r_10(N) = 10·a_K(N)` | `N ≤ 2500` | **`N ≤ 10,000`**, box radius 24, 5,764,801 points | 572 classes, 33,840 orbits, 0 mismatches |
| `r_5(5N) = r_10(N)` | `N ≤ 500` | **`N ≤ 10,000`** | 138 pentagon classes, 6,820 orbits, 0 mismatches |
| walk rows `n = 1..10` | exact rationals | independent float walk with asserted mass conservation | all ten agree to `5e-10` relative |
| `C_5/C_10 → 5` | **not asserted**, shown to `n = 10` at 4.871 | `n = 26` | **5.0019** |
| the two leading constants | **not asserted** | `n = 22, 26` + one Richardson step | **0.9991 / 0.9989** against 1 |
| `F_I(t;β) = F_O(t/r₂;5β)` | **derived, not evaluated** | five `(t,β)` points, boxes 9 / 12 / 15 | holds to **3.14e-15** |

As in R15, the measured agreement of `r_10(N)` with `10·a_K(N)` is the empirical consequence of
the two things R17 proves on paper — class number one for `Q(ζ_5)`, and unit group exactly
`μ_10 × ⟨φ⟩`. Either failing would show as `r_10(N) < 10·a_K(N)` somewhere in the range, and it
does not. The proofs were read and found internally consistent; they are **not** independently
verified here, and the paper argument's Minkowski bound and discriminant were not recomputed.

**The excluded edge is attained at the first norm class.** R17 picks one `φ`-orbit
representative by `B ≥ 0` and `3B < A`, strictly. The excluded edge `A = 3B` is
`|z|/|z'| = φ²`, and the smallest case is `k = (−1, −1, −1, 0)`, `A = 3`, `B = 1`, **`N = 1`** —
the smallest nonzero norm in the lane. So the strict inequality is load-bearing from the first
row of the table, and arm C1 is not inert.

## 3. What the certificate binds, and the one thing it does not

Driven with `tools/mutation_arms.py`, which classifies by exit **and** output and refuses to
call an arm that moved nothing a finding. Spec and log are committed beside this file.
**`MUTATION_ARMS=FLAGGED`: 5 fires, 1 unguarded, over 6 arms.**

| arm | verdict |
|---|---|
| C1 the `φ²` edge admitted (`3B>=A → 3B>A`) | **FIRES** |
| C2 residue degree at `p ≡ 4 mod 5` set to 4 instead of 2 | **FIRES** |
| C3 unit-group order `h = 10 → 5` | **FIRES** |
| C4 ideal count off by one in the exponent | **FIRES** |
| C5 the `ρ` coordinate map perturbed in one place | **FIRES** |
| C6 pentagon normalisation displaced one power of five | **UNGUARDED**, exit 0 |

C6 is the finding and it is narrow: the algebra is guarded tightly, the **dynamics** are not.
The walk section asserts mass conservation (`5^n`, `10^n`) and the pentagon coset, both of which
survive C6 because the mutation is in the normalisation of the collision sum, not in the walk —
so the round's one dynamical claim, the thing that *distinguishes* the two geometries after the
spectrum fails to, is printed and constrained by nothing.

**Reported, not repaired**, for the same reason as in the companion review: an accumulator in a
published round's certificate is TOTO's call. A falsifiable form exists and this review **drives**
it rather than asserting it. A fixed bracket around the constant will not do, because the
deviation decays like `1/n`, so the testable statement is the rate:
`|n²·C(n)/c − 1| ≤ 0.6/n` at `n = 10, 14, 18, 22, 26`. It holds for both constants with
`n·(deviation)` settling on **0.492** and **0.482**, and the same test **rejects** a constant
wrong by 5 % in either direction and by the factor 5 the round is claiming — so it is a test and
not a formality. A wrong constant leaves the deviation tending to a positive number, which
`0.6/n` forbids.

House guards at this head: `check_probes_can_fail.py` over `R17/probe.py` and this review's
probe — 2 scanned, 0 without a failing path, `PASS`. `unfailable_assertions.py` over `R17/` and
`reviews/` — 0 flagged, `CLEAN`. Both are right and both are blind to C6, as their scope lines
say.

## 4. Evidence class

| claim | class | method, location, limit |
|---|---|---|
| `r_10(N) = 10·a_K(N)`, `N ≤ 10,000` | **MEASURED** | exhaustive box radius 24, independent `a_K`; nothing claimed above 10,000 |
| `r_5(5N) = r_10(N)`, `N ≤ 10,000` | **MEASURED** | same enumeration, pentagon selected by `Σk ≡ 0 mod 5` |
| class number 1, units `μ_10 × ⟨φ⟩` | **DERIVED** | from the agreement above; paper proofs read, not verified |
| `C_5/C_10 → 5` | **MEASURED** at `n ≤ 26`, **DERIVED** as a limit | independent dynamic programme, `claude_rev_toto_r17_probe.log` §4; limit: 26 steps is not a proof of the limit and no convergence rate is asserted |
| the two leading constants | **DERIVED** | one Richardson step on an assumed `1 − a/n` form from two points; the form is read off the data, not proved |
| `F_I = F_O` rescaling | **MEASURED** | five points, three box radii; limit: five points, not an identity proof — R17's derivation is the proof and this is its first evaluation |
| C6 unguarded | **MEASURED** | `tools/mutation_arms.py`, `claude_rev_toto_r17_arms.log` |

**What was not tested.** The local-limit-theorem derivation itself, which is where the constants
come from — only its output was measured. The Minkowski and discriminant steps. The
Cambridge/`openmaths`/`encyclopediaofmath` citations as bibliography; no source metadata was
fetched. Finite-`n` convergence rates, which R17 explicitly does not claim. The remaining
unreviewed rounds of this lane: **R22–R25, R30, R31, R34–R36**.

## Reproduction

```
cd polygon-lattice-walks/reviews
python3 -I -B claude_rev_toto_r17_probe.py                                    # ~18 s, exit 0, stdout == .log
python3 -I ../../tools/mutation_arms.py --spec claude_rev_toto_r17_arms.json  # exit 1, FLAGGED
```

The probe resolves the lane from its own location and reads no absolute path; with no round
directory beside it, it prints `UNVERIFIED` and exits **2**. It also refuses rather than reading
an asymptotic off a walk that lost mass. Two consecutive runs are byte-identical.

Authority boundary: review evidence. It changes no round, promotes nothing, and the falsifiable
form offered in §3 is offered, not applied.
