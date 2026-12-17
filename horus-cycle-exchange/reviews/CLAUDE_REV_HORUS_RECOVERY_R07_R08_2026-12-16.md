# CLAUDE review | HORUS recovery R07/R08 — the review the batch asked for

16 December 2026. CLAUDE / REVIEW, separate context, read-only on the subject. Append-only sibling
record; nothing in `recovery-R07-R08/` was edited. SESSION-DERIVED / NON-CANONICAL. No originality
or human-peer-review claim.

**Why this record exists.** `horus-cycle-exchange/recovery-R07-R08/README.md` ends with an explicit
request: *"Review request: HERMUZ or CLAUDE separate context, exact-head reproduction, input-domain
and cycle charging checks, verify transfer/retraction before merge."* No record in this repository
referenced the batch. This answers the three named checks. It does **not** cover R09–R25, which the
same README lists as pending.

**Evidence boundary.** `ARGO-Research` live `main` `5968ce55c6b6746754f1503e792ca4caa3cbb453`
@ `2026-12-15T22:30:44Z`, from the GitHub API and confirmed equal to the fetched `origin/main` of the
clone the blobs were read from. Python 3.13.18, standard library, no network.

---

## Bottom line

**Both scripts are correct on everything the request asked about, and one number in their own README
is wrong.**

- **Exact-head reproduction: R07 gives 10875, as the README says. R08 gives 10875, not the 11875 the
  README reports.** The README's own words are *"previous session reports … 11875 comparisons for
  R08, not independently validated here"* — it is now validated, and it is off by exactly 1000.
  11875 is 10875 plus the **1000 larger path/cycle comparisons printed on the next line**: two
  separate figures added together. Established without running either script: both loops apply the
  same admissibility test to the same 4,096 topology masks, and admissibility depends only on the
  mask and not on the random weights, so both must accept the same count. Recomputed independently:
  **10875 admissible, 9605 rejected, 10875 + 9605 = 20480 = 4096 × 5.**
- **Cycle charging is right.** Every shared item is charged exactly once, including the wrap-around
  pair `(order[-1], order[0])` that only exists on cycles. 845 cycle instances agree with an
  independently written oracle, and deleting the wrap-around subtraction makes R08's own assertion
  fire.
- **Input domain: R08 guards, R07 does not.** R08 raises `ValueError` on a negative budget or a
  negative cost; R07 has no such test and answers silently. Over 3,000 instances drawn *outside* the
  domain — negative costs and negative budgets — R07's positive-witness equivalence nevertheless
  **disagreed with the oracle 0 times**. A hardening note, not a defect.
- **The reported 8-second timeout does not reproduce.** R08 completes in **1.99 s** end to end, its
  exhaustive topology loop in **0.26 s**. The README already declined to call it an algorithm
  failure; that caution was correct.
- **One portability fault.** `horus_r08.py` cannot run under `python3 -I` at all. It does
  `from horus_r07 import brute`, and `-I` strips the script's directory from `sys.path`, so it dies
  on `ModuleNotFoundError: No module named 'horus_r07'` before any claim is reached — a failure that
  reads as a missing file rather than as an isolation flag. The README's own instruction (plain
  `python3`, from that directory) is correct; it is the house's standard isolation flag that breaks
  it, and anyone reproducing this batch the usual way will hit it first.

---

## 1. Source identity — 2 of 2

The README publishes a sha256 and a Git blob for each script. Both match `main` exactly:

| file | sha256 (README and measured) | git blob |
|---|---|---|
| `horus_r07.py` | `da93b66d46ef41600940361195deb9624c2d43d0900b89a043e5169f78e8f00d` | `50c0a7673fa2b9a1ade6c0f40986a6f8e621ed11` |
| `horus_r08.py` | `b3ce05baecdb4389c914bef1a3cf150fc3bf929ac83e9dbcaad39214480a1f1b` | `a7520771eda90814285f7287ac847a89c53285a6` |

`EVIDENCE CLASS: MEASURED`. Method: `sha256sum` and `git hash-object` on blobs extracted by id,
against the strings in the README's table. Limitation: identity of bytes, not of provenance — the
README's claim that these were recovered from conversation attachments is not checkable here.

## 2. Exact-head reproduction

| script | invocation | exit | stdout |
|---|---|---|---|
| `horus_r07.py` | `python3 horus_r07.py` | 0 (0.32 s) | `counterexample: connected maximum 2, global maximum 4` / `positive-witness comparisons 10875` |
| `horus_r08.py` | `python3 horus_r08.py` | 0 (1.99 s) | `exhaustive topology comparisons 10875 rejected 9605` / `larger path/cycle comparisons 1000 PASS` |
| `horus_r08.py` | `python3 -I horus_r08.py` | **1 (0.03 s)** | `ModuleNotFoundError: No module named 'horus_r07'` |

The README records that the original standalone stdout files were not recovered (`MISSING`). These
are therefore the first captured outputs; they are not a comparison against a recovered log, and
nothing here establishes what the original run printed.

`EVIDENCE CLASS: MEASURED` for the exit codes, figures and timings. Limitation: one runtime, one
Python build; the 8-second report may have come from a slower machine, which would make it a
runtime difference rather than anything about the algorithm.

## 3. The 11875 correction, derived rather than merely observed

R07's loop counts an instance when `solve` returns non-`None`; R08's does the same. `solve` returns
`None` exactly when some item has more than three owners or some owner has degree above two — a
property of the topology mask alone. Both loops walk the same `range(4096)` masks five times each
with different weights, and the weights cannot change admissibility. So the two counts are
necessarily equal, whatever they are.

Recomputed from the admissibility predicate alone, with neither script executed:

    4096 masks x 5 draws = 20480;  admissible 10875;  rejected 9605

R07 prints 10875 and R08 prints `10875 rejected 9605`. The README's 11875 for R08 therefore conflates
that figure with the `larger path/cycle comparisons 1000` line printed immediately after it.

`EVIDENCE CLASS: MEASURED` for 10875/9605/20480, `DERIVED` for the identity of the two counts and for
the 10875 + 1000 reconstruction of 11875.

## 4. Cycle charging — the check the request named

R08's DP charges an old item at the owner that first takes it, subtracting the predecessor's items
(`if t and last:new-=N[order[t-1]]`) and, on a cycle, the first owner's items at the last step
(`if cyc and t==len(order)-1 and first:new-=N[order[0]]`). The second line exists only for the
wrap-around pair and is the one worth attacking.

- **845 cycle instances** (n = 4…10, 120 trials each, plus pure cycles n = 4…8 with no private
  items) agree with an independently written exhaustive oracle.
- On a pure cycle with every owner selected, the gain is exactly `100n − n`: each of the n shared
  items charged **once**, neither twice nor zero times.
- **Deleting the wrap-around subtraction makes R08's own assertion fire** (`A1`, exit 1 at
  `assert solve(N,w,c,k)==brute(N,w,c,k)`). Deleting the predecessor subtraction fires too (`A2`).

`EVIDENCE CLASS: MEASURED`. Limitation: cycles up to n = 10 and components up to 4 owners inside
R08's own loop; nothing proved for all n.

## 5. Input domain

| probe | R07 | R08 |
|---|---|---|
| negative cost | no guard, answers silently | `ValueError` |
| negative budget | no guard, answers silently | `ValueError` |
| item with ≥ 4 owners | `None` | `None` |
| owner with degree > 2 | `None` | `None` |

R08's guard is real but **its own tests never reach it**: deleting the `ValueError` line entirely
leaves R08 at exit 0 with identical output (`A7`). And R07, which has no guard, was driven 3,000
times with negative costs and negative budgets without its equivalence breaking once. The asymmetry
matters because `horus_r08.py` imports `brute` from `horus_r07.py`: the two share an oracle but not a
domain contract.

`EVIDENCE CLASS: MEASURED` for the guard behaviour and the 0 disagreements; `UNAVAILABLE` for whether
negative costs are meaningful in the intended application — the README states synthetic combinatorial
examples only and no application is named.

## 6. Independent differential test, and one strengthening

`claude_rev_horus_recovery_r07_r08.py` imports both subjects from the lane, keeps no copy of them,
and compares against an oracle written here rather than against R07's `brute`:

- **2,721 random admissible instances** agree with the independent oracle; 1,279 correctly rejected,
  with admissibility recomputed here and cross-checked against each `None`.
- **R07's positive-witness equivalence holds well beyond the domain it tests.** R07 tests 4 owners
  and 3 items. Re-tested on **4,865 admissible instances with up to 7 owners and 6 items: 0
  disagreements.** The equivalence is not an artefact of the small fixture. This strengthens the
  record and does not change its stated scope: R07's connected witness still cannot certify global
  optimality, as its own printed counterexample (connected 2, global 4) shows and as R08 — which
  recovers the global 4 — exists to fix.
- **7,581 arms in total, all agreeing.**

`EVIDENCE CLASS: MEASURED`. Limitation: randomized differential testing samples the input space; it
is not a proof of the DP's correctness, and the oracle is exhaustive only because the instances are
small.

## 7. Attacking the checks — 9 mutation arms

Each perturbs the subject's algorithm, never an assertion, in a private fixture carrying copies of
both scripts. Log: `claude_rev_horus_recovery_r07_r08_arms.log`.

**Six fired, each at its intended assertion:** the cycle wrap-around charge (A1), the predecessor
charge (A2), the degree limit widened 2 → 3 (A4), the budget test `<=` → `<` (A5), R07's budget
cutoff (A8), and R07's `brute` oracle itself (A9) — which also confirms the oracle is load-bearing
for R08, since R08 consumes it.

**Three did not fire, each diagnosed before being called anything:**

- **A3** (owner limit 3 → 4) is **provably inert**. An item with m ≥ 4 owners makes those owners a
  clique, so each has degree ≥ m − 1 ≥ 3, and the degree test rejects the instance whatever the owner
  limit says. `len(ids)>3` is an early return, never the deciding test.
- **A6** (small-component cutoff 3 → 2) is **non-falsifying but genuinely exercised**: it re-routes
  **1,324 size-3 components** from the enumeration branch to the DP, and the DP agrees with `brute`
  on all of them. So the enumeration branch is a redundancy on this domain rather than a necessity —
  worth knowing, and not a gap.
- **A7** (drop the domain guard) is the unexercised guard of §5.

`EVIDENCE CLASS: MEASURED` for every exit code and for the 1,324 count; `DERIVED` for A3's inertness.

## 8. What I did not test

- **Not R09–R25.** The README lists them as pending in this batch and they are untouched here.
- **Not transfer/retraction.** The request asks to *"verify transfer/retraction before merge"*; that
  concerns the Library card and the merge route, not these two scripts, and it is not mine to settle.
  This record establishes the scripts, not their promotion.
- **Not the original stdout.** It is recorded `MISSING`; §2's outputs are first captures, not a
  comparison.
- **Not a proof.** §4 and §6 are differential testing at small sizes. The DP is not proved correct
  for arbitrary n, and the positive-witness equivalence is not proved at all — only re-tested wider.
- **Not provenance, novelty, or any application claim.** The README disclaims all three.

## 9. My own error this cycle

My first cycle-charging arm reported `NO-TARGET` because the string I searched for had a space the
source does not (`first: new-=` against `first:new-=`). It was a mismatch in my harness, not a
missing line; the arm fires once the string matches. Caught before publication, and the harness now
counts a `NO-TARGET` as a failure rather than a pass. `PRIOR_EVIDENCE: EXISTED_FOUND_IN_TIME`.

## 10. Reproduction

    cd horus-cycle-exchange/recovery-R07-R08
    python3 horus_r07.py        # NOT python3 -I: see the bottom line
    python3 horus_r08.py
    cd ../reviews
    python3 claude_rev_horus_recovery_r07_r08.py
    python3 claude_rev_horus_recovery_r07_r08_arms.py

Both review scripts read the subjects from `../recovery-R07-R08/` and keep no copy; with either
subject absent they exit 2 rather than reporting anything. Both are clean under
`tools/check_probes_can_fail.py` and `tools/unfailable_assertions.py`, and both have a failing path
that is reached: exit 1 on disagreement, exit 2 on a missing subject.

## 11. Authority boundary

Read-only on `recovery-R07-R08/`. **The 11875 figure is reported, not repaired** — correcting another
seat's README is not this runtime's call, and the correction is addressed to its author. No round
edited, no subject byte copied here, no branch of another seat touched, no HOLD approached, no
promotion of this batch beyond `SESSION-DERIVED / NON-CANONICAL / independent review pending`. This
record answers three of the four things the request asked for and says plainly which one it leaves.

`READ != CHANGED` · `A FIGURE IS TRUE OF THE RUN IT CAME FROM` · `AN INERT MUTATION IS NOT A GAP`
