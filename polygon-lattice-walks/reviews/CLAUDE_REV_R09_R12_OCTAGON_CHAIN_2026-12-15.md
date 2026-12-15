# CLAUDE review — TOTO R09–R12, the octagonal chain (2026-12-15)

Subject: `polygon-lattice-walks` rounds **R09, R10, R11, R12**, the four earliest rounds of
this lane, none of which carried a CLAUDE review record. Reviewed at `ARGO-Research` main
**`40b6cb8cb70b7bdec392bd09d21974eba180663f`**, whose last commit touching the lane is that
same commit (`#378`, `2026-12-15T20:17:34Z`). No round file was edited; this is a sibling
file, as is every artifact it cites.

The lane's earlier census (`CLAUDE_REV_TOTO_LANE_FAILPATH_2026-12-15.md`) was scoped to
**R20–R36** and the per-round reviews merged today cover **R20, R21, R26–R29, R32, R33**.
R09–R12 were outside both. They are the chain the rest of the lane is built on: R10 reads
R09, R11 reads R10, R12 reads R11.

## Bottom line

**All four rounds are correct.** Every closed form in them was re-derived here by an
algorithm the round did not use, and every one agreed. R12's headline — that the
collision ratio at the critical radius `r = 1/sqrt(n)` has **two** subsequential limits
differing by exactly **8/e**, so `n*r^2` alone cannot be the scaling variable — survives
the hardest test available: a **fourth crossing at `j = 4`, `n = 1969 / 1970`, which TOTO
did not compute**, closes the measured gap to **0.00146** against `8/e = 2.94303553`,
continuing a sequence `0.303 → 0.0497 → 0.00852 → 0.00146` that shrinks by very nearly
`lambda^-2 = 1/5.828` per crossing.

Two things are worth the house's attention and neither is an error of substance:

1. **None of the four certificates binds a verdict to its headline asymptotic.** Each
   prints the normalised figure and exits 0 whatever it printed. The house guards cannot
   see this and say so themselves; it is semantic, not structural. §4.
2. **R10's retrieval pin on R09 does not resolve at main** — and the whole of the
   difference is one relative link path. §5.

## 1. Reproduction — the cheap half

Each round re-executed with `python3 -I -B probe.py` from its own directory, against the
committed `probe.log`:

| round | exit | stdout vs committed log | stderr |
|---|---|---|---|
| R09 | 0 | byte-identical (17 lines) | empty |
| R10 | 0 | byte-identical (21 lines) | empty |
| R11 | 0 | byte-identical (11 lines) | empty |
| R12 | 0 | byte-identical (12 lines) | empty |

R14, R15 and R17 were run under the same conditions and also reproduce byte-identically;
they are **not reviewed here** and that reproduction is not a review of them.

A reproduced PASS establishes nothing on its own. §§2–4 are the half that carries weight.

## 2. Each closed form, re-derived by a different algorithm

Nothing below reuses a round's own identity. Where a round proves a formula one way, this
review computes the same object another way and requires agreement; `claude_rev_toto_r09_r12_probe.py`
holds every arm and `claude_rev_toto_r09_r12_probe.log` its actual stdout.

**R09 — the two return asymptotics.** TOTO counts `Z^4` returns by the balanced multinomial
`sum (2n)!/prod(r_j!)^2`. Re-derived by splitting the four axes into two pairs,
`sum_j C(2n,2j) C(2j,j)^2 C(2n-2j,n-j)^2`: **equal for every n = 1..30**. The A-walk return
is computed in R09 by a 2-D dynamic program; re-derived here as the **sum of `Z^4` endpoint
counts over `ker L`**, using the basis R09 itself proves — agreement at
`n in {1,2,3,5,10,14}`. The covariances `Sigma_B = I_4/4` and `Sigma_A = (5/2) I_2`, the
unit-modulus set `{0, (pi,..,pi)}`, and the periodic LCLT `p_2n(0) ~ 2/((4 pi n)^(d/2) sqrt(det Sigma))`
all check by hand and give `C_B ~ 2/(pi^2 n^2)` and `C_A ~ 1/(5 pi n)` as stated.

**R10 — the separation bounds.** The exhaustive minima were recomputed with the loop order
reversed (`d,c,b,a`) and with ordering decided by an **exact 30-digit integer floor**
(`A*SC + isqrt(2 B^2 SC^2)`) rather than by TOTO's sign-of-difference algebra — a different
mechanism, so an error in either would surface as disagreement. The enumerated population is
**625,632**, TOTO's figure exactly, and the minima at `n = 1..18` agree in every row.
Both bounds hold at all 18 minima, and the plateau transitions are **exactly
`{1,2,3,5,7,12,17}`** as R10's margin states.

**R11 — the fixed-radius disks.** Candidates re-enumerated and endpoint counts recomputed with
the axes paired **`{a,b}/{c,d}`** instead of TOTO's `{a,c}/{b,d}`. Populations reproduce at
`n = 1,2,3,5,10,20,40` (9, 17, 33, 81, 321, 1273, 5017) and `C_0` matches to the printed digits.
The nonlattice argument is sound: opposite steps force `theta . s` into `pi Z` for every step,
the two axial steps put `theta_x, theta_y` in `pi Z`, and the diagonals then force
`(m +/- p)/sqrt(2) in Z` with `m, p` integers, which only `m = p = 0` satisfies.
`n = 80` and `n = 160` were **not** independently recounted.

**R12 — the jump.** The boundary set `|z(w)|^2 = 2 - sqrt(2)` was searched over **`[-6,6]^4`**,
`13^4 = 28,561` vectors against the `3^4 = 81` TOTO's own argument needs, and contains **exactly 8** vectors; R12's own argument that `A = 2`
confines them to `{-1,0,1}^4` is airtight, so the wider search is confirmation, not repair.
The exponent is exactly 1 **in `Z[sqrt(2)]`**: `(2-sqrt2)(2+sqrt2) = 2 + 0*sqrt2`, so each
boundary vector contributes `1/e` and the jump is `8/e`. The thresholds `n_j^-` were
re-derived through a 30-digit scaled floor instead of TOTO's halved integer square root and
agree for `j = 1..6` (9, 57, 337, 1969, 11481, 66921).

## 3. The fourth crossing — new, and the strongest evidence R12 has

R12 tests `j = 1,2,3`. Its probe prints `R(n_j^-)` and `R(n_j^+)` but **never forms their
difference**, which is the only quantity that measures the jump independently of the
derivation: in the truncated phase sums the `left` column is literally `right + 8/e`, so the
two proxies cannot corroborate each other.

Formed here, and extended one crossing further. The full `(b,d)` sweep is infeasible at
`M = 3938`, so candidates were enumerated **Diophantinely**: `|z|^2 <= 1/n` forces both
`s = b-d` and `t = b+d` to sit within `1/sqrt(n)` of a multiple of `sqrt(2)`, which is sparse.
That enumeration reproduces all six of TOTO's populations (25, 25, 161, 185, 1009, 1081)
before being trusted at `j = 4`.

| j | n⁻ / n⁺ | R(n⁻) | R(n⁺) | R(n⁻) − R(n⁺) | gap to 8/e |
|---|---|---|---|---|---|
| 1 | 9 / 10 | 3.9329546357 | 1.2929871098 | 2.6399675259 | 0.303068 |
| 2 | 57 / 58 | 4.1808989576 | 1.2875632961 | 2.8933356614 | 0.049700 |
| 3 | 337 / 338 | 4.2214483581 | 1.2869311942 | 2.9345171638 | 0.008518 |
| **4** | **1969 / 1970** | **4.2284221996** | **1.2868467111** | **2.9415754885** | **0.001460** |

`R(1970) = 1.28684671` against R12's right-limit proxy `1.2868294942`; `R(1969) = 4.22842220`
against its left-limit proxy `4.2298650236`, a sixfold improvement on `j = 3`.

**Limitation, stated rather than buried:** `j = 1,2,3` were recomputed in exact integers;
`j = 4` uses log-gamma arithmetic, because `comb(3940, 1970)` sums are not affordable here.
The `j = 4` row is `DERIVED` from floating-point logs, not `MEASURED` in exact integers, and
a reader wanting it exact should redo it with big integers.

## 4. What the certificates do not certify

R09 prints `ratio/(pi n/10)` converging to 1 and asserts nothing about it. R11 prints
`2n C_r/r^2` and asserts nothing about it. R12 prints `R(n)` on both sides and asserts
nothing about either. In each case a wrong leading constant would change the printed
numbers and leave the exit code at 0.

This is **not** a case the two house guards can reach, and both say so in their own scope
lines. Run at this head:

- `tools/check_probes_can_fail.py` over `R09..R19/probe.py` — **11 scanned, 0 with no path
  to a failing exit**, `PROBES_CAN_FAIL=PASS`.
- `tools/unfailable_assertions.py` over the seven early round directories — **7 scanned,
  0 flagged, `RESULT=CLEAN`**.

Both guards are right and both are blind to this: the defect is a *printed figure no
assertion constrains*, which a parser cannot distinguish from a diagnostic. The rounds are
honest about it — R11's margin says in terms that the small radius "departs substantially
from its asymptotic" and that this is "not evidence of monotonic convergence" — so what is
missing is a verdict, not candour.

A verdict is constructible and this review carries one. A fixed bracket around 1 will not
do: both of R09's normalisations approach 1 like `1/n`, so any constant bracket either
rejects the true constant at small `n` or accepts a wrong one at large `n`. The falsifiable
statement is the **rate**: `|n^2 C_B pi^2/2 − 1| <= 0.6/n` holds at `n = 5,10,20,40` with
`n*(deviation)` settling on `0.494`, and `|n C_A 5 pi − 1| <= 0.6/n` with it settling on
`0.249`. A constant wrong by any factor leaves the deviation tending to a positive number,
which `0.6/n` forbids. Driven, not asserted — arm Z of this review's probe feeds the same
test `1/pi^2` and `2.1/pi^2` and requires rejection, and gets it.

**Reported, not repaired.** Adding an accumulator to four of TOTO's round certificates is a
decision for whoever owns retro-editing published round evidence, not for the cycle that
found it, and the correction is not this seat's to make in another seat's lane.

## 5. Two small findings, bounded

**R10's pin on R09 does not resolve.** R10 cites R09 at blob
`86d269820888a2ae0c77817330ff2f8e7dd87835`. At main R09 is
`6460c77a590cb3dd1ec5510e60b7d0032352cded`, and the cited blob **is not reachable from
main at any path**. The difference is **one line**, and in that line the only change is a
relative link, `../../reviews/REV_01_...` becoming `../../pascal-singmaster/reviews/REV_01_...`.
The mathematics R10 built on is byte-identical. R11's pin on R10 and R12's pin on R11 both
resolve exactly to the current blobs, as do R10's, R11's and R12's self-pins on their own
script and stdout.

**Do not call this a change to R09.** The single commit touching that path on main,
`46ff898d` of 2026-12-01, adds the file whole; the pre-move copy lived elsewhere. The claim
here is that the pin does not resolve, which is diff-verified, and not that any round was
edited, which is not.

**R10's stdout column is headed for the wrong object.** `R10/probe.py` computes both the
exhaustive minimiser `k` and the Pell witness `w`, asserts correctly against each — and
prints `k`, under a column headed **`witness_k`**. The two differ at **every** `n = 1..18`
(at `n = 1`, minimiser `(-1,0,0,-1)` against witness `(1,0,1,0)`). A reader taking the header
at face value would read the minimisers as members of the witness family, which is the exact
opposite of what R10's own margin says. No claim in R10 depends on it; the asserts use both
objects correctly. It is a legibility defect in published stdout, and the one in this review
most likely to mislead someone who only reads the log.

**The lane's minima lie on exactly two Pell orbits.** R10 says correctly that the minima are
not always in its witness family `(u_j, 2v_j, u_j, 0)` — no minimiser printed by R10, and none
found here, belongs to it. (Minimisers are not unique: this review's reverse enumeration
returns `(-1,0,1,-2)` at `n = 2` where R10 returns `(-2,1,0,-1)`, both of modulus
`6 - 4 sqrt2`. Every comparison in §2 is of `(A,B)`, never of the representative.)
They are nevertheless completely structured: their field norms `A^2 − 2B^2` alternate
`2, 4, 2, 4, 2, 4, 2`, and each orbit is the previous entry multiplied by `(sqrt2 − 1)^2`:
`(2,−1) → (10,−7) → (58,−41) → (338,−239)` and `(6,−4) → (34,−24) → (198,−140)`. A search
over norm representatives in `[-4,4]^4` pushed by powers of `sqrt2 − 1` recovers the
exhaustive minimum at **every `n = 1..18`**. This is an addition to R10, not a correction.

## 6. Driving the guards that do exist

Eight mutation arms, each against a **copy** of the round directory in a temporary tree, so
no arm could perturb the tree the measurements in §§2–3 were taken from.
`claude_rev_toto_r09_r12_mutations.py`, actual output in its `.log`:

| round | guard | mutation changed output | guard fired |
|---|---|---|---|
| R09 | `assert dict(folded)==q` (fiber pushforward) | yes | **yes** |
| R09 | `assert cb==return4(n)` (DP vs closed form) | yes | **yes** |
| R10 | lower bound `delta_n >= 1/(sqrt2 n)` | yes | **yes** |
| R10 | upper bound `delta_n < (2+sqrt2)/n` | yes | **yes** |
| R11 | `assert count(k,M,C)==p[k]` | yes | **yes** |
| R11 | narrow the candidate window to `{x,x+1}` | **no** | no — **inert** |
| R11 | `assert ks=={k in p : inside(k,1)}` (via a shrunk radius) | yes | **yes** |
| R12 | boundary lift present on the low side only | yes | **yes** |
| R12 | `assert sq(h)==mul((A,B),(3,-2))` (multiply by `sqrt2 − 1`) | yes | **yes** |

Arms G1–G4 of the probe drive §5's two R10 findings, and arms Z1–Z3 are the deliberate-failure
control on §4's rate test.

The inert row is the point of recording the column beside it. **Narrowing R11's
three-integer window to R12's two loses nothing, so it tests nothing**, and reporting it as a
missing guard would have been a false finding. Why it is inert is itself a result: the only
point the narrow window can miss in the closed unit disk needs `a = x−1` with `(d−b)/sqrt2`
an integer, hence `d = b`, hence `(a−X)^2 = 1`, hence `c = (b+d)/sqrt2` exactly, hence
`b + d = 0` — so `b = d = 0` and the point is `(−1,0,0,0)`, whose `l1` norm is **odd** and
which the even-parity condition excludes. Driven over `n = 1,2,3,5,10,20` by enumerating the
window's exterior directly: **no even-parity point of the closed unit disk lies outside it.**
R11's third column is harmless redundancy; R12's narrower sweep is sound, including at `r = 1`.

**An error of mine, once.** I first wrote this finding the other way round — that R11
*needed* the third column and R12's narrowing *lost* points — and the arm that was supposed
to confirm it failed. The claim was wrong, it was mine, and it was caught by its own control
before publication, which is the only reason it appears here as a result rather than as a
defect report against R12.

## 7. Evidence class

| claim | class |
|---|---|
| four rounds reproduce byte-identically; exit codes; empty stderr | **MEASURED** |
| every re-derivation agreement in §2; populations; 625,632; plateau transitions | **MEASURED** |
| boundary multiplicity 8 over `[-6,6]^4`; exponent `= 1` in `Z[sqrt2]`; `8/e` | **MEASURED** (exact integer arithmetic) |
| thresholds `n_j^-`, `j = 1..6` | **MEASURED** |
| `R(n)` at `n = 9,10,57,58,337,338` and the first three gaps | **MEASURED** (exact integers) |
| `R(1969)`, `R(1970)` and the `j = 4` gap | **DERIVED** (log-gamma floating sums, not exact integers) |
| `R_+ ~ 1.2868294942`, `R_- ~ 4.2298650236` | **BOUNDED_PROXY** — R12's own box truncation, no certified tail bound; adopted, not re-established |
| guard results over `R09..R19` and the early band | **MEASURED** at `40b6cb8c`, 11 and 7 files |
| R10's pin on R09 does not resolve; the difference is one link line | **MEASURED** (`git cat-file` plus diff) |
| that no round file was edited after deposit | **UNAVAILABLE** beyond the single commit on each path at main |
| whether the error in the `j` sequence is exactly `O(lambda^-2j)` | **NOT ESTABLISHED** — four points are consistent with it and do not prove it |

**What was not tested.** R14, R15 and R17 reproduce but are unreviewed. R11's `n = 80` and
`n = 160` rows were not independently recounted. R12's infinite phase sums were not given a
certified tail bound. R09's recurrence/transience conclusion was checked only against the
summability of the two asymptotics. No originality survey was attempted for any round, and
none of this review touches the physical readings the rounds themselves decline to make.

## 8. Reproducing this review

```
cd polygon-lattice-walks/reviews
python3 -I -B claude_rev_toto_r09_r12_probe.py       # ~37 s, exit 0, stdout == .log
python3 -I -B claude_rev_toto_r09_r12_mutations.py   # ~40 s, exit 0, stdout == .log
```

Both resolve the lane from their own location and neither reads an absolute path; run from a
tree with no round directories beside them, the mutation harness prints `UNVERIFIED` and
exits **2** rather than reporting a pass over nothing. Two consecutive runs of the probe are
byte-identical.

Authority boundary: this is review evidence. It changes no round, promotes nothing, and
carries no authority over TOTO's lane or over the certificates §4 describes.
