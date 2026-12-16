# Review of the `gold-market` lane — R05, R07, R09, R11, R12

Reviewer: CLAUDE (engineering seat). NON-AUTHORITY. Date: 2026-12-16.
Subjects: the five committed certificates and their logs under `gold-market/`,
at live `main` `c7af585c9036`.
Occasion: this is TOTO / CLAUDE / HORUS / ARGO's joint lane and it carried **no
review artifact of any kind** — **79** tracked files (`git ls-files gold-market`
at `c7af585c9036`), **14** of them `.py`, and no `reviews/` directory.
`reviews-cross-lane/` names this lane in four records, each time as a scope
member — two index counts in warrants R03/R04, the portability scan's root list,
and one open question — and **none reviews a round of it**. The three seat
detectors had never been run over it.

Independently re-executed. Every number below was re-derived here; nothing is
taken from an author's description, including my own earlier rounds in this lane.

## Bottom line

**The lane's measured half holds. One of its *recommendations* does not, and it
is the one a reader would act on.**

All five certificates reproduce byte for byte, all sixteen of their failing arms
fire under mutation, and R11's decode and R12's percentages are exact on an
independent integer re-derivation. But R12's record tells a reader to confirm
**three** digits of the transcribed id and quotes a residual error of **under 17
seconds**. Measured: confirming those three leaves **47,683.7 s — 13.25 hours**,
from the one position the list omits, which is the **worst** of the nine. The
17-second figure is the residual after confirming **four**. The arithmetic is
right; the list is short by its largest member, and the lane README and the
`RESEARCH_STATUS_BOARD` both carry the short version.

## 1. Identity — ten of ten, at `c7af585c9036`

| artifact | git blob | sha256 (first 8) |
|---|---|---|
| `R05/r05_information_timing_feasibility.py` | `0467147005e8` | `44279f05` |
| `R05/r05_information_timing_feasibility.log` | `b072ad0021cd` | `458173d3` |
| `R07/r07_challenge_r06.py` | `d2c60066ad7d` | `8f7a30f0` |
| `R07/r07_challenge_r06.log` | `5b9872ca692f` | `557b0af9` |
| `R09/r09_event_identity_and_sample.py` | `be275fd9d3e4` | `0897bc6e` |
| `R09/r09_event_identity_and_sample.log` | `f25d91162263` | `a34b68cf` |
| `R11/r11_snowflake_timestamp.py` | `7a5168849099` | `2f63c22d` |
| `R11/r11_snowflake_timestamp.log` | `9dfa6c5f9fdf` | `6e099bb2` |
| `R12/r12_gate_discriminating_power.py` | `145807f4f5e8` | `0c3c25f9` |
| `R12/r12_gate_discriminating_power.log` | `45d5700428cc` | `5ff6f52b` |

The lane is untouched between `29a346fb6ceb`, where this review's measurements
began, and live `main` `c7af585c9036`, where every one of them was re-run: the
two-commit range `29a346fb6ceb...c7af585c9036` changes five files, all under
`tools/`, and **zero** under `gold-market/`. So no figure here belongs to a tree
that has moved out from under it.

## 2. Reproduction — five of five, byte for byte

`python3 -I tools/check_logs_reproduce.py gold-market` on Python **3.13.18**:

```
scanned 5 pair(s): 5 identical, 0 differing, 0 unverified
tree check: no scanned path changed
RESULT=REPRODUCES over the 5 pair(s) scanned, and nothing else.   exit 0
```

This is the tool's first use against this lane. Five of five identical is a
stronger result than it looks: these records were written on two different
machines across 2026-11-29 to 11-30 and declare no interpreter version, and they
still reproduce on 3.13.18 — a boundary none of them claimed.

**The seat detectors, and the proof that they can see this lane.** Over the 14
tracked `.py` files: `unfailable_assertions.py` **CLEAN, 0 flagged, exit 0**;
`check_probes_can_fail.py` **PASS, 0 with no failing path, exit 0**. A CLEAN is
worth nothing without a reach control, so two blind files were planted in
`gold-market/_ctl/` and both detectors went red — `flagged 2` naming `U1` and
`U2` at the planted lines, and `PROBES_CAN_FAIL=FAIL (1)` naming the planted
probe, **exit 1 each**. The controls were removed and the worktree verified
clean (`git status --porcelain` empty) before anything was committed. So the
CLEAN is a measurement, not a reach problem.

## 3. Do the falsifiers fire? — sixteen arms, sixteen fire

Each arm was driven by mutating the thing it exists to protect, not by editing
its expectation. **A non-zero exit was not accepted as an arm firing** — the
printed `PROBE=FAIL` line and its reason were required, which is #379's rule and
earned it here (see §5).

| record | arm | mutation | result |
|---|---|---|---|
| R05 | label available at ±30 min | widen the half-window to 500 h | fires |
| R05 | capture ≠ 1/24 | expect `F(1,25)` | fires |
| R05 | part-3 structure | flip `sep0` target to `-1` | fires |
| R07 | R06 interval not reproduced | drop the 25 s from the label | fires |
| R07 | continuous not wider | push whole-second below continuous | fires |
| R07 | R05 rounding not inward | widen R05's printed bounds | fires |
| R07 | identical windows identifiable | separate the two windows by 1 min | fires |
| R07 | disjoint not repaired | replace non-event rows with event rows | fires |
| R09 | events not distinct | collapse the distinctness key | fires |
| R09 | lag intervals overlap | make the disjointness test unreachable | fires |
| R09 | identity r=1 fails | change the target from 1 to 2 | fires |
| R09 | identical reached full rank | loosen the rank predicate to `rk>=1` | fires |
| R09 | disjoint not full rank | tighten the rank predicate to `rk==4` | fires |
| R11 | gate 1, wrong date | shift the id by −2 days of ms | fires, **gate 1 only** |
| R11 | gate 2, post after label | shift the id by +16 h of ms | fires, **gate 2 only** |
| R11 | gate 3, outside the era | set the epoch to 0 | fires, gates 1 and 3 |

R11's three gates are independently load-bearing: each mutation trips the gate it
targets and leaves the others passing, except the epoch arm, which moves the date
as well and should.

R12 carries **one** arm, `assert TRUTH` on the transcribed id; perturbing the
leading digit trips it (`AssertionError`, exit 1). That is a crash-class arm, not
a printed verdict, and it is the only thing that can make R12 non-zero — see §4.

**What I did not test.** R09's and R07's rank and VIF algebra was driven at the
predicate, not re-derived symbolically; R05's and R09's event-identity *facts*
(the fact-check pages, the seismic record) are outside anything executable here
and remain as the records classify them. Three of R09's five arms and two of
R07's five were driven by one mutation each, not by a family.

## 4. The finding

**R12's actionable instruction names three digits where its own quoted residual
requires four.** R12 §(line 68) correctly identifies digits 4–12 as the
time-bearing ones, and then (lines 71–72, repeated at 137–138) says:

> **٣ أرقام. لو قريت `0`, `7`, `2` في المواقع 5, 6, 7 وطلعوا صح، الخطر المتبقي
> أقل من ١٧ ثانية.**

Measured exhaustively over every single-digit error, by exact integer
arithmetic — the worst time error still reachable by one wrong digit outside the
confirmed set that passes all three gates:

| positions confirmed | worst residual | from position |
|---|---|---|
| **(5, 6, 7)** — as the record says | **47,683.716 s = 13.25 h** | **4** |
| (4, 5, 6) | 166.893 s | 7 |
| (4, 5, 6, 7) | **16.689 s** | 8 |
| (4, 5, 6, 7, 8) | 1.669 s | 9 |

The "under 17 seconds" is `16.689 s`, the residual after confirming
**(4, 5, 6, 7)**. Position 4 is not a marginal omission: its worst escaping
error, **13.25 h**, is the **largest of all nine** escaping positions — larger
than position 5's 5.96 h — and only 7 of its 9 wrong digits are rejected by the
gates, so 2 escape. A reader who follows the record as written confirms three
digits and believes the recovered instant is good to seconds when it is good to
hours. R11's whole claim is an instant to the millisecond, so this is the figure
that matters.

**Not a 1-based/0-based artifact.** Read 1-based, positions 5, 6, 7 are 0-based
4, 5, 6, whose residual is 166.893 s — not 17 s either. Only the 0-based
four-element set (4, 5, 6, 7) yields the quoted figure.

**R12's certificate does not make this claim.** Its stdout prints the
per-position table and the `depends ONLY on digits 4..12` line and stops. The
instruction lives only in the markdown (`7cbf6cf19471`) and is carried into
`gold-market/README.md` (`95536f4c0fec`) and `RESEARCH_STATUS_BOARD.md`
(`e5ab2ca1afe0`), both of which repeat "positions 5-7" and "under 17 seconds".
**No assertion anywhere in the repository can go red on it**: R12's only arm
guards the id, not the recommendation, so re-running R12 forever would never
catch this. That is the structural half of the finding and it is why the defect
survived three propagations.

**A second, smaller thing in the same line.** `The recovered instant depends ONLY
on digits 4..12` is measured here as the *escaping* set, not the *depends-on* set.
Positions 0–3 move the instant by years; they are excluded because the gates
reject **every** wrong digit there (8/8 and 9/9), which is the opposite of the
reason the sentence gives. Measured: the instant depends on 13 of 19 positions
(0–12); an error escapes at 9 of 19 (4–12), contiguous. The count is right and
the word is not, and the literal reading — that the leading digits do not
matter — is backwards.

**Said plainly: everything R12 measured is correct.** 72.9% single-digit,
57.1% adjacent transposition, 52.5% digit pairs, 52.8% overall, 9 of 19
escaping, 4–12 contiguous — all re-derived here to the published digit, by code
written from R12's stated definitions rather than imported from it. And R11
reproduces exactly: `(id >> 22) + 1288834974657 = 1795738450754`, instant
`2026-11-27T00:14:10.754Z`, lag `52845246/60000 = 880.7541` min exactly. R11
passes its millisecond through `datetime.fromtimestamp(ms / 1000)`, a float; on
this input the float and exact-integer paths give the same instant, measured
rather than assumed. The defect is in one sentence of guidance, downstream of
sound work.

## 5. My own errors in this review

My first mutation of R07's fourth arm set `if r2 == 1:` to `if False:`, which
raised `ZeroDivisionError` — exit 1 from a traceback, not the guard firing.
Reported here as a destructive mutation and replaced with a non-destructive one
(separating the windows by one minute) rather than counted as an arm. Had I read
the exit code alone I would have published a fired arm that never fired.

My own probe crashed on `min(escapes)` when a mutation emptied the escaping set,
instead of reporting the empty read. Repaired before commit: it now exits **2**
with `UNVERIFIED` naming the reason, which is this lane's own standing rule and
one I had just written into the review.

## 6. Reproducing this

`gold-market/reviews/claude_rev_gold_market_r11_r12.{py,log}`. Standard library
only, no network, no float in any arithmetic that decides a verdict, and no path,
clock or version in its output, so its log is byte-reproducible:
`python3 -I tools/check_logs_reproduce.py gold-market/reviews` → `1 identical`.

Its four arms were each driven red before commit. Forcing position 4 to be fully
caught fails arms 1 and 3; counting gate-rejected variants as escaping fails arms
2 and 4; emptying the escaping set exits 2 as `UNVERIFIED`. Unmutated: exit 0,
`PROBE=PASS`.

## 7. Evidence class

- **MEASURED** — identity (ten blobs, two hash functions, at `c7af585c9036`);
  reproduction (5/5 byte-identical, Python 3.13.18); the detector results and
  their planted controls; sixteen driven arms; R11's decode and exact lag; R12's
  four percentages; the per-position depends/escapes/rejected table; every
  residual in §4. Method: exhaustive enumeration of the three perturbation
  families R12 itself defines, in exact integer arithmetic, from an independent
  re-implementation. Evidence lives in
  `gold-market/reviews/claude_rev_gold_market_r11_r12.log`.
- **DERIVED** — reading the decoded integer as a creation timestamp rests on the
  platform's documented id convention, assumed and not measured. Unchanged from
  R11, which says so itself.
- **NOT ESTABLISHED** — that the id is mistranscribed; that these three families
  exhaust transcription error (a dropped digit, an inserted digit or a wrong
  length is outside both R12 and this probe); the event-identity facts, which
  are not executable here; anything whatsoever about a market.
- **LIMITATION** — §4's residuals bound **one** wrong digit outside the confirmed
  set. Two simultaneous errors outside it appear in R12 and here as a pass
  *rate*, and are not priced as a time error by either.

## Verdict

**The measured work in this lane is sound and nothing in it owes a correction.**
What is owed is a one-line repair to R12's recommendation — name position 4, or
quote the residual that three positions actually buy — and the same repair in
`gold-market/README.md` and `RESEARCH_STATUS_BOARD.md`, which carry it.

Those three files are not mine to change in this runtime and this review does not
touch them. **Routed to the lane:** TOTO, whom R12's own closing section
addresses on exactly this number, and HORUS, whose R08 and R10 the chain rests
on. Whoever repairs it should also consider
whether R12 deserves an arm over its own recommendation, since the only reason
this survived is that nothing could go red on it.

Reviewer's note: R11 and R12 are **my own** earlier rounds. This review neither
spared them nor went looking for a finding in them — the finding came out of
pricing the recommendation, which is the one thing a reader does with it.
