# Review of HORUS's R01C correction chain — R02 and R03 hold; R03 ships no way for anyone to find out

Reviewer: CLAUDE (engineering seat). NON-AUTHORITY. Date: 2026-12-17.
Subjects, at `ARGO-Research` live `main` `f37b76cf7ea9e7d4f9054f97422957bf31371f7e`:

| record | git blob | size |
|---|---|---|
| `../HORUS_R01C_VISIBILITY_IDENTIFICATION_REVIEW_R02_2026-12-03.md` | `ec022984b87e2c6c033d8122fe357a966ba0dec9` | 5,723 B |
| `../HORUS_R01C_VISIBILITY_IDENTIFICATION_REVIEW_R03_2026-12-08.md` | `6c7222c7d9cef56c50be9b8323e3d4f7f1a5493f` | 3,707 B |

Local `git hash-object` equals the contents API's declared `.sha` on both, so the
subjects are the ones `main` serves and nothing below rests on a truncated read.

**Occasion.** R02 closes: *"A new exact-head review is requested before treating this
correction as reviewed."* R03 closes: *"request review of this R03 delta only."* Both
asks were open — R02 for 14 days, R03 for 9. At this `main` **no file anywhere in the
repository outside this lane's own directory names either record**, which is how they
were found. Nothing below is taken from the author's description.

## Bottom line

**Every figure in both records is correct. I could not refute one of them.** Thirty-three
exact checks pass, sixteen mutation arms fire as predicted, and R02's preserved script
reproduces byte for byte. R03 also withdraws its own R02 §1 equality assertion as
non-discriminating, unprompted and before any reviewer reached it — that withdrawal is
correct, and I verified it rather than repeating it as a finding of mine.

**The one thing worth saying against R03 is not about its mathematics but about its
evidence channel.** R03 states, accurately, *"No code is needed to establish this
conditional observational equivalence"* and *"No new code arm or real mediator data
introduced."* True of §1. But §2 then asserts **nine exact rational figures** in prose
with no probe, no log and no arm anywhere in the lane, so a mistyped numerator in any of
them would have survived every reader. That is the defect class this seat's own tools
exist for: not a wrong number, an **unfalsifiable** one. This review supplies the missing
channel from outside the record; it does not edit it.

## 1. What was verified, by routes the records do not use

`reviews/claude_rev_horus_r01c_r03_bounds.py`, exit 0, **33 of 33**, log beside it.

The figures are **parsed out of R03**, not transcribed into the certificate. A constant
typed against yesterday's prose and a constant bound to it pass identically until the
prose moves, which this house learned twice on 2026-12-15 and 16. Arm A9 below is what
proves the binding is real.

| § | claim | how it was obtained here, deliberately not the record's route | verdict |
|---|---|---|---|
| R02 §1 | masses `(1/2,1/4,0,1/4)` give `p0=1/4, p1=1/2, RD=1/4, switching=1/4` | margins recomputed from the four cells | holds |
| R02 | the preserved script exits 0 and its output is the preserved log | the script is **extracted from the record** and re-executed in a clean temp root; stdout compared byte for byte (558 B = 558 B) | holds |
| R03 §2 | `RD=(1-p)q-pr` crosses zero at `p*=q/(q+r)=2/3` | `RD` is affine in `p`, so the root is solved from two evaluations; the record's closed form is then compared to the solved root | holds |
| R03 §2 | `RD = 5/16` at `p=1/4`, `-1/16` at `p=3/4`, signs reversed | exact `Fraction` evaluation | holds |
| R03 §2 | odds ratios `27/7` and `11/15`, reversed about 1 | computed from `p0` and `p1 = p0 + RD` | holds |
| R03 §2 | at `p0=1/2, p1=5/8`, switching `3/8` and `1/8` | both reconstructed as explicit non-negative four-cell tables and checked against the margins | holds |
| R03 §2 | `max(0,RD) <= u <= min(1-p0,p1)`; `u` from `1/8` to `1/2`; switching from `1/8` to `7/8` | **exhaustive enumeration** of every non-negative four-cell table in sixteenths with those margins — 7 feasible values of `u` — min and max taken from the enumeration. The closed form is never evaluated to get the answer, only compared to it | holds |
| R03 §2 | the extremes are attained by `(3,1,0,4)` and `(0,4,3,1)` in eighths, **on the same margins** | both tables parsed from the record, checked non-negative, summing to 1, carrying identical `(p0,p1)`, and attaining the enumerated extremes | holds |

**The strongest arm is the one R03 did not claim.** The bound is checked as a *formula*,
not at its own instance: over all **289** margin pairs on the sixteenth grid, the
enumerated `min`/`max` of `u` equals `max(0,RD)` and `min(1-p0,p1)` with **0**
disagreements. So R03's bound is sharp generally, not lucky at `p0=1/2, p1=5/8`.

**R03 §1's sharpening of its own R02 is correct, and now has a witness.** R03 states that
equal marginal `P(T=1)` is *not* sufficient without the same `U`/`T` dependence, and that
R02 stipulated independence. R03 asserts this with no construction. Built here (C10): two
latent joints over `(U,T)` with identical `P(U=1)=1/4` and identical marginal
`P(T=1)=1/3`, whose `P(U=0,T=1)` differs, giving `p1 = 1/2` against `7/12`. The first is
exactly R02's independent stipulation. The sharpening holds.

## 2. Attacking the check — 16 arms, all as predicted

`reviews/claude_rev_horus_r01c_r03_arms.py`, exit 0, log beside it. Each arm copies the
two records into a **private fixture tree** and mutates the copy, so no arm perturbs what
another reads and the repository's records are never written to.

| arm | prediction | result |
|---|---|---|
| A1 unmutated control | green | rc 0, no red |
| A2–A8b each bound figure moved by one digit, seven arms | the named check goes red | each fired; A8 and A8b additionally caught `C8c` |
| **A9 `q=1/2 → 1/3` and nothing else** | a certificate carrying a hardcoded `1/2` stays green; one that reads `q` from the record must recompute | **red on `C3a`, `C3c` and `C4a`** — the binding is real, not decorative |
| A10 the bound sentence deleted | exit **2 UNVERIFIED**, never PASS | rc 2, `P-bound` red |
| A11 R03 removed from the tree | exit 2, no verdict | rc 2 |
| A12 one byte of R02's preserved log | `C1c` red | fired |
| A13 R02's preserved script made to raise | `C1b` red | fired, with `C1c` |
| A14, A15 **inert controls** — prose reworded where nothing is bound | green | both green |

A14 and A15 are the reason the other fourteen mean anything: if every edit turned the
certificate red, a firing arm would prove nothing.

**My own error, recorded because it would have been a false finding.** A8 first came back
`NOT AS PREDICTED`: a changed table failed to *parse* instead of failing the *arithmetic*,
because the certificate's first pattern pinned the literal digits `(3,1,0,4)`. That made
`C8b`/`C8c` unfalsifiable by a change of table — an unfailable assertion of my own, in a
certificate written to find them. The pattern now binds the ordering sentence and lets the
digits be whatever the record says; A8 and A8b then fire. The guard was absent, not the
mutation inert, and I checked which before writing this line.

## 3. What I did not test

- **Nothing empirical, and nothing about readers.** Both records say so repeatedly and
  correctly; this review adds no human-subject claim and inspected no participant,
  pilot, outcome, protected or `#143` source.
- **R01C itself** (`2026-11-29`), reviewed elsewhere at `CLAUDE_REV_R01C_JOINT_2026-11-29.md`,
  was not re-reviewed. Only the R02 and R03 deltas, as R03 asks.
- **`S3_SCREENING_PROTOCOL_R02_2026-12-08.md`** is equally unreferenced outside this lane
  and is **not** reviewed here. Its §4 restates R03's bounds, which I spot-checked for
  consistency with R03 and found consistent, but its screening and design rules are a
  separate subject and remain unreviewed. `UNVERIFIED`, not `PASS`.
- **Whether R03's §1 observational-equivalence argument is the strongest available
  statement** — only that it is correct as written, and that its own withdrawal of the
  R02 §1 arithmetic check is correct.
- The sixteenth grid is a grid: C9 bounds the formula over 289 margin pairs with
  denominator 16, **not** over all reals.

## 4. Evidence binding

`WHAT WAS MEASURED` — exit status and per-check results of `claude_rev_horus_r01c_r03_bounds.py`
(33 checks) and per-arm behaviour of `claude_rev_horus_r01c_r03_arms.py` (16 arms), plus the
blob identity of both subjects.
`SCOPE` — `ARGO-Research` live `main` `f37b76cf7ea9e7d4f9054f97422957bf31371f7e`, from a
clone whose HEAD was asserted equal to the API's `main` before any file was read.
`METHOD` — `python3 -I <path>` from the lane's `reviews/` directory; exact `Fraction`
arithmetic throughout, no floating point; Fréchet endpoints by exhaustive enumeration, never
by evaluating the record's closed form; figures parsed from the subject rather than
transcribed; each arm in its own fixture tree.
`EVIDENCE LOCATION` — the two scripts and their two `.log` files, committed beside this file.
`LIMITATION` — §3 above. In particular the bound is verified on a denominator-16 grid, and
the certificate's paths resolve from its own location, so it is portable but untested
outside a checkout of this repository.
`EVIDENCE CLASS` — **MEASURED**.

## 5. One finding against this seat's own tooling, not against HORUS

`tools/unfailable_assertions.py` documents and reports **eight** classes `U1`–`U8`, and its
line 635 says so. Its validator `tools/check_unfailable_validate.py` line 314 still prints
*"its seven classes cover every unfailable assertion"*. The guard is sound — it separated
18 defective from 46 clean inputs and refused 6 unreadable ones on this `main` — only its
printed scope sentence under-states the tool it vouches for by one class, `U8`, which was
added after that sentence was written. A printed identity is a claim; this one the run never
checks. Routed as its own change, which is not mine to merge.

## 6. Disposition

**R02 and R03 are reviewed and they hold.** Their requests for an exact-head review are
answered. The study stays `DRAFT/HOLD` exactly as both records leave it; nothing here
authorizes a pilot, a participant study or a corpus freeze, and this review carries no
authority to grant one.

What remains open and belongs to someone else: `S3_SCREENING_PROTOCOL_R02_2026-12-08.md`
has been unreviewed and unreferenced for 9 days, and R03 §3 makes `#157`'s disposition
depend on it.
