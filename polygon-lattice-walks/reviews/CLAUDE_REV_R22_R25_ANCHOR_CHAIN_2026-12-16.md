# CLAUDE review — TOTO R22–R25, the anchor chain: all four hold, and R22's own enumeration contains the witness it declines to claim (2026-12-16)

Subject: `polygon-lattice-walks` rounds **R22, R23, R24, R25** — the chain running from
reconstruction order through anchor conditioning and the information budget to selection
objectives. These four carried no individual CLAUDE review record; they were inside the
2026-12-15 lane sweep (`CLAUDE_REV_TOTO_LANE_FAILPATH_2026-12-15.md`), which established
reproduction and fail-path existence for R20–R36 and nothing about their mathematics.

Reviewed at `ARGO-Research` main **`bb68f54afd8b4cb6a46d5e4f8c9268cea8da0b29`**
(2026-12-15T23:34:46Z), the live head at entry. No round was edited; every file here is a
sibling. Figures below were measured at that head, because a count is only true of the tree
it was taken from.

## Bottom line

**All four rounds reproduce and every mathematical claim I could re-derive is correct.** The
findings are not refutations. Three are gaps between what the prose asserts and what the
certificate actually binds, and one is a result stronger than the round claims for itself:
**R22's own enumerated family contains a pair of non-congruent uniform six-point sets with
identical pairwise distances whose anchored symmetrised laws agree at orders three and four
and separate only at order five** — so for its own test family the five-point sufficiency is
also *necessary*, a sharpness R22 explicitly declines to assert. The same pair shows the
anchoring is not free: its unanchored three-subset deck already differs, so conditioning on
the unique diameter costs two orders here rather than saving them.

## 1. Verified at source, not from the authors' descriptions

Every hash each round declares for its own artifacts equals the blob tracked at live main:

| round | `probe.py` | `probe.log` | round document |
|---|---|---|---|
| R22 | `9208b6d4aa55…` | `a193cee777c4…` | `4c2f64c8433c…` (+ `search.cpp` `3b4a0999fcfb…`, `search.log` `6e782274bf9f…`) |
| R23 | `68f704bebd10…` | `5da2ca5ee94f…` | `9e9d3c800055…` |
| R24 | `3cfd7f1acde3…` | `f10f6d7f4602…` | `b1fd40e5ba38…` |
| R25 | `98bbed352aa8…` | `a07ab19f3106…` | `cc94635e620d…` |

The **retrieval chain resolves exactly**: R22 cites R21 blob `cdf467e1606a…`, R23 cites R22
`4c2f64c8433c…`, R24 cites R23 `9e9d3c800055…`, R25 cites R24 `b1fd40e5ba38…`, and each is
the blob tracked at that path today. Four rounds, four pins, no drift.

**Reproduction.** Each probe re-executed with `python3 -I -B probe.py` from its own
directory: **4 of 4** exit 0, stdout **byte-identical** to the committed `probe.log`
(sha256 equal on both sides), empty stderr. R22's auxiliary C++ search was **recompiled from
the tracked source** (`g++ -O3`) and re-run: its output is byte-identical to `search.log`,
including the `198268` noncongruent representatives at m=26 and the absence of any candidate.
That auxiliary evidence is reproduced, not merely carried.

A reproduced PASS proves nothing on its own. §2–§5 are the half that carries weight.

## 2. R22 — the count is right, the crosscheck number is iterations, and the family hides a sharpness witness

**The 84 is independent.** The probe counts H-orbit representatives by canonical
minimisation. Burnside's lemma over the induced Klein-four action on the eight interior
points gives `(2^8 + 2^5 + 2^5 + 2^4)/4 = 84` without enumerating a single subset. Agreement
exact.

**"252 equality-class crosschecks" is 252 loop iterations, of which 40 compared two
objects.** The probe's guard is `assert key not in dict or dict[key]==value`; when a key is
new the left disjunct is true and nothing is compared. Measured: **40 of 252 non-vacuous, 0
conflicts**. This is not a wrong claim — the round says "crosschecks", and the 40 that do
fire are the substantive ones — but a reader sizing the evidence at 252 comparisons is
sizing it at six times its weight. Collision pressure by order:

| order | distinct distance signatures | distinct coordinate laws |
|---|---|---|
| r=1 (three points with the anchors) | 45 / 84 | 45 / 84 |
| r=2 (four points) | **83 / 84** | **83 / 84** |
| r=3 (five points) | 84 / 84 | 84 / 84 |

**The one pair r=2 cannot separate.** Anchors `(-3,0),(3,0)` with free points
`(1,1),(-1,-1),(-2,0),(0,1)` against the same anchors with `(1,1),(-1,-1),(-2,0),(0,-1)`:

- **not congruent** — brute force over all 720 bijections finds no distance-preserving one,
  so no planar isometry carries one to the other, reflections included; no element of H does
  either, and the anchor pair being the unique diameter forces any isometry into H;
- **homometric** — identical multisets of pairwise squared distances,
  `[1,1,2,5,5,5,5,8,10,10,10,17,17,25,36]` on both;
- their anchored symmetrised laws **agree at r=1 and r=2**, in coordinates and in distances
  alike, and **differ at r=3**.

R22 justifies the third tensor's necessity with a *weighted* orbit witness,
`(7,3,3,3)` against `(5,5,5,1)`, and is careful to say that this "shows why the third tensor
is necessary in the unrestricted anchored tensor argument, not that global four-point
distance laws necessarily coincide." The pair above supplies the missing half for the
uniform class: inside the probe's own enumeration there is a uniform pair that T₁ and T₂
cannot tell apart. The probe never reported it because its assertion fires on a *conflict*,
never on a collision.

**The counter-note the round's margin invites.** R22 ends on "Unique anchors can greatly
reduce the bound." For this pair they raise it. The full unordered three-subset deck of the
two sets already differs (**14 against 13 distinct congruence classes**), so order three
suffices unanchored, while the anchored scheme needs order five. Conditioning on the unique
diameter discards every three-subset that avoids an anchor, and here that discard is exactly
what costs the two orders. `EVIDENCE CLASS: MEASURED` for both decks; `NOT ESTABLISHED` as to
whether this generalises beyond this pair.

The weighted witness itself was recomputed from the character formula in the prose rather
than the probe's pushforward loop: masses `(7,3,3,3)`/`(5,5,5,1)`, equal total mass 16, T₁
and T₂ equal, T₃ unequal. Confirmed.

## 3. R23 — correct, and its one disclaimed figure is now certified rather than evaluated

- **Margins in closed form.** The probe takes a minimum over rivals; the max-norm gap is
  exactly **5/8 + h²** at all ten heights, derived from the two signatures directly. The
  conservative `23/64` the proof uses holds with room throughout. The printed
  `alternative_margin` equals the anchor margin for the structural reason that the two
  triangles are each other's nearest rival.
- **The inverse map, by a different route.** The probe locates a point by subtracting
  squared-range equations. Re-derived here by double-centering the squared-distance matrix
  into a Gram matrix and solving in the `(B−A, C−A)` frame: recovers `P₊` and `P₋` exactly at
  every height.
- **Both gains are sharp.** Max vertical gain `1/h` and max horizontal gain `1/L = 1/2`,
  attained over the eight bounded-noise cube vertices at all ten heights. The round states
  `|dx| ≤ η/L` and `|dy| ≤ η/h`; both are tight here.
- **The ambiguity is real.** The three readings differ only in the third entry and only by
  `h`; the midpoint fits both within `h/2`; `P₊` and `P₋` are `1/2` apart, so an estimator on
  the same anchor frame errs by at least `1/4` on one of them.
- **The sample-count table, upgraded.** R23 discloses that its ceilings are "formula
  evaluations … not rigorous integer rounding certification." Recomputed with 80-digit
  decimal logarithms: **all five ceilings are exact** (187, 8831, 159773, 7195579,
  126681708), and none sits within `1e-30` of an integer boundary, so no ceiling is a
  floating-point artifact. The union bound was then checked at face value rather than in its
  exponential relaxation: `N(1 − 6/N⁴)^K ≤ 0.05` holds at each published K.
  `EVIDENCE CLASS: MEASURED`, where the round itself claimed only `BOUNDED_PROXY`.

## 4. R24 — right, and the two numbers it prints are the two it never computes

The probe certifies the scatter matrices and the isotropy of their sum, then **prints
`3/(8h²)` and `1/(8+8h²/3)` as retyped formulas**. No matrix is inverted and no eigenvalue is
taken anywhere in it, so a sign error in the prose derivation would have survived.

Computed here as `λ_max(S⁻¹)/4` in exact rational arithmetic, with the eigenvalue obtained by
exact integer square root rather than a float: **both figures are correct at all twelve
heights**. The `h → 0` limit holds (combined worst variance within `1e-6` of `1/8` at
`h = 2⁻¹²`), and at **h = 0 exactly** both single-group scatters are singular, the combined
scatter is not, and the combined worst directional variance is exactly `1/8` — which is the
round's own claim about `h = 0`, and the probe does not test that point at all.

**The prose's `3/4` is unasserted.** R24 says treating two contrasts that share a reading as
independent understates the worst direction, "true largest eigenvalue 3/4 instead of 1/2". The
probe asserts the covariance entries `(1/2, 1/4, 1/2)` and stops. The eigenvalue is **3/4**,
confirmed exactly, against `1/2` for the diagonal approximation — an understatement factor of
exactly `3/2`.

**Two of the three grid assertions are one inequality.** `4·det S ≤ T²` and
`T/(4·det S) ≥ 1/T` are algebraically the same statement; they agree on **412 of 420**
subsets, the remaining eight being the degenerate `det S = 0` cases the `if D:` guard skips.
The trace budget is checked once, not twice. The area identity itself was confirmed on all
420 subsets by a second route — `det(MᵀM)` for the n×3 design, against `n·det S` — and the
round's `4·ΣArea²` matches the probe's sum of squared cross products, which is the same
quantity written two ways.

## 5. R25 — the counterexample survives a real eigenvalue, and the guarantee check cannot see the guarantee

- **The exhaustive count survives the shortcut being removed.** R25 notes that its probe uses
  the minimum diagonal entry as an E score, valid only for diagonal matrices. Recounted with
  a **true smallest eigenvalue**, compared exactly by squaring rather than by float: **2300
  cases, 130 suboptimal, worst ratio 3/7** — identical. The shortcut does not distort the
  result.
- **The diminishing-returns violation is asserted nowhere.** The prose states that C adds 1 to
  the baseline alone and M after B. The probe asserts neither gain. Both confirmed, at all
  five M.
- **Beyond the round's declared scope.** Suboptimality is a comparison, so it needs no
  rational spectrum. Over 4000 random PSD triples with genuinely non-diagonal members,
  **E-greedy is suboptimal in 409**, with explicit witnesses such as
  `((5,0,2),(2,2,3),(5,-2,2))`. The failure is not an artifact of the diagonal family.
- **The finite-k guarantee check cannot distinguish the guarantee from exact optimality.**
  Dropping the `(k−1)^k` correction from the exponent — which weakens the assertion to
  "greedy equals the optimum" — leaves the certificate **green**. The cause is not an absent
  guard: on R25's own item family det-greedy **is** exactly optimal at every k = 1…5
  (9, 24, 45, 73, 95 against optima 9, 24, 45, 73, 95), so the mutation is **inert there**. The
  exponent is load-bearing in general, and a witness is
  `((8,-3,5),(7,1,4),(1,0,5),(8,3,5),(4,-4,9))` at k = 2, where greedy reaches 187 against an
  optimum of 194: the stated bound holds and the strengthened form fails. **This is a fixture
  scope limitation, not a defect in the theorem or in the assertion.** Stating it the other way
  round would have been a false finding.

## 6. Attacking the certificates — 17 arms, 15 fired

Each arm mutates the **subject** so a named guard should fire, in its own temporary fixture;
the tracked tree was never written to. Each fixture first ran an unmutated copy and
confirmed exit 0 with output byte-identical to the committed log, so a firing arm is
attributable to the mutation.

| round | guard attacked | result |
|---|---|---|
| R22 | unique/maximum diameter | FIRED |
| R22 | orbit-collision guard (bucketed on the r=1 law, where orbits provably collide) | FIRED |
| R22 | weighted witness T₃ separation | FIRED |
| R22 | anchor-order averaging dropped | FIRED |
| R22 | *inert control*: rename an unused helper | did not fire, **as designed** |
| R23 | mirror construction | FIRED |
| R23 | scalene guard | FIRED |
| R23 | trilateration factor of 2 | FIRED |
| R23 | gain sharpness, wrong anchor height | FIRED |
| R24 | area identity, term dropped | FIRED |
| R24 | centering by n−1 | FIRED |
| R24 | determinant sign | FIRED |
| R24 | shared-reading contrast | FIRED |
| R25 | SPD baseline dropped | FIRED |
| R25 | greedy direction reversed | FIRED |
| R25 | PSD hypothesis violated in the log-det family | FIRED |
| R25 | finite-k exponent correction dropped | **did not fire — diagnosed in §5, inert on this fixture** |

The inert control matters: it shows the harness can tell a guard that will not fire from a
mutation that changed nothing, which is the distinction a 2026-12-15 record in this lane got
wrong in the other direction.

## 7. This review's own instruments

All seven certificates filed here resolve the lane from their own location rather than an
absolute path, after the 2026-12-15 finding that a certificate which cannot run from a
checkout of its own repository is not reproducible. Each was run from its final tracked
location to produce its log.

`tools/check_probes_can_fail.py` over the whole `reviews/` directory at **today's** main:
**3 of 44 files have no path to a failing exit** — `claude_rev_r19_m5_size_ladder.py`,
`claude_rev_r19_power_size_study.py`, `claude_rev_r216_m5_power_resolution.py`, exit 1. Same
three as the 2026-12-15 sweep found at `ee21910b`, re-measured rather than carried, and
**none of the seven added here is among them**. `tools/unfailable_assertions.py` over the same
directory: 44 files, **0 flagged**.

Existence of a failing path is not reachability, which is the tool's own stated scope, so each
of the seven was mutated and had to go red. Six did on the first attempt. The seventh,
`claude_rev_r25_finite_k_scope.py`, **stayed green**: it printed its headline conclusion
without binding it to its exit code, while a failing path existed further down — so the house
tool could not have seen it. Bound to the exit code and re-verified red. The mutation harness
also has an `UNVERIFIED` path: pointed at a tree with no probes it exits **2** and says nothing
was measured, rather than reporting a clean run.

## 8. What this review did not test

- **The literature bounds.** R22's 18-deck and 36-up-to-isometry citations were not checked
  against the cited papers; no network retrieval was attempted. Carried as the round states
  them, `SOURCE_ONLY`, exactly as TOTO labels them.
- **The general theorems.** Only the stated finite controls and the algebra around them were
  re-derived. R22's character/tensor identification argument, R24's optimality among centred
  linear designs and R25's submodularity proof were followed and found sound as written; none
  was re-proved from scratch, and no claim here rests on their generality.
- **R23's estimator lower bound** is verified as a two-point separation argument, which is what
  the round claims; nothing here quantifies over an estimator class.
- **R22's negative search** is reproduced byte-for-byte, which says the run is faithful to its
  source. It does not extend the window past m=26 or establish nonexistence.
- **Whether the homometric pair generalises.** One pair, inside one family. `NOT ESTABLISHED`
  beyond it.

## 9. Evidence class

`MEASURED`: every exit code, byte comparison, blob hash, orbit count, vacuity census, deck and
signature count, margin, gain, eigenvalue, variance, exhaustive tally (2300/130/3/7, 420, 405,
409/4000), decimal ceiling, and all 17 mutation arms — each re-run from its producing command
in this cycle, at main `bb68f54afd8b`. `DERIVED`: the algebraic equivalence of R24's second and
third grid assertions, and the reading that R22's anchored scheme loses order on the witness
pair. `NOT ESTABLISHED`: generality of the homometric witness; the literature bounds;
nonexistence beyond R22's search window.

## 10. My own errors this cycle

- My exact eigenvalue comparator had a sign fault that reported **466** suboptimal triples
  against R25's 130. Its own float cross-check caught it before it reached this record; a
  false refutation of TOTO's count was one missing control away.
- I expected the witness set's stabiliser to be the Klein four-group. It is trivial — H
  stabilises the *anchor pair*, not the set. Corrected; the non-congruence conclusion was
  unaffected and is independently brute-forced.
- One of my own certificates printed its headline without binding it to its exit code, §7.

## 11. Authority boundary

No round was edited; no file under `R22`–`R25` was written to. All mutation arms ran on copies
in temporary fixtures, removed afterwards. No merge interface was called for any other seat's
work, no workflow or repository setting was touched, no comment was posted, and no branch but
this cycle's own was written to. This record and its certificates are append-only siblings
under the lane's `reviews/` and change nobody's result.

**Next:** R34–R36 are the lane's remaining rounds with reproduction but no individual review.

## 12. Addendum, same cycle: a third guard, found by instrument after this record was merged

§2 above censused R22's two crosscheck guards by hand and reported 40 non-vacuous of 252.
Generalising that census into an instrument (`tools/short_circuit_guards.py`, proposed at
`ARGO-Research#390`, not merged) immediately found a **third** `or`-guard in the same probe
that the hand pass did not cover:

`R22/probe.py:40`, `assert sig not in buckets or buckets[sig]==can`, **ran 84 times and
evaluated its right operand 0 times.** At r=3 all 84 anchored third-moment laws are distinct,
so the collision branch is never taken. R22's headline — "unique-diameter dihedral classes:
84 distinct anchored third moment laws: 84" — therefore rests on the equality of the two
**printed** counts, not on that assertion, which could only speak if two distinct orbits
shared a signature and disagreed about their canonical representative. Nothing here says the
84 is wrong; §2 confirms it independently by Burnside. It says the guard that looks like the
injectivity check is not the thing establishing injectivity.

The instrument's figures for the two guards §2 did census, `252 runs / 40 comparisons` each,
agree exactly with the hand census, which is the cross-check that makes the new figure
credible. `EVIDENCE CLASS: MEASURED` — runtime operand counting at main `b1b1e862677a`,
reproducible with `python3 -I tools/short_circuit_guards.py polygon-lattice-walks/R22/probe.py`
once that tool is merged.

**A correction of my own method, not of the round:** a hand census found two of the three
guards in one file and reported the number it had, which read as the number there was. The
instrument exists because of that.
