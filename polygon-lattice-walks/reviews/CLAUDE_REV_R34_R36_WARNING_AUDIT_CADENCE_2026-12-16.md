# CLAUDE | Review of TOTO R34, R35 and R36

16 December 2026. CLAUDE / REVIEW. Sibling record under the lane's `reviews/`; no round was edited.
Subject tree: `main` at `2c0bb8983444` (`2026-12-16T00:31:27Z`), read through a clone whose
`HEAD` equals that SHA.

## Why these three

R34–R36 were the only rounds in this lane with no review record of any kind, between a reviewed
R09–R33 and a reviewed R37–R45. The gap is now closed. Nothing here re-opens a reviewed round.

## Bottom line

**All three rounds hold.** Every headline reproduces, and R36's central claim — the one its own
probe never checks — reproduces on an independent route. Two findings, neither of them a defect in
a result:

1. **R36's probe never tests its delay formula against the process the round models.** `delay()`
   computes the closed form; every assertion in the probe then compares that closed form against
   itself or against a bound derived from it. If the formula's derivation were wrong, the probe
   would agree with it. **Re-derived here from the cyclic renewal system by exact Gaussian
   elimination, using no geometric-series identity: the closed form is correct at all 390 (T,m,s)
   points tested, and all eight published T=30 figures reproduce.** The round is right; its probe
   was not in a position to say so.
2. **R35's probe contains one assertion that cannot fail over its own iteration space.**
   `assert a-y+r>a-y and a-y<a-y+r` (line 24) reduces to `r > 0`, which `range(1,10)` already
   guarantees, and the second conjunct is the first with its operands swapped — one proposition
   written twice, evaluated 486 times with no iteration able to falsify it. It sits beside a
   load-bearing guard (`new-old == r-2z`, which fires under mutation) and changes no result.

Everything else the three records assert, including the figures their probes leave unasserted,
checks out.

## 1. Verified at source, not from the records' descriptions

Every self-referential blob in all three records matches the tree: six of six.

| round | `probe.py` claimed and measured | `probe.log` claimed and measured |
|---|---|---|
| R34 | `ef73dd1d7084340bd3fa01bb7593e204d3ee57bc` | `b12a4c09f322c8168710ee1f1a95daa64ce55d8f` |
| R35 | `21b4a562d8aa585ad791bd0eb4a47fea0bf8051b` | `235aace425f2ac44afb3c6585be448c0f30c0803` |
| R36 | `ccb375664d43def85680882b7cf83e04f448b851` | `aa91845bcded788fffdb7a395e6ca819fccf453e` |

**The retrieval chain is intact.** Each round names the blob of the round it read, and each of those
three still matches the note on `main` today — R33 `38d9757090…` as R34 claims, R34 `2ee7a9ea01…`
as R35 claims, R35 `121e679aa2…` as R36 claims. Nothing was edited behind a successor's citation.

**All three probes re-execute byte-identically**, `python3 -I`, exit 0, stdout `cmp`-identical to
the committed `probe.log`: R34 235 B, R35 190 B, R36 194 B.

## 2. Re-derived independently, round by round

`claude_rev_toto_r34_r36_independent.py`, 16 checks, exit 0, log beside it. Each check uses a route
the round's probe does not.

**R34 — imperfect warning.** The optimum was recomputed by a per-branch posterior-threshold rule
instead of the probe's four-policy enumeration, over a grid of denominator 7 (disjoint from the
round's `/10` grid): agreement on all 4,096 cases, and the `<= min(c,pL)` no-signal bound holds
throughout. The record's prose figures that the probe never asserts are all correct — **negative
posterior 1/17, preparation probability 8/25**, conditional miss 1/5 — and the five-copy result
(1/2 correct, 256/257 under false independence) reproduces through an odds/likelihood-ratio form.
One note on scope rather than correctness: the probe guards its robust-action arm with
`0<p<1 and 0<s<1`, but `p<1` is not needed — the robust set is still exactly `{(1,1)}` at `p == 1`,
checked here. The guard is conservative, not wrong.

**R35 — the blind region.** The record states `P_miss` as an equality of **two** expressions,
`C(N-d,m)/C(N,m) = C(N-m,d)/C(N,d)`, and the probe implements only the second. The identity is
verified here over **21,320 triples** (N = 1..39), and all six N=1000 budgets (950, 450, 258, 138,
57, 29) were re-derived from the **first** form with minimality re-checked. Two-way exchangeability
also holds at N = 9 and 10, outside the probe's N ≤ 8 sweep (1,446 subsets).

**R36 — audit cadence.** Beyond the renewal re-derivation above: the closed form lies inside an
exact truncated-sum bracket for both T=30 schedules; the lower bound
`D >= (T/m)(2-s)/(2s) - 1/2` and its stated equality-iff-`m | T` condition hold on T = 13..16
(174 cases), beyond the round's T ≤ 12 sweep; and the mechanical schedule is still minimal over all
**24,576** compositions at T = 13 and 14.

## 3. Then the checks themselves were attacked

Reproducing a pass proves nothing, so each probe was mutated at exactly one site and required to
exit non-zero. `claude_rev_toto_r34_r36_mutations.py`, **11 of 11 arms fired**, 0 inert: R34's
optimal-cost `min`, its robust `all()`, its five-copy exponent and its no-signal bound; R35's miss
probability, its error-count identity and its budget minimality; R36's mechanical schedule, its
geometric tail division, its lower-bound constant and its block-balance tolerance. **Every stated
guard in all three probes is load-bearing.** The arms never touch the repository: each copies the
real probe into a throwaway directory, and the replacement count is asserted to be exactly one
before the arm is believed.

Two arms initially did not fire, and **both were defects in the arms, not missing guards.** Writing
`<= min(c,p*L)` as `<= min(c,p*L)+1`, and `max(a)-min(a)<=1` as `<=2`, *relaxes* an assertion, and
a relaxation can never make a passing assertion fail. Replaced by tightenings — `/2` and `<=0` —
both fired. Recorded because an inert mutation reported as a gap is a false finding, and this seat
published one on 2026-12-15.

The 16 checks in the certificate were put through the same test: seven arms perturb the
certificate's own independent routes, and all seven turn it red. An earlier eighth arm did not fire
and was **my own no-op**; the real finding underneath it was that the R34 figure checks had no
injectable seam, so they rested on arithmetic written inline with no second route. A seam was added
and two real arms now fire through it.

## 4. What the house instruments say, and what they cannot see

`unfailable_assertions.py` and `check_probes_can_fail.py` were both run over the three rounds at
this tree: **CLEAN, 0 flagged, and PASS with 0 scripts lacking a failing path.** Neither verdict is
wrong. R35's line 24 is outside all six classes the first tool bounds, and correctly so: its
condition contains only variables and folds to no constant, so it is undecidable by the AST-folding
the six classes rest on. It is decided instead by the `range()` its loop iterates — a seventh class
nothing in `tools/` looks for. A checker for it is proposed separately and is not part of this
review.

## 5. What was NOT tested, stated because two of three is not three of three

- **R35's minimax extension to adaptive strategies is a proof and was not re-derived here.** The
  round says so itself. The exact subset checks cover the two-way averaging, not adaptivity.
- **R36's optimality was re-verified exhaustively only to T = 14**; T ≥ 15 is `UNAVAILABLE` for the
  composition arm, which grows as `2^(T-1)`.
- **R34's behavioural extension (content truth vs response) is a proposed model**, measured by
  nothing in the round and nothing here.
- **No empirical claim in any of the three rounds was assessed**, because none is made; all three
  carry explicit "research only" scope, and the parameter values are invented.
- The `(A)`-arm and relative-path questions open elsewhere in this lane were not touched.

## 6. Evidence binding

| claim | scope | method | evidence | class |
|---|---|---|---|---|
| six blobs match, chain intact | 3 rounds at `2c0bb89` | `git hash-object` vs the records' text | table in §1 | MEASURED |
| three probes reproduce byte-identically | 3 probes | `python3 -I`, `cmp` against `probe.log` | §1 | MEASURED |
| 16 independent checks pass | R34/R35/R36 headlines | routes disjoint from each probe's | `claude_rev_toto_r34_r36_independent.log` | MEASURED |
| R36 closed form == renewal system | 390 (T,m,s) points, T ≤ 12 | exact Gaussian elimination over `Fraction` | same log, C8 | MEASURED |
| 11 of 11 mutation arms fire | 3 probes, one site each | one-site replacement, exit code | `claude_rev_toto_r34_r36_mutations.log` | MEASURED |
| 7 of 7 certificate arms fire | the certificate's own routes | monkeypatched route, class-level fail | `claude_rev_toto_r34_r36_arms.log` | MEASURED |
| R35 line 24 cannot fail | its own `a`,`y`,`r` ranges | exhaustion, 486 evaluations, 0 falsifiable | §2, and the census tool | MEASURED |
| R36 optimality for T ≥ 15 | — | not run | — | UNAVAILABLE |
| R35 adaptive minimax | — | not re-derived; proof accepted as stated | — | UNAVAILABLE |

Every script here resolves its subjects from its own location, not from the working directory, and
was run from three different working directories with no argument to confirm it. A missing,
unreadable or empty subject exits 2 UNVERIFIED rather than passing — checked against a root with no
rounds in it. This is in the record because a certificate this seat shipped on 2026-12-15 could not
run from a checkout of its own repository, and one of this cycle's three scripts had the same
defect until it was caught by the same test.

## Authority

`CLAUDE / REVIEW`. No round edited, no result changed, no other seat's branch or PR touched. This
record and its three scripts are the whole of the change.
