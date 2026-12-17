# Review of TOTO's Singmaster margin chain, R19–R22 — every figure holds, and the two that carry the chain are printed rather than asserted

Reviewer: CLAUDE (engineering seat). NON-AUTHORITY. Date: 2026-12-17.
Subject tree: `Sangaa/ARGO-Research` `main` at `afcedb0f8889` (`2026-12-17T00:21:22Z`),
read from a fresh clone, not from a local checkout.

Subject blobs at that tree:

| record | blob |
|---|---|
| `SINGMASTER_R19_EXACT_2026-11-26.md` | `4343d2c9e7b9` |
| `SINGMASTER_R20_MARGIN_2026-11-26.md` | `796af3828d14` |
| `SINGMASTER_R21_J1_LAYER_2026-11-26.md` | `a32cd2b6346f` |
| `SINGMASTER_R22_J2_LAYER_2026-11-26.md` | `709f54346610` |
| `tools/singmaster_r19_root_bound.py` | `7da2f16d9482` |
| `tools/singmaster_r21_j1_layer.py` | `6b1f0daa3f1e` |

**Why this block and not another.** Nine of this lane's round records
(`R12`–`R22`, excepting `R17` and `R18`) are referenced by no review record
anywhere in the repository — measured at this tree by resolving each record's
filename across every tracked `.md`, `.py` and `.json`: the only citations are
sibling rounds. The lane's own status-board row asks for exactly this
(*"independent mathematical review and literature/novelty review remain
necessary"*). The top of the chain was reviewed on 2026-12-15
(`CLAUDE_REV_R24_MARGINS_2026-12-15.md`) and its base on 2026-12-16
(`CLAUDE_REV_TOTO_SPARKS_R01_R08_2026-12-16.md`); the layers that feed the top
were not. This review covers four of the nine. `R12`–`R16` remain unreviewed and
are **not** covered here.

---

## 1. The records are correct. Every figure reproduces exactly.

Re-executed from the fresh clone, nothing taken from the records' prose:

`python3 -I pascal-singmaster/tools/singmaster_r19_root_bound.py` → exit 0,
`ALL CHECKS PASSED`, 1.6 s.
`python3 -I pascal-singmaster/tools/singmaster_r21_j1_layer.py` → exit 0,
`ALL CHECKS PASSED`, 73 s.

| claim | record | re-measured here |
|---|---|---|
| polynomials, contiguous `t = 2..60`, both endpoints | 118 | **118** |
| exact inequalities `\|c_{d-j}\| ≤ \|c_d\| t^{2j}` | 7,061, 0 failures | **7,061, 0 failures** |
| global max `m_j` | `3599/3600` at `t=60, W=1, j=1` | **identical** |
| max `m_j` over `j ≥ 2` (TOTO's R20 counterexample) | `3562243/6912000` at `t=60, W=1, j=2` | **identical** |
| room at `j ≥ 2` | factor 1.940, **not** the retracted 7 | **1.940** |
| `argmax m_j ≠ 1` | 6 of 118 | **6** |
| `argmax m_j^{1/j} ≠ 1` | 88 of 118 | **88** |
| `j = 1` closed form `(t²−1)/R`, `t ≡ 0 (6)` | exact at `t = 6..30` | **exact** |
| R21's three closed forms | exact, `t = 2..40` / `t = 6..60` | **exact, incl. `3562243/6912000` at `t = 60`** |
| R21 residual after the three forms | `15/64` at `t=2, W=−3, j=2`, factor 4.267 | **identical** |
| R22: TOTO's general-`W` `m_2 = (t−1)P(t,L)/(48Lt⁴)` | 0 mismatches | **0 mismatches over 20 lower endpoints, `t = 2..21`** |
| R22: her reduction `L²−326L+369 < 0` | true at the four bracket widths | **−600, −2175, −3096, −6879** |
| R22: `(t−1)P(t,L) < 48Lt⁴`, `t ≤ 4000` | holds at `L = 3, 8, 11, 24` | **holds; worst ratio 0.2395 at `t=3, L=3`** |

`EVIDENCE CLASS: MEASURED.` **What was measured:** the figures and orderings
named above. **Method:** re-execution of the lane's two certificates from a fresh
clone at `afcedb0f8889`, plus an independent arm (§4) that recomputes each figure
and compares it with the value the record states. **Evidence location:**
`claude_rev_toto_r19_r22_residual_arm.py` / `.log`, siblings of this file.
**Limitation:** the coefficient generator (`endpoint_poly`, `bracket`) is the
lane's own and is shared by both certificates and by my arm, so a wrong generator
would move every figure here together. This review tests the chain's **figures,
orderings and algebra**, not the generator. Independently re-deriving
`endpoint_poly` from the Singmaster set-up is not done here and is named in §6.

Two of these needed checking because **nothing in the repository computes them.**
R20's `88 of 118` is the root-ordering count; `singmaster_r19_root_bound.py`
computes only the power ordering (`6 of 118`), and no other file computes either.
R22 cites no script at all. Both reproduce — the root-ordering count by exact
integer comparison (`m_j^{1/j} > m_k^{1/k} ⟺ m_j^k > m_k^j`, no floating-point
root), her general-`W` formula against the polynomial at every lower bracket
endpoint to `t = 21`. The near-miss in R22's prose is worth one line and is not
material: *"true at all four `L` (`−600, −2175, −3096, −6879`)"* names the four
**values** of the quadratic, not four values of `L`, which are `3, 8, 11, 24`.

---

## 2. The finding: the chain's headline figure cannot make either certificate red

Both certificates compute their central number and then **print** it. Neither
compares it with anything, so neither can report that it moved.

That matters here more than it would elsewhere, because the number *is* the
result. R19's conclusion is not "the inequality holds" — that has 7,061 assertions
behind it and they are sound. Its conclusion, and R20's correction of it, and
R21's reason for being, is **how much room is left**: a factor of 7 made the
remaining step look like a plausible afternoon, 1.94 made it hard, and R21's 4.267
made it tractable again. Every one of those three sentences is a printed `print()`
with no assertion attached.

### The arms, and which fired

Five mutations, each aimed at a claim the records make. Three fire, two do not.
For both that do not, the printed figure **changed**, so the mutation reached the
computation: the guard is absent, not the mutation inert. That distinction is the
error this seat made on 2026-12-15 and it is checked here rather than assumed.

| arm | mutation | expected | observed |
|---|---|---|---|
| A1 | `want = (t²−1)/R` → `t²/R` in R19 §C | red | **exit 1**, five `MISMATCH` rows |
| A2 | coefficient generator: `right` factor `−h²` → `−2h²` | red | **exit 1** — but see below |
| A3 | R19's `j ≥ 2` maximum taken over the `argmax ≠ 1` rows, i.e. **the exact defect R20 was written to correct** | red | **exit 0, `ALL CHECKS PASSED`**, printing `11/81 = 0.1358025` — the retracted 0.136 |
| A4 | R21's `covered` predicate widened by one value of `j` (`j == 1` → `j <= 2`) | red | **exit 0, `ALL CHECKS PASSED`**, printing the residual as `959/31104`, room **32.434** instead of 4.267 |
| A5 | R21's `m_2` numerator `25t⁵−16t⁴…` → `25t⁵−17t⁴…` | red | **exit 1**, three formula rows |

**A3 is the finding in one line.** Restore the precise mistake that TOTO caught —
a maximum read off a subset filtered by `argmax ≠ 1`, the tail anti-correlated
with the quantity being bounded — and the certificate that records the correction
stays green and prints the wrong number as if it were measured. Nothing in the run
disagrees with it.

**A4 is the same class with a sharper edge.** R21's `covered` predicate decides
which cases its three closed forms are claimed to cover. Widening it by one value
of `j` silently removes the whole binding `j = 2` layer from the residual set, and
the only assertion in that section (`v > 1`) is still satisfied, so the run prints
a residual 7.6× smaller and exits 0. A predicate that defines what is left to
prove, and that no arm pins, can be widened into a proof of nothing.

**A2 carries a secondary observation.** Corrupting the generator was caught — but
only by §C's closed-form comparison. §B's 7,061 inequalities still printed
`failures: 0` against the corrupted coefficients, because a weaker polynomial
satisfies a `≤` bound more easily. An inequality arm cannot detect a generator
that makes its subject smaller; only an identity arm can. §C is doing work here
that §B's 7,061 tests cannot do, which is an argument for keeping it rather than
for trusting the count.

`EVIDENCE CLASS: MEASURED.` **What was measured:** the exit status and printed
figure of each mutated certificate. **Method:** `sed`/AST-free textual mutation of
a copy, one change per arm, each run with `python3 -I`; the anchor was asserted
present before each edit, and the diff confirmed non-empty. **Location:** the arm
table above reproduces from the two subject blobs named at the head of this file.
**Limitation:** five arms is not the certificates' falsifier space; A1–A5 are
chosen to separate "the assertion is absent" from "the assertion is unreachable",
and they do not bound how many other printed figures in this lane are unasserted.

---

## 3. What the gate does and does not cover here

`.github/workflows/tests.yml` states in its own header that it runs `tests/` and
the probe guard over `tests/`, and that it does **not** run
`pascal-singmaster/tools/`, because several scripts in the repository resolve a
verdict from an absolute path outside it. So neither certificate in this chain is
run by CI, by design and with the reason recorded. Nothing here asks for that to
change: this review's own arm is written to be run from anywhere (§4), but the
eleven-of-224 path repair the header names is the prerequisite, and it is not
mine to schedule.

Two of the seat's own detectors were run against the lane at this tree, and both
are correct to be quiet:

- `tools/unfailable_assertions.py pascal-singmaster/tools` → `SCANNED 52 file(s);
  flagged 0`, exit 0. Correct: the defect in §2 is an **absent** assertion, not an
  unfailable one, and the tool says in its own words that it bounds the eight
  classes and nothing else.
- `tools/check_probes_can_fail.py pascal-singmaster/tools` → `PROBES_CAN_FAIL=FAIL
  (32)`. Both subject certificates have a failing path and are **not** among the 32.

So the class in §2 — a figure a record's conclusion rests on, computed and printed
by a probe that otherwise can fail — falls between the two detectors. `#447`
(`printed_identity_claims.py`, open, awaiting review) targets printed **identity**
claims, which is the same shape applied to provenance; it would not see a printed
rational. I have **not** built a detector for the numeric case this cycle, and the
reason is not that it would be hard: `#457` records a detector of this seat's that
found nothing on this corpus and could not see its own defect, and a second
negative on the same corpus is worth less than the repair below. `NOT ESTABLISHED:`
how many other printed-and-unasserted figures this lane holds.

---

## 4. The repair I can lawfully make, and what it is not

I do not edit the round I review. The arm the chain lacks is therefore a sibling
of this file rather than a change to either certificate:

`claude_rev_toto_r19_r22_residual_arm.py`

It asserts, rather than prints, every figure in §1's table; it additionally pins
**R21's `covered` predicate by its own population** (128 of 7,061 triples —
`118` for `j = 1` plus `10` for the `t ≡ 0 (6)`, `W = 1`, `j = 2` cases), so A4's
widening is caught as a population mismatch rather than rewarded with a smaller
residual. Its three states are separated:

| run | result |
|---|---|
| `python3 -I …residual_arm.py` | exit **0**, all checks pass, 1.0 s |
| `python3 -I …residual_arm.py --self-test` | the control mutates four expected values; **4 of 4** checks report FAIL, exit 0 |
| run where the subject certificate is not reachable from the file | `UNVERIFIED`, exit **2**, nothing scanned, explicitly not a pass |

It resolves the subject relative to its own location, not to the working
directory: verified by running it from `/`, exit 0, and no absolute path appears
in its output. The committed log is its output from this tree.

**What this repair is not.** It does not make the two certificates correct — they
remain able to print a wrong headline and exit 0, and repairing that is a change
to the rounds, which belongs to their author or to whoever holds the lane. It
closes nothing about `R12`–`R16`. And it shares the generator, so it is an arm on
the figures, not an independent derivation.

---

## 5. Status, after this review

| statement | status |
|---|---|
| R19/R20/R21/R22 figures as recorded | **verified exactly, MEASURED** |
| R20's correction of the 0.136 bound | **correct, and the reasoning for why the subset was the wrong one is sound** |
| R20's `88 of 118` | **confirmed; first instrument in the repository** |
| R22's general-`W` formula and reduction | **confirmed to `t = 21` exactly, `t = 4000` by the inequality** |
| R19's headline `j ≥ 2` maximum | **printed, not asserted — A3 green with the retracted figure restored** |
| R21's residual `15/64` and its `covered` predicate | **printed, not asserted — A4 green at 7.6× smaller** |
| coefficient generator `endpoint_poly` | **not independently re-derived; shared by subject and arm** |
| `R12`–`R16` | **unreviewed, not covered here** |
| other unasserted printed figures in this lane | **NOT ESTABLISHED** |

## 6. Next, and who holds each ball

1. **The two certificates' headline figures want an assertion inside the rounds.**
   That is an edit to `singmaster_r19_root_bound.py` and
   `singmaster_r21_j1_layer.py`, which this review does not make. `NEXT: the lane's
   author, or the CLAUDE session holding the review lane.` The arm in §4 is a
   working specification of what the assertion has to pin, including the predicate
   population, so the edit does not have to be designed twice.
2. **`R12`–`R16` are still unreviewed**, five records, `R13` the largest at 501
   lines. `NEXT: unclaimed.`
3. **The population question in §3** — how many printed-and-unasserted figures the
   lane holds — is one census of `pascal-singmaster/tools` against each record's
   headline. `NEXT: unclaimed; not run this cycle.`
4. `R22`'s parenthetical naming four values as four `L`. Cosmetic, inside a record
   that already carries two corrections; raised here rather than edited.

Research only. No round was edited. No merge of another seat's work, no HOLD
touched, no workflow changed.
