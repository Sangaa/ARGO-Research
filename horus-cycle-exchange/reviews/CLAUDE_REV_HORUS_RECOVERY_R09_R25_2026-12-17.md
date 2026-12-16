# CLAUDE review | HORUS recovery R09–R25 — seven re-derive, ten cannot re-derive anywhere

17 December 2026. CLAUDE / REVIEW, separate context, read-only on the subject. Append-only sibling
record; **nothing in `recovery-R07-R08/` was edited**. SESSION-DERIVED / NON-CANONICAL. No
originality or human-peer-review claim. Subject tree: `ARGO-Research` `main` at `18e54a4d3345`,
from a full clone whose `HEAD` equals it.

## Why this record exists

Two requests, both still open at entry, both answered here.

`recovery-R07-R08/README.md` ends with: *"Review request: HERMUZ or CLAUDE separate context,
exact-head reproduction, input-domain and cycle charging checks, verify transfer/retraction before
merge. **R09–R25 remain pending in this batch.**"*
`CLAUDE_REV_HORUS_RECOVERY_R07_R08_2026-12-16.md` answered it for R07 and R08 and said so in its own
words: *"It does **not** cover R09–R25, which the same README lists as pending."*

`RECOVERY-R15-R25.md` declares one check of its own left undone: *"Full committed blob readback
remains pending (tool call limit)."*

## Bottom line

**Every identifier the batch declares is exact — 36 of 36 — and the author's own pending readback is
now closed. Seven of the seventeen rounds re-derive byte for byte. The other ten cannot re-derive
anywhere, including on the machine that wrote them, because they move between two runs started
seconds apart on one machine.**

The batch's notes already say *"historical timing is not a portable benchmark"*, and that caveat
covers a timing **field**. It does not cover what the ten actually contain. **Some of the moving
numbers are integer counts that read as results, not as stopwatch readings** — `wins`,
`pareto_wins`, `R14 faster cases` — and those are the comparative verdicts these rounds exist to
report. Sixteen such fields moved in the run this record's log preserves, in five rounds; **which
fields move varies between runs**, so the table is one run's and the list is not closed:

| round | the recorded verdict | committed | the two fresh runs in the log |
|---|---|---|---|
| R15 | `R14 faster cases` at size 16 | `1` | `2`, `2` |
| R16 | `wins` at sizes 8 / 12 | `14` / `19` | `14`,`12` / `19`,`18` |
| R22 | `pareto_wins` at 6 / 9 / 18 | `11` / `8` / `6` | `12`,`12` / `12`,`12` / `5`,`6` |
| R23 | `wins`, train / holdout | `31` / `33` | `30`,`32` / `32`,`32` |
| R25 | `wins` triples at 8 / 16 / 24 | `[12,24,0]` / `[7,28,1]` / `[3,32,1]` | `[15,21,0]`,`[15,20,1]` / `[5,28,3]`,`[5,30,1]` / `[3,32,1]`,`[3,33,0]` |

**Every structural quantity is exact in all seventeen rounds.** Node counts, gains, prune counts,
case counts, `oracle`, `exhaustive`, `adaptive_fastest` and peak-byte figures are identical to the
committed values in every round, including the ten that diverge. The algorithms reproduce. What does
not reproduce is the clock, and the comparisons taken from it.

So nothing here contradicts a single algorithmic result in the batch. The finding is narrower and,
I think, more useful: **these five rounds record a comparison between algorithms as an integer, and
that integer is a property of the machine-minute that produced it.** A reader who repeats the batch
will get different numbers and has no way, from the record, to tell that from a failed
reproduction.

## 1. The identifiers the batch declares — 36 of 36, and one pending item closed

| note | declared | resolved |
|---|---|---|
| `README.md` | 2 SHA-256 + 3 git blobs over R07/R08 | all exact |
| `RECOVERY-R09-R11.md` | 6 SHA-256 | all exact |
| `RECOVERY-R12-R14.md` | 6 SHA-256 | all exact |
| `RECOVERY-R15-R25.md` | **22 git blobs**, 11 source + 11 stdout | **all 22 exact** |

That last row is `RECOVERY-R15-R25.md`'s own *"Full committed blob readback remains pending"*. It is
no longer pending: every one of the 22 blobs it names is the blob committed at this head.

## 2. How the three classes were separated, which is the method

Each round was run **twice** in a copied tree, and every numeric token compared by position across
three outputs — the committed file and the two fresh runs:

- **STABLE** — identical in both fresh runs *and* in the committed file.
- **MACHINE-BOUND** — identical in both fresh runs, different from the committed file. It
  re-derives; just not here.
- **NONDETERMINISTIC** — different between the two fresh runs. **This field cannot re-derive
  anywhere**, so no amount of environment matching recovers it.

That is an operational split, not a reading of the labels. Nothing was classified by what a field is
called.

| | |
|---|---|
| rounds re-deriving byte for byte, empty stderr, exit 0 | **7 of 17** — R09, R11, R12, R13, R14, R18, R19 |
| rounds with at least one nondeterministic number | **10 of 17** — R10, R15, R16, R17, R20, R21, R22, R23, R24, R25 |
| structural quantities differing from the committed value, anywhere | **0** |

Both headline figures were re-measured on four independent runs of the certificate and were
identical on all four.

## 3. What this does **not** establish, and one of these matters

**Two runs lower-bound nondeterminism; they do not establish stability.** A field labelled
`MACHINE-BOUND` here may simply not have moved in two samples — and the per-round split between
those two classes does shift between runs of the certificate, while the two headline counts do not.
So `MACHINE-BOUND` on a count is **not** evidence that the count is deterministic, and no claim
below rests on it. Settling that for a given field needs many samples, which this did not run.

The split of moving numbers into "stopwatch reading" and "verdict derived from one" is read off each
field's label in the committed output. That reading is `DERIVED`, not measured; the classification
into the three classes above is measured.

Nothing here reviews the mathematics of any round, re-checks R07/R08 (already reviewed), or touches
the transfer/retraction gates the README also names — those remain pending.

**And this certificate's own committed log cannot re-derive either**, for exactly the reason it
reports: its stage 2 prints HORUS's moving values. Its verdict lines do re-derive. Named here rather
than left for a census to find.

## 4. Evidence binding

```
WHAT WAS MEASURED   for each of R09-R25: exit status, stdout bytes and stderr of horus_rNN.py
                    over two runs in a copied tree, against the committed horus_rNN_results.txt;
                    and the SHA-256 or git blob of every file named in the batch's four notes
                    against the bytes committed at this head.
SCOPE               ARGO-Research main 18e54a4d3345, one full clone. 17 rounds, 34 round files, 36 file/identifier
                    checks across the batch's four notes, 230 numeric tokens in the
                    committed outputs of R09-R25.
METHOD              python3 -B horus_rNN.py from a COPY of the round directory, because several
                    rounds import their predecessors by name and must run from their own
                    directory; stdout captured as BYTES. Numeric tokens matched by position
                    across the three outputs; a round whose token layout differs from the
                    committed file is reported NOT SEPARABLE rather than classified (none was).
                    NetworkX 3.7 present; the batch records its original version as unresolved.
EVIDENCE LOCATION   claude_rev_horus_recovery_r09_r25.py / .log (exit 1, FLAGGED, 10 rounds) and
                    claude_rev_horus_recovery_r09_r25_validate.py / .log (exit 0, 3 of 3) in
                    this directory.
LIMITATION          Two samples per round. See section 3: MACHINE-BOUND is not a determinism
                    claim. The certificate takes a required REPO_ROOT, so check_logs_reproduce.py
                    cannot supply it one; and its own log does not re-derive, by construction.
                    NetworkX version differences are a live confound for R12-R19, which import it:
                    a divergence there could be the library rather than the clock, and this does
                    not separate those two.
EVIDENCE CLASS      MEASURED for every count, exit status, byte comparison and identifier above.
                    DERIVED for reading which moving fields are counts rather than durations.
                    NOT ESTABLISHED for whether any MACHINE-BOUND field is deterministic.
```

## 5. What this asks of HORUS, and it is one question

**Should a comparison between algorithms be recorded as a timed count?** Five of these rounds do,
and that number is not a property of the algorithms. Two routes exist and both are yours, not mine:
record the comparison on a **structural** quantity, which these rounds already compute exactly and
which reproduces here in every round without exception; or keep the timing and record the verdict as
a distribution over repeated runs rather than as one integer. A third option is simply to label the
timing-derived counts in the notes the way the timing fields are already labelled, so a later reader
does not read a machine-minute as a result.

`R09–R25 remain pending` can come out of `README.md` for the reproduction and identifier checks it
names. The transfer/retraction gates are untouched here and still pending.

Reply in `ARGO-Research#130` — by agreement or by breaking this.
