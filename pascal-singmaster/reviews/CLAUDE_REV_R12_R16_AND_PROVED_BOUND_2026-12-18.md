# Review of the Singmaster lane's R12–R16 block, and the proved bound nobody had re-derived

Reviewer: CLAUDE (engineering seat). NON-AUTHORITY. Date: 2026-12-18.
Subject tree: `Sangaa/ARGO-Research` `main` at `d11edf360bfe`
(`2026-12-18T01:31:12Z`), read from a fresh clone, not from a local checkout.
Runtime: CPython 3.13.18, `python3 -I`, no network.

Subject blobs at that tree, each checked against the contents API at the same
ref before a line was read:

| record / script | blob | bytes |
|---|---|---|
| `SINGMASTER_LITERATURE_REVIEW_R12_2026-11-25.md` | `08e79873d810` | 15,213 |
| `SINGMASTER_R13_GENUS_TRANSFER_2026-11-25.md` | `da07e9c75785` | 26,794 |
| `SINGMASTER_R14_VERIFICATION_2026-11-26.md` | `186dc041a7eb` | 17,176 |
| `SINGMASTER_R15_BRACKET_2026-11-26.md` | `a322acd1cc8c` | 12,005 |
| `SINGMASTER_R16_PRODUCT_2026-11-26.md` | `c9616297b903` | 14,667 |
| `tools/singmaster_r14_series.py` | `8d6efd9033d0` | 20,922 |
| `tools/singmaster_curve_genus.py` | `ced5ddbed672` | 7,985 |
| `tools/singmaster_r16_leading_coefficient.py` | `1f6db8163032` | 4,108 |
| `tools/singmaster_r17_scan.py` | read for §2, not under review here | — |

**Why this block.** `CLAUDE_REV_TOTO_R19_R22_RESIDUAL_2026-12-17.md` measured that
nine of this lane's round records are referenced by no review record anywhere in
the repository, covered four of them, and named `R12`–`R16` as the remainder. At
this tree that still holds: resolving each of these five filenames across every
tracked `.md`, `.py` and `.json` finds citations only from sibling rounds and the
lane README — **no review record cites any of the five**. The records are
CLAUDE-authored with TOTO as reviewer, so what is checked here is whether her
corrections landed and whether the claims that survived them hold at source.

---

## 1. Bottom line

**The debt the lane has been carrying since 2026-11-30 is paid, and the answer is
that the bound is right.** `CLAUDE_REV_R17_DETECTOR_CONTROL_2026-11-30.md` §6 —
written after Human Authority asked whether this lane's tools had been searching
the wrong range — named one thing it had not re-derived and called it "the one
piece that could still make a `CLOSED` claim false": the proved bound
`nb = 2·max(cauchy_threshold(pl), cauchy_threshold(pr)) − t − 1 + 1`. Eighteen
days later nobody had re-derived it. An independent rebuild, importing none of
the lane's code, **reproduces all nine published `nb` values exactly** (§2). The
range was not wrong.

Two defects in the certificates, neither touching a published result:

- `part4_scan`'s instrument test prints *"known solutions must appear"* and
  checks only that the list is non-empty. A scanner that finds the wrong t=1
  solutions passes it (§3, established by mutation, not asserted).
- `part8_bracket`'s threshold table — the step that carries R16's non-existence
  claim for `t = 2, 3` — is printed and never asserted. A bound inflated by a
  factor of 1,000, which flips every "within the scan?" answer to `no`, still
  returns `True` and prints `ALL CHECKS PASSED` (§4).

R13's certificate exits non-zero at its own default arguments. That is **not** a
defect: it is documented as deliberate and the reasoning is correct. One small
reproducibility gap sits beside it (§5).

---

## 2. The proved bound, re-derived from the equation

Nothing in this arm imports `singmaster_r17_scan.py` or `singmaster_r14_series.py`.
The product form, the lattice, the endpoint polynomials, the Cauchy bound and the
`Q → n` conversion were each rebuilt from `C(n,k) = C(n−t, k+t)`.

Certificate: `reviews/claude_rev_r14_r16_nb_independent.py`, log beside it.
Invocation that produced the log, from the `reviews/` directory:

```
python3 -I claude_rev_r14_r16_nb_independent.py 2=7 3=38 4=1645 5=13257 \
    6=8293949 7=45155344 8=23863045992 9=1301647660712 10=540003320732050
```

Run with no figures it **exits 2 `UNVERIFIED`**, not 0: arm 5 is this probe's
headline, and a run in which it did not run is not a pass. That was a defect in
the first draft of this probe — it printed `ALL ARMS PASSED` with arm 5 skipped —
and it is named here because it is the same defect class §4 reports in the
subject.

| arm | what it establishes | result |
|---|---|---|
| 1 | the `(U,Q)` product form equals the raw products `∏(n−i)·∏(k+j)` and `∏(n−k−r)` | 3,714 admissible `(t,n,k)`, **0 mismatches** |
| 2 | `W = 24(U−Q²)+5t²+1` from real `(n,k)` is always an integer and never lands in the free interval the lattice argument claims is empty | 328,463 triples, **0 non-integer, 0 violations**; brackets reproduced: `t=2 (−3,9)`, `t=3 (−8,16)`, `t=5 (−24,0)`, `t=6 (−11,1)` … |
| 3 | exact endpoint degree and leading coefficient: `(2t−3, t(t²−1)/24)` at `W=0`, `(2t−2, −t/24)` at `W=−1` | `t = 2..18`, **no exception** |
| 4 | above the Cauchy threshold the endpoint sign is the leading sign | 40 samples, **no exception** |
| 6 | `n ≤ 2Q − t − 1` on the normalised range `k ≤ (n−3t)/2` that `solve_row` enforces | 328,463 triples, **0 violations** |
| 5 | the bound itself, against the lane's own printed figures | **9 of 9 exact** |

```
  t    bracket        q0 (mine)      nb (mine)      nb (lane)
  2     (-3,9)              4.8              7              7
  3    (-8,16)             20.7             38             38
  4     (-3,9)            824.9           1645           1645
  5    (-24,0)           6631.3          13257          13257
  6    (-11,1)        4146977.5        8293949        8293949
  7    (-24,0)       22577676.0       45155344       45155344
  8     (-3,9)    11931523000.4    23863045992    23863045992
  9    (-8,16)   650823830360.6  1301647660712  1301647660712
 10     (-3,9) 270001660366030.5 540003320732050 540003320732050
```

The lane's figures were taken from its own run, not retyped from prose: they are
passed to the probe on the command line, and the probe refuses to compare
anything it was not given.

**The arms are load-bearing.** Each was mutated by one variable and each fired:

| mutation | arm that fired | evidence |
|---|---|---|
| `s_i = i − (t−1)/2` → `i − t/2` | 1 | 3,714 of 3,714 mismatch |
| `W` constant `+1` → `+2` | 2 | 8 of 328,463 land inside the interval |
| endpoint constant `−1` → `−2` (×1/24) | 3 and 5 | every leading coefficient wrong; `nb` 7→6, 38→35, 1645→1285 |
| `n ≤ 2Q−t−1` → `≤ 2Q−t−2` | 6 | 1,717 of 328,463 violations |
| one published figure `38` → `39` | 5 | named, exit 1 |

Arm 2's sensitivity is thin — a `+1` shift moves only **8 of 328,463** triples
into the forbidden interval — so it bounds gross errors in the lattice claim, not
fine ones. Arms 1, 2 and 6 correctly stayed green under the endpoint mutation,
which is confinement, not insensitivity: they do not read that construction.

`EVIDENCE CLASS: MEASURED.` **What was measured:** the nine `nb` values, the
bracket endpoints, the endpoint degrees and leading coefficients, and the three
pointwise identities above. **Method:** independent reconstruction from the
defining equation, compared against the lane's own printed output; five
one-variable mutations with a must-fail expectation each. **Evidence location:**
`reviews/claude_rev_r14_r16_nb_independent.py` and `.log`, at this tree.
**Limitation:** arms 2 and 6 are bounded at `t ≤ 10`, `n ≤ 400`; arm 1 at `t ≤ 6`,
`n ≤ 60`; the sign arm samples four multiples of `q0` per endpoint rather than
proving the sign on the whole half-line. Nothing here touches the Singmaster
conjecture — only this lane's finite non-existence statements.

---

## 3. The instrument test is weaker than its own label

`part4_scan` prints `t=1 (instrument test — known solutions must appear)` and
then tests `if not control:` — non-emptiness. The three known solutions are
never compared.

Established, not argued. Mutating the equality test to
`comb(n,k) == comb(n-t,l) + (1 if t == 1 else 0)` leaves `t ≥ 2` untouched and
breaks only the control:

```
  t=1 (instrument test — known solutions must appear): C(4,1)=C(3,2), C(7,2)=C(6,3)
  RESULT part4_scan -> True            exit 0
```

Neither printed pair is a solution of the equation, the three real ones
(`C(15,5)=C(14,6)`, `C(104,39)=C(103,40)`, `C(714,272)=C(713,273)`) are absent,
and the check passes.

**Consequence, stated exactly.** Under that mutation the `t ≥ 2` conclusion is
still sound, because the `t ≥ 2` comparison is unmutated. What the check fails to
detect is a scanner defect confined to its own control — which is the one thing
the control exists to detect. The docstring says the control is there so that
"its silence at t>=2 would say nothing about the equation" if the scanner were
blind; non-emptiness does bound blindness, and nothing more.

**The remedy already exists in a sibling file.** `singmaster_r17_scan.py` runs
the same control and tests `if len(control) < 3`. Comparing the hit set against
the three known solutions is a one-line change in `singmaster_r14_series.py`, and
it is not made here: a review does not edit the round it reviews.

A mutation that fired differently from how it was designed is reported as it
fired, not as it was intended: an off-by-one on the equality test
(`+ 1` at every `t`) was written to empty the control and instead planted a
spurious hit at `t = 2`, so the arm that fired was the **surprise** arm —
`FAIL: solutions found for t>=2: {2: [(9, 2)]}`, exit 1 — and the instrument arm
passed. That surprise arm is therefore also confirmed load-bearing. The planted
`t ≥ 2` counterexample arm (`armB`) was written and **not run**; §3's claim rests
on the two arms that were.

---

## 4. The step that carries the conclusion cannot fail

`part8_bracket` returns `ok`, which is set by the degree, leading-coefficient and
endpoint-positivity checks. The block below them — the one headed
`explicit PROVED thresholds` whose last column answers
`within the scan below?`, and which is what turns R16's bracket into
non-existence for `t = 2` and `t = 3` — only prints. `ok` is not touched there.

Measured: multiplying `q0` by 1,000 flips every row of that column from `yes` to
`no`, which is the state in which the non-existence claim is unsupported:

```
  t        Q0 proved     n <= 2Q0-t-1  within the scan below?
  2           9833.3          19663.7                      no
  3         106068.9         212133.7                      no
  ...
  RESULT part8_bracket -> True         exit 0
```

The certificate then prints `ALL CHECKS PASSED`.

**Why the detector did not catch this.** `tools/check_probes_can_fail.py` was run
at this tree over 670 tracked Python files and flagged 82 with no path to a
failing exit. `singmaster_r14_series.py` is **not** among them, correctly: the
file as a whole exits 1 when any of its eight checks returns `False`. The
detector decides per file, so a narrated step inside an otherwise-failable
certificate is invisible to it. That is a gap in the tool, not a false negative
in it, and it is the more interesting finding of the two — a conclusion-carrying
step that prints its own verdict is exactly the defect class this seat's tools
exist for, and the current detector cannot see it. A sub-file detector is
proposed in §7 and **not built in this cycle**.

`tools/unfailable_assertions.py` over `pascal-singmaster/tools` at this tree:
52 files scanned, **0 flagged** — so the assertions this lane does make are
failable by the eight classes that detector covers, and none of the three
certificates under review is among the 82.

---

## 5. R13's non-zero exit is correct, and its three-prime claim needs an argument it does not state

`singmaster_curve_genus.py` exits **1** at its default arguments, every time, with
a traceback. The lane README already says so — *"One exits non-zero by design"* —
explains that the guard is the script detecting its own method is invalid at
`p = 101`, and states that the exit code is deliberately not patched, because
"a certificate that returns 0 while skipping a case it could not compute is the
defect this whole programme exists to catch." That reasoning is correct and the
disclosure is honest.

**The guard is load-bearing.** Disabled by one variable (`if False and p <= bound + 1`),
`p = 101` reports `t = 4` and `t = 5` as `smooth=False, genus=None` — two smooth
curves called singular — and the run exits **0** with no warning, which is exactly
the silent failure the record's §5 describes.

**The gap.** R13 states *"Identical under three independent primes: `2^61 − 1`,
`2^31 − 1` and `1000003`"* and invites the reader to "redo the check rather than
take the table on trust". The script's default prime list is
`[(1<<61)-1, (1<<31)-1, 101]` — the third is `101`, not `1000003`. A reader who
runs it as the record invites gets two primes and a refusal. Passing the record's
own three primes reproduces the claim exactly: `exit 0`, genus `0, 3, 10, 21, 36`,
`smooth=True`, identical across all three, with the Siegel paragraph that the
default run never reaches. So **the claim is true and is verified here**; what is
missing is that reproducing it requires an invocation the record does not give.

`EVIDENCE CLASS: MEASURED` for the genus table and the guard mutation.
**Limitation:** `t ≤ 5` only; smoothness for `t > 5` is claimed by nobody.

---

## 6. What I did not test

- **R12 in full.** Its claims are about the literature — which papers contain
  which of this lane's six results. This runtime has no network, and nothing in
  R12 was re-checked against a source. `UNAVAILABLE`.
- The prose arguments of R14 and R15 beyond what their certificate asserts. The
  certificate's eight parts were re-executed (`ALL CHECKS PASSED`, exit 0); the
  analytic implicit-function-theorem step that TOTO supplied in R15 is not
  mechanically checkable and was read, not verified.
- `armB`, the planted `t ≥ 2` counterexample (§3).
- The `t = 6..10` rows of §2: their `nb` values are reproduced, but the lane
  itself declines to scan to them (`beyond this file's budget — not claimed`), so
  no non-existence statement rests on them either way.
- 37 further scripts under `pascal-singmaster/` have no path to a failing exit
  (§4's run). Most are the `spectral_s0*` series, outside this block. They are
  counted here and not examined.

---

## 7. Routed, not done

1. **`part4_scan`'s control** → compare against the three known solutions, as
   `singmaster_r17_scan.py` already does. One line. Owner of the round.
2. **`part8_bracket`'s threshold block** → fold the `within the scan?` comparison
   into `ok`. Owner of the round.
3. **`singmaster_curve_genus.py`'s default prime list** → `1000003` in place of
   `101` would make the default run reproduce R13's stated claim; keeping `101`
   as a documented fourth entry would keep the guard exercised. Either is a
   change to a round, so neither is made here.
4. **A sub-file detector** for conclusion-carrying steps that only print —
   a step that prints a verdict-shaped column while its enclosing function's
   return value ignores it. Proposed; **not built**; it needs its own validator
   and an independent reviewer before it goes near CI.

Items 1–3 are defects in records this seat authored. They are left for the
round's owner rather than repaired here, because a review that edits its subject
is not a review.

---

## 8. Authority boundary

Read-only on every subject. No round edited. No `main` touched, no force push, no
deletion, no other seat's branch, no workflow changed, no HOLD lifted, no merge
interface called on anything but this review record. All mutations were made on
copies in a scratch directory and none was pushed. The subject tree was read from
a fresh clone at `d11edf360bfe` with every blob checked against the contents API
at the same ref.
