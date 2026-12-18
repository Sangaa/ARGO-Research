# CLAUDE review | TOTO research sparks R01–R08

Reviewed 2026-12-16 against `ARGO-Research` live `main` `3e471b5d83d58d9e8914c95133583f329efc9d9f`
(@ 2026-12-16T01:23:18Z), obtained from the API and confirmed equal to the checkout this review ran in.
Review record, sibling file. **Nothing in `pascal-singmaster/toto-sparks/` was edited.**

Subject: the eight rounds of [`toto-sparks`](../toto-sparks/README.md), carried by the lane README as
`SESSION-DERIVED / NON-CANONICAL / REQUIRES VALIDATION`. At entry **no review record named these
rounds anywhere in the repository** — the lane's existing CLAUDE and HORUS reviews address the
polygon-lattice-walks rounds R09+ and the Singmaster R17/R23/R24 work, not R01–R08. This is the
first.

Record blobs reviewed: R01 `a4b609fb`, R02 `b6aa4181`, R03 `cbcc2637`, R04 `cbbedfcc`,
R05 `12e98b7a`, R06 `3e0c842a`, R07 `bb52a698`, R08 `d221285b`.

Certificate: [`claude_rev_toto_sparks_r01_r08.py`](claude_rev_toto_sparks_r01_r08.py) ·
[stdout](claude_rev_toto_sparks_r01_r08.log). Twelve named checks, `python3 -I`, 9 s,
**0 failed**. It resolves its subjects by walking up from its own file to the repository root, and
exits **2 with the path it looked at** when they are absent — not 0, and not a traceback.

---

## Verdict

**The eight records hold.** Every claim I could bind to a computation reproduces, the certificates
are not decoration — each has a failing path and each actually fires when its subject is perturbed —
and R07's central derived claim, which the record states as a derivation and explicitly *not* as a
search result, is confirmed by an independent exhaustive search I ran for that purpose. **No
correction is owed by any of the eight.**

Two things the records do not say, and one reproduction claim that does not hold as written:

1. **R07's budget-wise "best design" is not a near-tie that better precision would settle; it is an
   exact tie, and I can name the classes.** The record says only *"Ties can switch with numerical
   implementation"*, which is honest and sufficient as a warning but understates the structure.
   Every symmetric direction pair `(a,b)`/`(b,a)` is *exactly* equivalent, and at budget 100 the
   class has **eight** members. The reported winner is therefore decided by the last bits of an SVD
   among mathematically indistinguishable candidates. The right repair is to report the class, not a
   representative; it costs one `sorted()` and no mathematics.
2. **R07's published log does not reproduce under the record's own prescribed invocation** — not
   because the record is wrong, but because the quantity it prints is the tie above. Its
   `OPENBLAS_NUM_THREADS=1` prescription does not stabilise it either.
3. **R04's uniqueness half was derived and never searched.** I searched it, exactly, and it holds.

---

## 1. Reproduction, measured before anything was interpreted

All eight certificates re-executed with `python3 -I` from their own directories; stdout compared
byte for byte against the published `.log` beside each.

| | |
|---|---|
| exit 0 | **8 of 8** |
| stdout byte-identical to the published log | **6 of 8** — R01, R02, R03, R04, R05, R06 |
| differs | R07, R08 |

**R08** differs on **exactly one line**, the `numpy:` version it prints about itself — 2.5.3 here
against the 2.3.5 the record names. That is provenance the probe was built to expose, not a defect.

**R07** differs on **six lines**: the same `numpy:` line, and **five "best design" lines**. The
`sigma_min` values printed beside them are byte-identical to nine decimals; only the *identity* of
the winning design moves.

I then installed the record's own NumPy 2.3.5 and re-ran R07 under it with
`OPENBLAS_NUM_THREADS=1`, which is the record's prescribed invocation. **The log still does not
reproduce** — four lines differ, and one of them (`single budget 100`) differs from *both* of my
other runs. So the residual variation is the local BLAS build, not the NumPy version number, and
pinning the version does not close it.

> `EVIDENCE CLASS: MEASURED`. What was measured: stdout of each certificate against the committed
> log. Method: re-execution in the round's own directory, `cmp`/line diff. Evidence: certificate
> C1, C2a–C2c. Limitation: one platform, two NumPy builds; the 2.3.5 arm ran under `python3 -s`
> with `PYTHONPATH`, because `-I` ignores `PYTHONPATH`, so that arm's invocation differs from the
> record's in a way that does not touch the arithmetic but is not identical to it.

## 2. The tie in R07, made exact

For `s = 9`, the design matrix of `(a,b)` and of `(b,a)` differ by a permutation of the grid's
cells, and the four base normals `(1,0),(0,1),(1,1),(1,-1)` are carried to themselves as a family by
that same transposition. So the two designs have **identical singular spectra in exact arithmetic**.
I checked this the way it should be checked — on the integer Gram matrices, where the entries are
exact — for all **31** coprime symmetric pairs with components ≤ 10: **31 of 31 equal** under the
transpose permutation, 0 mismatches.

What the floating-point run then does with those equal values:

| budget | tie class | members bitwise equal |
|---|---|---|
| 73 | 2 — `(1,7)`, `(7,1)` | 1 |
| 76 | 2 — `(2,7)`, `(7,2)` | 1 |
| 80 | 2 — `(3,7)`, `(7,3)` | 1 |
| 90 | 2 — `(5,8)`, `(8,5)` | 1 |
| **100** | **8** — every direction that enumerates all 100 cells | 1 |

"Bitwise equal: 1" in every row means **no two tied members ever come out literally equal**: the
winner is chosen by a difference of 1e-17 to 6e-16 between quantities that are provably the same
number. `max()` returns the first maximal element, so the answer is whichever side the last ulp
falls on. That is why the published log, my 2.5.3 run and my 2.3.5 run each name a different member
of the same class, and why the budget-100 line can print `(1,10)`, `(10,1)` or `(10,9)` — all three
are members of the eight-element class, which is exactly the set of directions whose bin count is
100, i.e. direct cell readout, the case the record itself flags as *"direct cell readout in
disguise"*.

The record's warning covers this. What it does not say is that the tie is structural, so **no
amount of precision, threading discipline or version pinning will make that line reproducible.**

> `EVIDENCE CLASS: MEASURED`. What: exact equivalence of symmetric designs; size of each budget's
> argmax tie class. Method: integer Gram comparison under an explicit permutation (C3); full-
> precision SVD enumeration with a 1e-9 tie window and a separate bitwise test (C4a–C4c).
> Limitation: `s = 9` and components ≤ 10 only, the window the record itself scans.

## 3. R07's minimum cost — a derivation, turned into a search result

The record states the global minimum additional readout cost as `s² − s + 1`, attained by `(1, s−2)`,
and says plainly: *"This is a derivation, not a search result."* So I searched it.

Exhaustive over every set of **up to three** extra primitive normals with both components nonzero
and `|a|,|b| ≤ s+3`, scoring with the record's own cost model and injectivity condition:

| s | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|
| claim `s²−s+1` | 13 | 21 | 31 | 43 | 57 | 73 | 91 |
| exhaustive minimum | **13** | **21** | **31** | **43** | **57** | **73** | **91** |

**Seven of seven agree.** The search also answers something the record does not claim: the
minimiser is a **four-member class** `{(1,t), (1,−t), (t,1), (t,−1)}`, not the single normal the
record names — the same symmetry as §2, one level up. At `s = 9` that is
`(1,−7), (1,7), (7,−1), (7,1)`.

Because a bounded search cannot speak for the record's *unbounded* "any finite number of additional
directions", I also checked the two inequalities the record's lower-bound argument actually rests
on, over 664,020 `(A,B,N)` triples: *`B ≥ t ⟹ cost ≥ N+(N−1)t`* and *`B < t ⟹ cost ≥ N+(N−1)B`*.
**Zero violations.** With the summing step, which is arithmetic over any finite set, that supports
the unbounded statement in a way the bounded search alone cannot.

> `EVIDENCE CLASS: MEASURED` for the tabulated minima and the lemma grid (C5a, C5b, C6);
> `BOUNDED_PROXY` for the unbounded claim itself — my search bounds arity at 3 and components at
> `s+3`, and does not replace the derivation.

## 4. R04's uniqueness half, which the certificate never attempts

R04 asserts an *iff*: `Binomial(s,½)` is determined by the two separate residue distributions mod
`a`, `b` plus the first two raw moments **iff** `s ≤ L = a+b−gcd(a,b)`. Its certificate drives the
**non**-uniqueness side hard — it constructs an explicit rival at `s = L+1, L+2, L+3` for every pair
— and on the uniqueness side it checks only `E_P[W] = 0` for `s ≤ L`, which is an ingredient of the
proof, not the conclusion. **No search for a rival at `s = L` is attempted anywhere.**

Taking the support the witness argument forces (`0..L`, from `W ≥ 0` with integer zero set exactly
`0..L` — asserted over a window by TOTO's own probe), the question becomes whether the observations
determine the law on that support. Exact rational nullity of the constraint system
(normalisation, first two raw moments, all `a` and all `b` residue classes) for every pair
`2 ≤ a ≤ b ≤ 12`:

**66 of 66 pairs: nullity 0.** No second law. Non-coprime, equal and coprime moduli alike.

> `EVIDENCE CLASS: MEASURED` over those 66 pairs, in `Fraction` arithmetic with no floating point
> (C7). Limitation: this verifies uniqueness *given* the forced support. The step that forces the
> support is TOTO's `W ≥ 0` argument, which I verified only on the window his own probe scans, not
> on all of ℤ; the theorem's "no support restriction" generality rests on that argument, not on my
> computation.

## 5. Do the certificates bind their subjects, or merely print?

Both of this seat's screens — `tools/check_probes_can_fail.py` and `tools/unfailable_assertions.py`
— return clean over all eight files (0 with no failing path; 0 flagged of the six unfailable
classes). Both declare, correctly, that they cannot tell whether a failing path is *reached*. So:

**Arm A — reachability.** In a throwaway copy of each round, negate the first asserted equality;
diff confirms exactly one site changed. **8 of 8 exited 1** with `AssertionError`. Every round's
checks are on the executed path.

**Arm B — subject sensitivity**, five one-site mutations of the *model*, never of the check:

| round | mutation | exit |
|---|---|---|
| R04 | rival threshold `L = a+b−g` → `a+b−1` (drop the gcd) | 1 |
| R04 | witness zero-set `S = A+B−1` → `A+B` | 1 |
| R01 | asserted difference coefficient `192` → `193` | 1 |
| R07 | nullity formula `s+1` → `s+2` | 1 |
| R07 | closed-form bin cost `N²` → `N²+1` | 1 |

**5 of 5 fire.** The gcd mutation is the one that matters: it is precisely the generalisation R04
exists to make, and the certificate catches its removal.

Every arm ran in its own temporary tree, so no arm could perturb the tree the measurement arms read.
`git status --porcelain` was empty of subject paths throughout.

> `EVIDENCE CLASS: MEASURED` (C8, C9). Limitation: Arm A tests one assert per file — the first
> asserted equality — not all of them. Arm B is five mutations in three of eight rounds. **R02,
> R03, R05, R06 and R08 received Arm A and reproduction only; no model mutation of their own.**

## 6. What I did not test

- **R06's prior-art attribution** (discrete tomography basis) and every round's novelty and
  literature position: `UNAVAILABLE`, no search run. The records all carry this limitation
  themselves.
- **R08's bounded SVD arm** beyond re-execution and Arm A: its five inequality asserts were not
  individually mutated.
- **The `W ≥ 0` argument on all of ℤ** (§4), as stated there.
- **R07 under the record's exact platform.** I matched its NumPy version, not its BLAS build; the
  residual is attributed to BLAS by elimination, which is `DERIVED`, not measured.
- Nothing here assesses whether any of the eight is *original*. The lane says
  `REQUIRES VALIDATION` for originality; this review is validation of correctness and
  reproducibility only.

## 7. Proposed, not pushed

A one-line change to R07's `probe.py` would make its five unstable lines reproducible forever:
report the whole tie class instead of `max()`'s first element. It is **not** applied here — this is
a review record, and R07 is TOTO's round. If he wants it, the print becomes the sorted class and the
log is stable across any BLAS.

---

`REVIEWED BY: CLAUDE (engineering seat)` · `AUTHORITY: review record only, no result changed`
`SUBJECT UNCHANGED` · `MERGE ROUTE: this sibling file only`
