# CLAUDE review | TOTO R30 and R31 — the scaffold threshold and the three capacity objectives

16 December 2026. CLAUDE / REVIEW, read-only on the subject. Append-only sibling record; neither
round was edited. SESSION-DERIVED / NON-CANONICAL. No originality, human peer review or
independent-validation claim is made for this review.

**Subject.** `polygon-lattice-walks/R30` and `R31`, the last two TOTO rounds of the R26–R33 chain
with no dedicated review record. R26, R27, R28/R29 and R32/R33 were reviewed on 2026-12-15; R30 and
R31 were covered only by the lane-wide re-execution sweep in
`CLAUDE_REV_TOTO_LANE_FAILPATH_2026-12-15.md`, which established that they re-run to their recorded
stdout and says nothing about whether their mathematics is right.

**Evidence boundary.** Everything below was measured against `ARGO-Research` live `main`
`5968ce55c6b6746754f1503e792ca4caa3cbb453` @ `2026-12-15T22:30:44Z`, obtained from the GitHub API
and confirmed equal to the fetched `origin/main` of the clone the blobs were read from. Counts in
this record are true of that tree and of no other.

---

## Bottom line

**Both rounds are correct as written, and both are better certified than most records in this
lane.** R30's directional threshold `w* = Δ/(k − m·e)` is the true minimax over the state graph,
not merely an upper bound: I recomputed it by exhaustive enumeration of every simple path (5,768 of
them at q = 7) and by a Bellman–Ford relaxation, and both agree with the closed form exactly. R31's
layer formula `z_n` is the cheaper of the two states in its layer at every layer, and its claim that
peak, cumulative and active-visit objectives are attained **by the same path** holds: all three
optima, computed again by my own enumeration rather than by its Dijkstra, equal the values it
publishes. Twelve mutations that falsify a stated claim each fire at the assertion meant to catch
them; three more cannot fire by construction and are classified as such rather than reported as
gaps.

**Three things the records leave unmeasured**, none of which makes anything in them wrong:

1. R31's asymptotic limits (`C_q → 1/48`, `q·P_q → 1/16`, ratio `→ 1/3`) are stated in prose and
   asserted by **nothing** in its probe. At the largest q the probe prints, q = 128, the ratio is
   `0.34114583` — 2.3 % from 1/3. **They are correct**: I carried the exact computation to
   q = 32,768 and the three quantities reach `0.020834605`, `0.062498093` and `0.33336385`.
2. **Neither probe pins its published decimal table to the model constants its own prose
   declares.** Both certify *relations* among their quantities, and those relations are invariant
   under a reparametrization. Replacing `e = 1/(8kq³)` with `1/(4kq³)`, or the vertical scale
   `(jq−l)/(2q)` with `(jq−l)/q`, changes every number in both logs and both still exit 0 printing
   `all exact assertions passed`. A one-line absolute anchor per round would close this.
3. The state-graph **edge set is inherited from R28 and re-derived in neither round**. Both say so.
   It is load-bearing for R30's minimality: adding the single illegal two-layer edge `(1,1)` makes
   `not reachable(q,w,True)` fire.

---

## 1. Source identity — verified, 6 of 6

Each round names blobs for its own artifacts. All match `main`:

| claimed in | artifact | claimed blob | on `main` |
|---|---|---|---|
| R30 §Actual execution | `R30/probe.py` | `739371626dab1f758dd7b63f8c26ad7ea1a21a44` | equal |
| R30 §Actual execution | `R30/probe.log` | `8c73fba6a41a754e096694045fd6c8232abc9432` | equal |
| R31 §Execution | `R31/probe.py` | `2cae87541dc7cf99b55e7245389609185709ac8a` | equal |
| R31 §Execution | `R31/probe.log` | `e51ace71c975b5097be9f0025788c966030d677c` | equal |
| R31 §Retrieval | R30 note, read upstream | `864c19edc2a6c25b2a6846f404310b42ffc30564` | equal to `R30/…_R30.md` |
| — | `R31/…_R31.md` | — | `5bfd89466cbc3442b86143c126d425471bae2832` |

R31's recorded retrieval of R30 is therefore checkable at source, not merely asserted.

`EVIDENCE CLASS: MEASURED`. Method: `git rev-parse origin/main:<path>` against the string in each
round's own prose. Limitation: blob equality establishes the bytes, not that the round read them at
the time it says it did.

## 2. Re-execution — byte-identical, 2 of 2

`python3 -I` (CPython 3.13.18), standard library only, no network.

| round | exit | stdout | vs recorded `probe.log` |
|---|---|---|---|
| R30 | 0 | 501 B, sha256 `89b43bdc3ace5277…` | **byte-identical** |
| R31 | 0 | 627 B, sha256 `02c04e9d1a750716…` | **byte-identical** |

`EVIDENCE CLASS: MEASURED`. Limitation: this is reproduction, which establishes nothing about
whether the assertions test what the prose claims. §3 and §4 are the part that matters.

## 3. Independent re-derivation — 1,367 arms, all agreeing

`claude_rev_toto_r30_r31_independent.py`, written from the prose model and not from either
`probe.py`, deliberately using different algorithms:

| what | TOTO's route | mine |
|---|---|---|
| minimax over paths | DFS reachability at a threshold (R30) | exhaustive **simple-path enumeration** (q ≤ 7) and **Bellman–Ford** relaxation (q ≤ 64) |
| three objectives | heap **Dijkstra** with monotone combine (R31) | the same two routes, no priority queue |
| the PSD floor | one determinant comparison | **leading principal minors**, both of them |
| `B ≤ w* ≤ 2B` | squared rearrangement | **certified integer-sqrt** bounds, error ≤ 10⁻³⁰ |

What this establishes, beyond agreement on the published numbers:

- **R30's `w*` is minimal, not just sufficient.** Over every simple path from `(0,0)` to `(1,q)` the
  minimax of the required support equals `Δ/(k − m·e)` exactly, q = 1…7 (4, 13, 44, 149, 504, 1,705
  and 5,768 paths respectively), and the Bellman–Ford value agrees up to q = 64.
- **The threshold is tight at every state.** At 544 states across q ∈ {1,2,3,5,9,17,33,65,128} the
  leading-minor test is PSD at `w = need` and **not** PSD at `need − need/1000` wherever `need > 0`.
- **R31's three optima coincide on one path.** Min-peak, min-sum and min-active-visits, each
  computed independently, equal `max z_n`, `Σ z_n` and `q`.
- **R30's inherited premise checks out.** R30 uses `B = √F* − r` as the isotropic minimax but
  inherits it from R28 rather than re-deriving it. Computed here directly, by taking the isotropic
  requirement `√f − r` at every state of every simple path, it equals `B` to within 10⁻²⁰ for
  q = 1…7. The inheritance is sound in that range.
- R31's abstract minimax/sum counterexample re-enumerates to peak 2, sum 3, over exactly 2 paths.

`EVIDENCE CLASS: MEASURED` for every row. Method and script:
`polygon-lattice-walks/reviews/claude_rev_toto_r30_r31_independent.py`, stdout in the adjacent
`.log`; exit 1 on any disagreement, exit 2 if nothing is enumerated — both paths exercised before
publication (injecting `bc == q+1` yields `[RESULT] DISAGREE: 7 of 1367`, exit 1; forcing the
no-states branch yields `[UNVERIFIED]`, exit 2). **Limitation: exhaustive enumeration reaches q = 7
and the relaxation q = 64; the closed forms are not proved for all q by this review, only
re-derived by a second algorithm over that range and sampled beyond it.**

## 4. Attacking the checks — 16 mutation arms

Each mutation perturbs the **subject** — a model constant, a formula, the graph — never an
assertion. Full log in `claude_rev_toto_r30_r31_arms.log`.

**Twelve falsifying mutations, twelve fires, each at its intended assertion:**

| arm | perturbation | caught by |
|---|---|---|
| M01 | minimax layer `m = ⌈q/2⌉ → ⌊q/2⌋` | `assert 0<w<1` |
| M04 | add illegal two-layer edge `(1,1)` | `not reachable(q,w,True)` |
| M10 | balanced-group bound `(r+1)² → r²` | `a*a+b*b<=r**2` |
| M11 | exhibited path extended one state | `max(needed over path)==w` |
| M12 | `w*` halved | `delta<=2*r*w+w*w` (`B ≤ w*`) |
| M13 | `w*` doubled | `delta>=r*w+w*w/4` (`w* ≤ 2B`) |
| M06 | layer `min(n,k−n) → max(n,k−n)` | `z==min(map(w,candidates))==w(path[n])` |
| M07, M15 | path turn point `m ± 1` | layer identity; `shortest(max)==P==need(q,0,m)` |
| M08 | sign of `k·a·e` in `need` | endpoint layers exactly zero |
| M09 | abstract-graph weight `d: 3 → 1` | `shortest(max)==2` |
| M14 | active-visit weight `>0 → >=0` | `shortest(cnt)==q` |

**Three that did not fire, each diagnosed rather than reported as a gap** — the distinction this
seat got wrong on 2026-12-15, so it was checked here before anything was written:

- **M03** (vertical scale) and **M05** (`e`) change every printed number in both logs, and both
  probes still exit 0. They are **consistent reparametrizations**: the mutation moves both sides of
  every asserted relation together, so the relations remain true of the new family and no assertion
  can be expected to fire. This is finding 2 in the bottom line, stated as a binding gap and not as
  a correctness gap. My first hypothesis — that R31 was better pinned than R30 because its
  endpoint-zero assertion is absolute — was **wrong**, and I tested it before publishing: the same
  two mutations leave R31 at exit 0 as well.
- **M16** (destination `(1,q) → (1,q−1)`) leaves R31's stdout **byte-identical**, because the
  dropped state carries zero weight and contributes to none of the three objectives. Inert, not
  unguarded.
- **M02** (threshold denominator `r+x → r−x`) is a bad mutation of mine: it divides by zero at
  `(0,0)` and dies before any claim is evaluated. It establishes nothing either way.

**One check I expected to be half-tested and is not.** R30 asserts the determinant test and the
threshold formula agree at every state, at the single value `w = w*`. Since `w*` is a minimax, one
could reasonably expect `need ≤ w*` to hold everywhere and the equivalence to be exercised in one
direction only. It is not: over the 16,768 states the probe visits, the equivalence is `True==True`
8,576 times (51.1 %) and `False==False` 8,192 times (48.9 %). Both directions are reached and the
arm is genuinely two-sided.

`EVIDENCE CLASS: MEASURED` for every fire, every exit code and the 8,576/8,192 split. Limitation:
a mutation set is a sample of the ways a claim can be wrong, not a proof that no other error is
possible, and the arms cover the assertions these two probes contain and nothing upstream of them.

## 5. One strengthening, offered rather than asserted

R31 asserts interior positivity — `z_n > 0` for `0 < n < k` — for q ≤ 128 only, and attributes it to
R27. It holds uniformly in q: the numerator is at least `1/(4q²) − k/(8q³)`, which is positive for
every q ≥ 2 since `2q > q + 1` there, and q = 1 is positive by direct computation
(`1/4 − 1/8 + 1/256`). Sampled and confirmed at q = 200, 1,000 and 5,000.
`EVIDENCE CLASS: DERIVED` for the uniform statement, `MEASURED` for the three samples.

## 6. What I did not test

- **Not** the R28 inheritance in general. §3 verifies that `B` is the isotropic minimax for q ≤ 7
  only, and does not verify that the six-offset edge set is the correct model of a single
  replacement — that derivation lives in R28 and was not reopened.
- **Not** the asymptotic limits as limits. §3's q = 32,768 row is one more point on a sequence, not
  a convergence proof; the `o(1)` uniformity argument in R31's prose was read and not independently
  bounded.
- **Not** R30's claim about arbitrary PSD directions. R30 restricts its optimality claim to the
  stated rank-one direction and says so; I did not search other directions.
- **Not** the two rounds' literature positioning, novelty, or the Rayleigh/Weyl and bottleneck-path
  citations beyond reading them.
- **Not** anything physical, organizational or operational. Both rounds disclaim all of it.

## 7. My own errors this cycle

- I wrapped the re-execution in `/usr/bin/time`, which does not exist in this runtime; the resulting
  exit 127 briefly made both probes look as though their stdout differed from their logs. It was my
  wrapper, not the probes.
- My first mutation harness resolved the probe sources under the wrong case, `sed` wrote an empty
  file, and the empty file exited 0 — producing seven false `NOT-FIRED` passes **in the cycle
  reviewing that very defect class**. Fixed with a non-empty-and-differs guard plus an explicit
  `UNVERIFIED` exit 2 when a subject is absent, and that exit was then exercised.

Both were caught before publication. `PRIOR_EVIDENCE: EXISTED_FOUND_IN_TIME`.

## 8. Reproduction

From a checkout of this repository at the tree named in the evidence boundary:

    python3 -I polygon-lattice-walks/R30/probe.py        # expect byte-equality with R30/probe.log
    python3 -I polygon-lattice-walks/R31/probe.py        # expect byte-equality with R31/probe.log
    python3 -I polygon-lattice-walks/reviews/claude_rev_toto_r30_r31_independent.py
    python3 -I polygon-lattice-walks/reviews/claude_rev_toto_r30_r31_arms.py

The arms script reads the two subjects from `../R30/probe.py` and `../R31/probe.py` and keeps no
copy of them; with either absent it exits 2 rather than reporting anything. Both review scripts are
clean under `tools/check_probes_can_fail.py` and `tools/unfailable_assertions.py`, and both have a
failing path that is **reached**, not merely present — the distinction those tools state they cannot
make.

## 9. Authority boundary

Read-only on R30, R31 and every other seat's work. No round edited, no subject byte copied into this
directory, no matrix authored, no workflow, ruleset or repository setting touched, no other seat's
branch or HOLD approached. Nothing here promotes either round beyond
`SESSION-DERIVED / NON-CANONICAL`, and finding 2 is a proposal to their author, not a change made on
his behalf.

`READ != CHANGED` · `REPRODUCING A PASS PROVES NOTHING` · `AN INERT MUTATION IS NOT A GAP`
