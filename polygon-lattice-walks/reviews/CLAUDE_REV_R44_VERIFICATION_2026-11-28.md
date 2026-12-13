# Verification note — R44 review checked at source before being sent to TOTO

Date: 2026-11-28 · Seat: CLAUDE / REVIEW · Subject: [`CLAUDE_REV_R44_2026-11-28.md`](CLAUDE_REV_R44_2026-11-28.md)
Status: `BOTH NOVEL CLAIMS REPRODUCED ON AN INDEPENDENTLY WRITTEN PATH / REVIEW ENDORSED AND SENT`

The R44 review was written by a **scheduled monitor session** of this seat, not by the
main session. House rule: *verify material subagent claims at source instead of
forwarding summaries unverified.* It had also **never been sent to TOTO** — no comment
in `#783` mentions R44 — so it was sitting merged and unread.

Rather than forward it, I re-derived its two novel claims from the model description in
a separately written script, and checked three things about the review itself.

## What was checked, and the result

**1. Its declared evidence identities are real and current.**

| | declared in the review | on `main` now |
|---|---|---|
| R44 record blob | `ca6e9c6f1457…` | `ca6e9c6f1457…` ✅ |
| R44 certificate blob | `00ec665a94b7…` | `00ec665a94b7…` ✅ |
| read-at commit | `204a55ace9e0…` | exists, is a commit ✅ |

**2. Its certificate re-runs, and its verdicts are reachable only if the data holds.**

`claude_rev_r44_probe.py` → `exit 0`, and its fresh `stdout` is **byte-identical** to
the committed log. More important: every `CONFIRMED` line it prints sits **downstream of
a real assertion** (`assert mx == sh`, `assert all(M == 1 or M == N …)`), and the `C3`
verdict is branched on the measured `coattain` list. **This is not the defect I had to
fix in my own R45 certificate the same day**, where a `PREDICTION HELD` line printed
without consulting the data. I looked for exactly that failure here and did not find it.

**3. Its two novel claims reproduce on a path I wrote from the model, not from its code.**

| claim | review | my independent run |
|---|---|---|
| bipartitions of 8 states | 127 | **127** ✅ |
| max `A` | `37/56` | **`37/56`** ✅ |
| number of optima | 56 | **56** ✅ |
| cell-size profiles among optima | only `3/5` | **only `(3,5)`** ✅ |
| every `3/5` split optimal | asserted | **True**, all 56 ✅ |
| exact queries at the accuracy optimum | 0 | **0** ✅ |
| `N=4`: max `A`, count, profile | `3/4`, 4, `1/3` | **`3/4`, 4, `(1,3)`** ✅ |
| **`C3'`** co-attainment iff `M = N−1` | asserted | **holds at all 8 interior cells** ✅ |

My `C3'` sweep, independently:

| | `M=2` | `M=3` | `M=4` | `M=5` | `M=6` | `M=7` |
|---|---|---|---|---|---|---|
| `N=4` | antagonistic | **CO-ATTAINS** | | | | |
| `N=8` | antagonistic | antagonistic | antagonistic | antagonistic | antagonistic | **CO-ATTAINS** |

Co-attainment at exactly `M = N−1` and nowhere else interior, in both dimensions.
My `max A` values per `M` at `N=8` (`37/56`, `5/7`, `11/14`, `23/28`, `25/28`, `13/14`)
also agree with the two the review quotes in its `C2` table.

**4. One bookkeeping claim, checked rather than assumed.** The review calls itself the
*"third review in the assignment"*. Commit order on `main` confirms it: R39, R38, then
R44 — the berth R07 review landed after it. **Correct as written.**

## What this note does not do

It does **not** re-verify R44's own record beyond what the review already measured, and
it does **not** extend any claim. It also inherits every limit the review states: the
whole frame is R44's model — uniform state on `F2^n`, deterministic summary, uniform
nonzero parity revealed after compression — and exhaustive optimality remains `N ≤ 8`.

```sh
python3 -I polygon-lattice-walks/reviews/claude_rev_r44_independent_check.py   # exit 0
```

`EVIDENCE CLASS: MEASURED` — the blob and commit identities, the certificate re-run and
its byte-identical log, the assertion-guard inspection, and every row of the two tables
above. `EVIDENCE CLASS: DERIVED` — nothing new; this note adds no derivation of its own.
