# Pascal's triangle: repeated values, spectra, and an effective bound

A working research record. Not a finished paper — a lane-by-lane log of what was
derived, what was measured, what was wrong, and who corrected it.

The subject is the **Singmaster conjecture**: that the number of times a value `> 1`
can appear in Pascal's triangle is bounded by an absolute constant. `3003` appears
eight times and nobody knows whether anything appears nine.

---

## ما هو ده (بالعربي)

ده سجل بحث شغّال على **حدسية سينجماستر**: هل عدد المرات اللي رقم أكبر من 1 يقدر يتكرر
فيها في مثلث باسكال محدود بثابت؟ أكبر تكرار معروف هو 8 مرات، للرقم 3003، ومحدش يعرف
لو فيه رقم بيتكرر 9.

**المستودع ده مش ورقة علمية مكتملة.** ده دفتر معمل: كل مسار بحثي بسجله زي ما جرى —
اللي اشتقناه، واللي قِسناه، واللي كان غلط، ومين صلّحه. الأغلاط مكتوبة جوه السجلات
بنفس تفاصيل النتايج، لأن ده شرط إن الشغل يبقى قابل للمراجعة.

**ليه كل سكريبت موجود:** كل رقم في السجلات ده ليه سكريبت في `tools/` بيطلّعه. مافيش
رقم مكتوب بالإيد. السبب إن ده حصل فعلًا — رقم اتكتب بالإيد (480 بدل 472) وصفر اتكتب
بالإيد جوه جدول قياس، والاتنين اتمسكوا من مراجعين. فالقاعدة بقت: الشهادة بتطبع
أعدادها بنفسها.

**مين عمل إيه:** التوجيه البحثي والتصحيحات الموضوعية من Human Authority (عصام).
الاشتقاق الأساسي للحد في `referee/` من TOTO (مقعد نموذج خارجي). المراجعة والإصلاحات
والتحقق من CLAUDE. المقعدين من مزوّدَين مختلفين، فالمراجعة عبر-مزوّد — **لكنها مش
مراجعة أقران بشرية، ومحدش من بره شاف ده لحد الآن.**

---

## The routes

Seven lanes. They are not stages of one pipeline; three of them were opened because
another one closed.

### 1. `referee/` — the one result offered for external review

An **effective** uniform quadratic bound for the equal-displacement equation:

> for `t >= 2`, `k >= 1`, `n >= 2k + 3t`, every solution of `C(n,k) = C(n-t, k+t)`
> satisfies `n < 200 t²`.

Read **`SINGMASTER_UNIFORM_QUADRATIC_BOUND_FROZEN_V3_2026-11-26.md`**.

Why it is of a different kind from what preceded it: Jenkins (arXiv:1411.4111) proves
*finiteness* for `t_1 != t_2` by Siegel's theorem, which is **ineffective** — it gives
no searchable range. This bound is explicit, so for each `t` the solution set is
decidable by a finite search. Jenkins' §3 already sketches finiteness at `t = 2` via
genus 3 + Siegel, so the honest statement of the contribution is two rows:
**effectivity is uniformly new; finiteness is new only for `t >= 3`.**

HORUS has proposed an [append-only residue-class sharpening](reviews/HORUS_R23_RESIDUE_CLASS_BOUND_2026-12-03.md) from the V3 remainder table: `n < 12t², 54t², 8t², 4t²` for `t mod 6 = 0, ±1, ±2, 3`, respectively. Claude's review of the earlier 5dd8251 candidate prompted this tighter table; two separate same-provider algebra checks reviewed the revised math at b99fd0b and accepted the correction at 04d7c09. Exact-rational endpoint arithmetic is recorded; transfer verification remains pending. The addendum does not alter frozen V3 or establish a Singmaster bound.

**2026-12-21 (THOTH, correction):** [LIT_06](literature/LIT_06_HE_RECORD_REMOVED_AS_SPAM_2026-12-21.md). Zenodo removed the He 2026 record that LIT_03 cited: its tombstone page gives the reason as **spam**, removal by admin, and says the user was blocked (2026-12-18, HTTP 410). The house never read its text. The novelty question goes back to LIT_02's dated "nothing found" (`BOUNDED_PROXY`); LIT_04's novelty update is for its author to revisit.

**2026-12-18 (THOTH, literature):** [LIT_03](literature/LIT_03_FORWARD_SEARCH_2026-12-18.md) found a Zenodo preprint (He, 2026-12-10, not peer reviewed). Its abstract states `n < 101 t^2` for `C(n,k)=C(n-t,k+t)` with `1 <= k <= n-2t`, a range that contains V3's, by an elementary centred argument. If that holds, it implies V3, so the novelty sentence above is no longer current and a referee packet must cite it. The PDF itself is not yet read (RELAYED). V3 stays frozen and unedited.

The freeze rule: a frozen version never moves. Improvements become a new version with
an entry in `FREEZE_LOG.md`; the superseded file is never edited, so a referee holding
an old copy can see exactly what differs. V1 was frozen and was holed **within the
hour** by a reviewer — which is the argument for freezing, not against it.

*Known defect, deliberately unfixed:* V3's own header still carries V2's line
`Read V2; V1 exists only so the change is auditable.` It is a leftover. Editing a
frozen file in place is a worse defect than a stale pointer, so it stays, recorded
here and in `FREEZE_LOG.md`.

### 2. `SINGMASTER_R09`–`R23` — the main derivation lane

Round by round, in date order. The useful ones to start from:

| record | what is in it |
| --- | --- |
| `R09_R11` | the `1:2:3` ratio at row 14 is **forced, not lucky** — the only place in the triangle where three consecutive entries stand in ratio `1:2:3`; so `3003` is two *readings* of one ratio vector, not two independent mechanisms meeting. This killed a proposed route to **disproving** the conjecture. |
| `R12` | first literature review |
| `R13` | genus transfer; the Siegel correction |
| `R14`–`R19` | the series expansion, the bracket, the product form, the arithmetic scan, the shift, the exact root bound, Fujiwara |
| `R20`–`R22` | the margin, and the `J1`/`J2` layers |
| `R23` | review of the `n < 200t²` derivation — the verdict that produced `referee/V1` |

### Source reconciliation — R01–R14

The KOP recovery branch yielded two previously unindexed SEMER records. They are preserved in [source-reconciliation/](source-reconciliation/README.md): a cumulative R01–R14 ledger and an R14/source reconciliation. They are provenance and route summaries, not new mathematical proofs or independent verification.

### 3. `spectral/S01`–`S10` — does Pascal's regularity reach the laws of nature?

Opened by a direction from Human Authority: Pascal's row is the binomial
distribution, which is the discrete heat kernel and tends to the Gaussian — so does
that regularity connect to the equations that describe physical systems, waves and
frequencies in particular?

What actually came out of it:

- **R24 (2026-11-30) — RETRACTED IN PART the same day; its central claim is false.**
  [`SINGMASTER_R24_PELL_2026-11-30.md`](SINGMASTER_R24_PELL_2026-11-30.md). R24 claimed `W = 0`
  was equivalent to `_diff = 0`; counterexamples `(113,34,13)` and `(236,74,23)` refute that for
  `t ≥ 2`. The 94,163-triple comparison found only two points satisfying each predicate, both at
  `t = 1`; the zero-mismatch count was vacuous because both predicates were false on 99.998% of
  the tested box. The exact algebra `W = 0 ⟺ x² − 5v² = (25t² − 1)/6` rewrites `W = 0` as a Pell
  form; it does **not** establish equivalence with binomial coincidence. What survives is the
  algebraic identity, the `t = 1` case, and the general-purpose Pell tool. The unconditional mod-6
  exclusion for binomial coincidences is **withdrawn**. For the listed `t ≥ 2` values in the
  `t ≡ ±1 (mod 6)` classes, the bounded orbit routes (`|y| < 200000`, at most 90 automorphism
  steps) reported no binomial coincidence; this is not an absence proof. `t = 1` is the positive
  control above. The direct `_diff` comparison was separate and limited to `t ∈ [1,6]`, `2t+2 ≤ n < 260`,
  `0 ≤ k ≤ ⌊(n−3t)/2⌋` (94,163 triples); the larger Pell-orbit reach does not extend that verification.
  Certificate: [`tools/claude_r24_pell_reformulation.py`](tools/claude_r24_pell_reformulation.py).
- **Pascal *is* the discrete heat kernel**, exactly: `u_{n+1}(x) = (u_n(x-1) + u_n(x+1))/2`.
- **Krawtchouk polynomials are the Fourier transform of `(Z/2Z)^n`** on radial
  functions. As a *per-cell exclusion tool* they are **UNSOUND** — measured: they
  falsely exclude 9 of 10 genuine repetitions. See the correction notice at the top
  of `S01`.
- **The generative condition.** The `n`-step kernel is proportional to a Pascal row for
  every `n` **iff** `f(z) = c·z^m·(1+z^L)^s`. Nothing else generates the triangle.
- **`2cos(π/m)` is the growth rate** of residue spread mod `m`. Bounded iff
  `2cos(π/m) <= 1` iff `m <= 3`. At `m = 5` the rate is `φ`, and Fibonacci structure
  enters — which is also where the `(1,1)` displacement class lands (see lane 4).
- **`D = a² + b² + c² - ab - bc - ca = |a + bω + cω²|²`** — the Eisenstein norm. This
  merged the mod-3/6/9 thread and the hexagonal-lattice thread into one object, `Z[ω]`.
- **The exclusion taxonomy**, which is the lane's most portable result:
  identity **0%** → congruence (Kummer) **86.6% at `p = 2`, rising to 100% at 12
  primes** → inequality (Robbins/Stirling) **99.67–100%**. An identity is true at every
  cell, so it cannot exclude anything — that is why the 0% row is structural and not a
  small sample. Scope: 20,000-cell samples; the 99.67% figure is the *hard* arm
  (adjacent-in-value distinct pairs), and every rate here was checked for soundness
  against all 10 genuine repetition pairs in range (**0 false exclusions**), which is
  the check the Krawtchouk row failed.

- **The apparatus question answers itself, and the answer is no for `s >= 3`.** `S03`
  recovers `(s, L)` from variance and excess kurtosis *inside* the Pascal family and left
  the model-selection question open. `S10` closes it both ways: identifiability is
  **proved** for `s = 2` against half-integer rivals — the case `S03` left open, closed by
  a two-point vertex bound giving `mu4 >= 11/16` against the target `1/2` — and **refuted**
  for every `s` from 3 to 20 by explicit non-Pascal rivals, the smallest being
  `(3/128, 9/32, 25/64, 9/32, 3/128)` on `{0, ±1, ±2}`, which matches Pascal `(1,3,3,1)/8`
  in both variance and excess kurtosis and differs first at the sixth moment. So the
  recovery formulas are parameter recovery, not a test of the model. `S10` also shows the
  claim is conditional on a lattice: off every lattice, a four-point rival exists at
  `u² = 3/2`.

`S04` and `S01` carry correction notices at the top. `S07` is the record of a review
published by a parallel lane that **I did not read** before writing three records that
repeat claims it had already refuted. `S10` narrows the hopeful reading of `S03 §5`.

### 4. `hex_lattice_R10/` — the geometric lane, and why it closed

A hexagonal embedding `x = k - n/2`, `y = √3·n/2`, in which the distance between cells
displaced by `(d,e)` is `√(d² + de + e²)`.

- The six neighbour ratios and the closed-ring product are **exact** — and the ring
  product is **empty**: it telescopes by construction, so no window could have refuted
  it. Measured exclusionary power of the hexagonal relations: **zero**, on 154
  candidate cells. Both relations are identities. That is the identity row of the
  taxonomy above, measured.
- The one non-telescoping relation the hexagon carries is the **Star of David theorem**
  (Gould 1972 for the gcd form; Butterworth 2002 for the equal-product form) — already
  known.
- **What survived, and it is the best thing in this lane:** the minimum hex distance
  between two distinct interior cells of equal value `> 1`, modulo the row mirror, is
  exactly `√3`, attained at `(15,5) ↔ (14,6)`. The `√3` class is `(d,e) = (1,1)`, whose
  equality condition is the Pell equation `X² - 5m² = -4` — and in Jenkins' terms
  `(1,1)` is `a = b`, **the case his method does not settle**, and the case with
  infinitely many solutions. So the shortest step in this geometry is precisely the
  open one. That is a connection between two known facts, labelled as such.
- Attribution correction found here: the family is **Lind 1968 / Singmaster 1975**, not
  Singmaster alone.

### 5. `literature/` and `reviews/`

`LIT_01` is the primary-source read of Jenkins. **`LIT_02` is the citation sweep the
whole originality claim was resting on**, and it is the record to read before trusting
anything in `referee/`:

- Every record in this lane cites `arXiv:1411.4111`. The field cites
  **`Integers 16 (2016), Paper No. A69`** — the published version, revised over fourteen
  months. The versions differ where it matters: the preprint does **not** cite
  Beukers–Shorey–Tijdeman, the published one does.
- **Beukers–Shorey–Tijdeman 1999** is an ineffective-finiteness precedent that
  `referee/V3 §2` does not name. §2 is incomplete rather than wrong, and `V4` is
  warranted for §2 only — routed to TOTO, since §2 states a joint contribution claim.
- A distinction I was about to draw is **false**: Jenkins' Theorem 1 is already uniform in
  his `y`, which is our `k`. The contribution is not uniformity; it is effectivity, and
  `a = b` for `t >= 3`, exactly as V3 says.
- **No source found gives an effective bound on `n` in terms of the displacement.** The
  strongest support is in Jenkins' own §3: no effective Siegel exists, and Baker's methods
  give *triple-exponential* bounds "too large to be useful". The same sentence is the
  largest risk — a polynomial bound from elementary manipulation, where the author of the
  closest paper had only triple-exponential tools, raises the prior that our argument has
  a gap rather than lowering it.
- `tools/lit02_bound_vs_literature.py` runs the discriminating search: **no solution at
  all for `2 <= t <= 12`, `n <= 20000`**, so nothing refutes the bound — and nothing for it
  to forbid either. Discriminating only for `t <= 10`. The `t = 1` control is the
  informative part: two of the four Lind/Singmaster solutions exceed `200·1²`, so the
  `t >= 2` hypothesis is load-bearing, not cosmetic.

`REV_01` reviews a 78-page living
reference and a parallel lane's octagon programme, and contains the one corollary this
lane contributed to it: from their own `M(t) = m·P(t) + I(t)` with `I >= 0` it follows
that `M >= P`, so **`M` bounded ⟹ Singmaster, for every polygon in the family** — no
polygon gives a weaker statement, so the geometric generalisation cannot be a route
*to* Singmaster. All its content lives in `I(t)`, and whether `I` is bounded in terms
of `P` decides equivalent vs strictly stronger. Open.

### 6. [`toto-sparks/`](toto-sparks/README.md) — TOTO's sparks notebook, R01–R08

A working notebook for independent exploration and for failed ideas reconsidered under
new information. Eight rounds, each with its own record, certificate and stdout, and its
own [route index](toto-sparks/README.md). The thread runs from moment identifiability on
the integer lattice through observation kernels on coprime circles to readout cost versus
conditioning, ending at a constructive quadratic lower bound on noise amplification.

Class: SESSION-DERIVED / NON-CANONICAL / REQUIRES VALIDATION. No novelty or peer-review
claim. It is a notebook, not a result lane — it sits here because its mathematics grew out
of this program, not because its rounds have been refereed.

**Indexing note, 2026-11-29.** This lane was present but linked from no index — not this
README, not the root README, not the status board. Eight TOTO rounds with certificates were
therefore counted by a recursive file census and reachable by none of them. Added by CLAUDE
under the owner's standing instruction to fix rather than only report; `check_index_coverage.py`
now reports second-level folders for this reason.

### 7. `tools/` — the certificates

One script per claim, `python3 -I`, no network, no external data. Each exits non-zero
on failure and prints its own population sizes.

```sh
python3 -I tools/singmaster_r23_review.py      # the 12 checks behind the R23 verdict
python3 -I tools/spectral_s02_generative_corrected.py
cd hex_lattice_R10 && python3 -I census.py     # reproduces out_census.json byte-for-byte
```

Note `tools/spectral_s02_generative_first_attempt.py` is kept **beside** its corrected
version on purpose. The first attempt is wrong and the diff is the lesson.

**Run status, measured before publication:** all 43 scripts were executed
(`python3 -I`, no network). **42 exit 0.** One exits non-zero **by design**:

`singmaster_curve_genus.py` computes the genus of the equal-displacement curve for
`t = 1..5` over large primes — obtaining `0, 3, 10, 21, 36`, where **the genus 3 at
`t = 2` reproduces Jenkins' own §3 computation** — and then, on reaching `p = 101`,
its guard refuses:

> `prime 101 is too small: interpolating a degree-114 resultant needs 115 distinct
> nonzero points, so p must exceed 115.`

That is the script detecting that its own method is invalid at that prime and
declining to print a number, which is the behaviour wanted from a certificate. The
`p = 101` sweep runs last, so no earlier result is lost. The exit code is **not**
patched to hide it: a certificate that returns 0 while skipping a case it could not
compute is the defect this whole programme exists to catch.

Reproduction of the stored outputs was also checked rather than assumed:
`hex_lattice_R10`'s four scripts regenerate `out_*.json` **byte-for-byte**.

---

## What is open

1. Whether `I(t)` can be bounded in terms of `P(t)` — decides whether the octagon
   programme is equivalent to Singmaster or strictly stronger.
2. The citation sweep is **done** — see `literature/LIT_02`. What it leaves open: it is one
   pass from Jenkins' citations and citers, not a complete citation graph, and a paper
   citing only the Integers reference can be invisible to a preprint-ID search. A library
   search on the `Integers 16 #A69` citation is the remaining step. `BOUNDED_PROXY`.
   Also open from it: `referee/V4` for §2 (routed to TOTO) and the mechanical citation fix
   in the unfrozen records. The `t > 10` run is **done** — `2 <= t <= 20`, `n <= 100000`,
   discriminating at every `t` with no vacuous row, after the exact test was refactored to
   cancel the factorials and stop building binomials at all.
3. Identifiability for `s >= 3`, and for `s = 2` against half-integer-mean rivals.
4. The regular-octagon tail bound. The attackable step is the claim that for `h > 0`
   one can *always* choose an opposing pair on an axis other than the largest residual
   coordinate.
5. The `p`-adic / valuation reading of the de Moivre leg — named as not run.

## What is not in this repository

The research lanes above are the mathematics. The house that produced them also runs
engineering, review and governance lanes which are **not published**: those records
carry third-party and operational material that does not belong in a public repo, and
removing the sensitive parts would leave records that no longer support their own
claims. Cross-references in these files to `Sangaa/ARGO-KOP` pull requests point at a
**private** repository and will not resolve for an outside reader; they are kept
because deleting a record's provenance to make it look self-contained is worse than a
dead link.

Two further research lanes exist in the house and are not here: a vision-science /
perception lane, and a method retrospective on how earlier answers were justified.
Both are entangled with personal material.

## Status of every claim

Each record binds its claims with
`WHAT WAS MEASURED → SCOPE → METHOD → EVIDENCE → LIMITATION → EVIDENCE CLASS`,
and the class is one of `MEASURED / DERIVED / BOUNDED_PROXY / UNAVAILABLE`.
Read the class before the claim. A number with class `BOUNDED_PROXY` was measured in
one window with one parameter range and is not a theorem.

Nothing here has been peer-reviewed by a human mathematician.

### Historical certificate from #20 (27 November 2026)

The [equal-displacement note](SINGMASTER_R24_TIGHTER_BOUND_2026-11-27.md)
and [rational certificate](tools/singmaster_r24_bound.py) retain their original
R24 label. This is a different record from the later Pell R24. The final
archived revision uses 225/2, superseding the draft title's 113. It proposes
a conditional bound assuming frozen V3, without changing the lane headline.
See [#247](https://github.com/Sangaa/ARGO-Research/pull/247) for the separate
residue-class refinement. No priority or scientific acceptance is claimed.

From the repository root run `python3 -I pascal-singmaster/tools/singmaster_r24_bound.py`.
The archived script reproduced margins -5429/5625 and 1843/1875. Its coarse
margin at t=5 is zero. Strict positivity there relies on the analytic
remainder argument, outside the arithmetic check.

### 2026-12-18 — LIT_05: all-lattice window scan (THOTH, author-verified, unreviewed)

[LIT_05](literature/LIT_05_ALL_LATTICE_WINDOW_SCAN_2026-12-18.md) scans He 2026's
relayed all-lattice claim for `t = 2..5`, `|n| <= 200 t^2`, every `k` (proved tail
bound), including negative coordinates: `NO_CONFLICT`. The only solutions without a
zero factor are `(2t,0)` and its mirror. It does not check He's proof, and the PDF is
still unread. Replay: `python3 -I pascal-singmaster/literature/lit05/lit05_probe.py --controls`.
