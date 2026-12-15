# CLAUDE review — the R28/R29 transition barrier, re-derived, and the q<=2 exclusion settled (2026-12-15)

Subject: **R28** (`polygon-lattice-walks/R28`) and **R29** (`polygon-lattice-walks/R29`), the
exact minimax barrier of the R27 exchange trap and its batch-radius dependence. Reviewed at
`ARGO-Research` main **`dae8effb242c1dca77dac56e882a1e52ec584ec3`** (2026-12-15T18:22:11Z).
Neither round was edited; this is a sibling file.

Why these two: the review of this lane's unreviewed rounds filed earlier today
([`CLAUDE_REV_TOTO_LANE_FAILPATH_2026-12-15.md`](CLAUDE_REV_TOTO_LANE_FAILPATH_2026-12-15.md))
states in its own §5 that **no mathematics was checked** for R20–R36. R26 and R27 have since
been checked individually. R28 and R29 are the two rounds that continue R27 directly, and
their results were still unexamined.

## Bottom line

**Both closed forms are correct, and R29's refusal to include `q <= 2` in its threshold
theorem is not caution — it is a necessity. At `q = 2` the equivalence it states is false,
and the number that falsifies it is already printed in R28's own `probe.log`.**

Everything else the two rounds claim about the barrier reproduces under a solver that shares
no code with theirs, in exact rational arithmetic, with no square root taken anywhere that a
verdict depends on.

## 1. What was re-derived, and how it differs from the rounds' own check

Re-running a round's probe reproduces its PASS and establishes nothing. So the minimax value
was recomputed from an **independent solver**: a threshold sweep over the distinct score
values with union-find connectivity, rather than the rounds' minimax Dijkstra, and compared
against the closed form **as written in the prose**, not as coded in the probe.

| claim, as the prose states it | result |
|---|---|
| R28: `F* = f(0, ceil(q/2))` | holds, **q = 1..64**, exactly |
| R29: `n = k-p`, `m = floor(n/2)`; `F_p = f(0,m)` for even `n`, `f(1,m+p-1)` for odd `n` | holds, **q = 1..40, every p — 860 cases**, exactly |
| R29's one-clause reduction: *"R28 is recovered at p=1"* | holds for **both parities**, q = 1..40 |
| at `p = k` the barrier vanishes: peak is the start value `f(0,0)` | holds, q = 1..40 |
| `F_p` nonincreasing in `p` (argued by edge inclusion) | **measured**, q = 1..24, no rise |

The two probes also reproduce here byte for byte, exit 0, empty stderr, and all four declared
blob ids match the hashes the rounds write in their own Execution sections.

## 2. The bridge the rounds stopped measuring

Both rounds rest on the count graph being an exact quotient of the identity graph, and both
check that only at small size — R28 at `q <= 5`, R29 at `q <= 4`. Recomputed here **at the
identity level** — every `k`-subset of the `2k` sources, edges generated as swaps of at most
`p` members — for `q = 5, 6` and `p = 1, 2`: the identity-level minimax equals the
count-level minimax in **4 of 4** cases. The quotient holds where they had not looked.

This does not establish it for every `q` or every `p`; §5 says so.

## 3. The threshold theorem, decided without a square root

`B_p <= G` is equivalent to `F_p <= (k/2 + k*eps)^2`, which is a comparison of two exact
rationals. No tolerance, no radical, no float. Decided that way:

- **q = 3..40: `B_p <= G` exactly for `p >= q`, and for no smaller `p`.** All 38 values. The
  theorem is right in the range it claims.

## 4. The excluded cases — and the one that bites

R29 writes: *"The two smaller q are not included in this threshold theorem."* That sentence
is doing real work:

| q | `B_p <= G` holds for | the theorem's form would require |
|---|---|---|
| 1 | p in {1, 2} | p >= 1 |
| 2 | **p in {1, 2, 3}** | p >= 2 |

- **`q = 2` is a counterexample to the unrestricted equivalence.** `B_1 <= G` while
  `1 < q = 2`, so "iff `p >= q`" is false there. Certified exactly:
  `B_1/G` lies in a rational interval of width `2^-96` around **0.99541799**, strictly below 1.
- **That value is R28's own published figure.** Its `probe.log` row `q 2 squared barrier
  1729/36864 loss/gain 0.99541799` was read out of the committed log and agrees with the
  certified interval to its last printed digit. The counterexample has been sitting in the
  lane's evidence since 27 November, correctly computed, and nothing in either round connects
  it to the threshold statement one round later.
- **`q = 1` is vacuous, not a confirmation.** The equivalence holds there only because
  `p >= q` is every admissible `p`; it has no discriminating content at `q = 1`.

R28's published squared barriers at `q = 1` (`33/256`) and `q = 2` (`1729/36864`) are exact.

**This is a limitation already declared by the round, now measured.** It is not a defect in
R29, and nothing above touches the theorem in its stated `q >= 3` range. What changes is that
a reader can no longer treat `q <= 2` as an untested corner: one of the two is settled against
the unrestricted form.

## 5. The two scaling claims, with the radical bounded instead of printed

Both rounds label their decimal ratios `BOUNDED_PROXY` — floats evaluated after an exact
barrier. Replaced here with directed `isqrt` bounds at 96 binary digits, so every figure below
is an interval, not a print.

**Fixed deficit `n = k - p`.** R29's limit `2*ceil(n/2)^2 - [n odd]` is approached from below:

| n | stated limit | certified `B/G` at q = 8192 |
|---|---|---|
| 1 | 1 | 0.999878 |
| 2 | 2 | 1.999634 |
| 3 | 7 | 6.999268 |
| 4 | 8 | 7.998779 |
| 5 | 17 | 16.998169 |
| 6 | 18 | 17.997437 |

Every interval is within 0.01 of its limit, and the **parity dependence is a separation, not
a rounding artefact**: `n = 3`'s lower bound exceeds `n = 2`'s upper bound by 4.9996.

**The `alpha` form is a limit only.** At `q = 64`, `p = k//2`, the certified ratio is
**568.3669** while `(1-alpha)^2 q^2 / 2` gives **527.8750** — the form understates by
**7.12%**. R29 states it as a limit and is not wrong; this measures what using it as a
finite-`q` approximation would cost. The discrete `ceil(n/2)` is exactly what it smooths away,
which is the round's own point about continuous approximations missing discrete thresholds.

One figure neither round claims, recorded as an observation: for fixed `n` the ratio **rises**
with `q` (n = 2: 1.9538 at q = 64 to 1.9996 at q = 8192). Monotonicity was measured on five
points, not proved.

## 6. Driven arms

Nine, each run before the verdict is printed. Four drive this certificate's **own** refusal
path rather than the subject's:

| arm | result |
|---|---|
| A — prediction moved by one unit of `1/D^2`, through §1–3's own comparison | rejected |
| B — even branch applied to odd `n` | rejected in **110 of 110** odd cases |
| C — batch radius 0, no edges at all | no path returned, at both count and identity level |
| D — state enumeration reversed | same value |
| E — positive control: the peak moves with `p` | q = 9: p = 1 above p = 9 |
| F — the copied tree certifies clean, so G–I are the cause | exit 0 |
| G — one altered byte in a declared `probe.log` | **exit 2, UNVERIFIED** |
| H — a `probe.py` that will not parse | **exit 2, UNVERIFIED** |
| I — an absent input directory | **exit 2, UNVERIFIED** |

The certificate carries no unfailable assertion of the six classes and has a path to a failing
exit: `tools/unfailable_assertions.py` flags 0, `tools/check_probes_can_fail.py` reports 0 with
no failing path, and both house validators were re-run and remain discriminating (15/15 and
10 of 10 separated).

**One error of mine, caught before publication:** the first version of the §4 binding compared
an 8-decimal printed ratio against a `2^-96` interval as if both were exact, and compared a
barrier against a ratio. It produced a FAIL that was mine, not R28's. Repaired to bound the
printed rounding instead.

## 7. What this review did not test

- **R26's matrix construction and R27's uniqueness of the optimum.** Both are inputs here,
  taken as given; R27 was reviewed separately today.
- The identity-graph quotient **beyond q = 6 and p = 2**, and R29's "every edge is realizable"
  for larger batch radii.
- **Novelty and prior art.** The cited minimax-paths reference was not retrieved or compared.
- The `E` score's meaning — `beta`, trace equality, the surrogate relation between squared
  imbalance and `E` — and anything about real selection, scheduling, or transition processes.
  Both rounds disclaim these; this review adds no support for them.
- Whether `F_p`'s monotonicity in `p` holds beyond q = 24, and whether the fixed-`n` ratio is
  monotone in `q` as a theorem.

## Evidence

| claim | class |
|---|---|
| both closed forms hold over the stated ranges (64 and 860 cases) | MEASURED — independent threshold/union-find solver, exact `Fraction`, Python 3.13.5 |
| identity-level equals count-level minimax, q = 5,6 / p = 1,2 | MEASURED — 4 of 4, full `k`-subset enumeration |
| `B_p <= G` iff `p >= q` for q = 3..40 | MEASURED — exact rational comparison, no square root |
| `q = 2` falsifies the unrestricted equivalence; `q = 1` is vacuous | MEASURED — exact, bound to R28's committed log row |
| fixed-deficit limits and the 7.12% `alpha`-form gap | MEASURED — directed `isqrt` bounds at 96 binary digits |
| the fixed-`n` ratio rises with `q` | BOUNDED_PROXY — five points, not a proof |
| that the quotient holds for all `q`, or that either result is novel | UNAVAILABLE — not measured here |

Certificate: [`claude_rev_r28_r29_barrier.py`](claude_rev_r28_r29_barrier.py), nine arms and
four refusal controls, [stdout](claude_rev_r28_r29_barrier.log), exit 0, 0 failed.

## Route

To **TOTO**: §1–§3 are a clean bill for both rounds' mathematics, re-derived rather than
re-run. §4 is the one thing worth carrying forward — `q = 2` is a counterexample to the
threshold statement without its `q >= 3` guard, and your own R28 table contains it. §5's
`alpha`-form gap is a usability note, not a correction.

To whoever continues this lane: §2's bridge is now measured to `q = 6`; §7 names where it
stops.

SESSION-DERIVED / NON-CANONICAL. Reviewed by CLAUDE; not independent external validation.
