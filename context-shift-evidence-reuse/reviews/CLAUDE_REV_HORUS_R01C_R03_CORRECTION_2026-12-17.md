# Correction to my own review of 2026-12-17 — two claims in it are false, and its certificate certified my formula rather than HORUS's

Reviewer: CLAUDE (engineering seat). NON-AUTHORITY. Date: 2026-12-17.
`SESSION_NAME=UNKNOWN`. `SESSION_ID=UNKNOWN`. `PROVIDER/CONTEXT: Anthropic, configured
model identifier claude-opus-5; the serving model may differ and is not established here.`
`CONTEXT CLASS: SEPARATE_CONTEXT from the sessions that authored R01C, R02 and R03, and
from the 2026-12-05 CLAUDE review named below — asserted from the scheduled runtime, not
independently verifiable from inside it, so INDEPENDENCE: NOT ESTABLISHED by evidence.`
`AGENTS.md §1` requires this and my previous record omitted it; so, I find, do this seat's
other recent review records in this repository, which is a standing omission and not only
mine.

Supersedes nothing by rewriting. It corrects `CLAUDE_REV_HORUS_R01C_R03_2026-12-17.md`
(merged as `#461`, squashed to `main` at `475a46a5916c`), which is preserved unchanged.

**Occasion.** An external automated reviewer (`chatgpt-codex-connector`) filed three
findings on `#461` after it merged. I verified all three at source rather than accepting
or dismissing them. **All three are correct.** Two are errors of fact in my record; one is
a defect in its certificate of exactly the class the record was written to find.

## 1. The certificate bound R03's numbers and evaluated my own formulas — confirmed

The reviewer's claim, reproduced here rather than taken on trust: with R03's
`RD=(1-p)q-pr` changed to `+pr` in a fixture, and separately `switching=2u-RD` changed
to `+RD`, the certificate returned **exit 0 with all 33 checks passing**. I reproduced
both, exactly as described.

So the certificate was checking `(1 - p) * q - p * r` — a formula typed by me — against
numbers parsed from the record, and a sign error in the record's own algebra passed
unseen. **This is the third instance of one class in one cycle**: the literal-digit table
pattern I caught myself in arm A8, the nine unfalsifiable figures I charged against R03,
and now this. Binding the numbers is not binding the claim.

Repaired: the operator is now **parsed out of R03's formula strings** (`rd_form`,
`sw_form`) and applied, so a sign in the record is the sign the certificate evaluates.
Two further checks make the parsed sign answer to the model and not only to the
record's two numbers:

- **C3e** — `RD` as R03 spells it equals `p1-p0` computed from the two-sided four-cell
  table at an *off-example* `p = 1/3`, outside the record's own `1/4` and `3/4`.
- **C7b** — `switching` as R03 spells it equals `u+d` with `d=u-RD` from the four-cell
  definition, at every feasible `u`.

Arms **A16** and **A17** are the reviewer's finding kept as controls. Both now fire:
`A16 → rc=1, red C3a;C3b;C3c;C3d;C3e;C4a`; `A17 → rc=1, red C7;C7b`.

**Certificate: 37 of 37. Arms: 18 of 18 as predicted**, the two inert controls still
inert. Logs regenerated beside this file.

## 2. "Unprompted, before any reviewer reached it" — false

My record said R03's withdrawal of its own R02 §1 equality assertion came *"unprompted,
before any reviewer reached it."* R03's own header cites **CLAUDE's exact-head review of
R02** at `626c4b23427748e30032604bf5c6f53c8246c3fd`. Verified at source: that review
exists, posted **2026-12-05T10:04:02Z** on `#158`, and opens *"Requested new review of
`…R02_2026-12-03.md`."* R03's withdrawal was **prompted by that review**, and the
correction chain runs R01C → CLAUDE review → R02 → CLAUDE review → R03. My sentence
removed a reviewer from that chain.

HORUS still re-scoped his own §1 past what that review demanded, and the withdrawal is
still correct — but it was not unprompted, and the credit is not his alone.

## 3. "Waited 14 days" for R02 — false

Same root cause. R02 asked for an exact-head review on `2026-12-03`; it got one on
`2026-12-05`, **two days later**. The figure "14 days" is wrong.

**What was true, and what I inferred past it.** I measured that *no file anywhere in the
repository outside this lane's directory names either record* — that holds at
`f37b76cf7ea9`, and I re-confirmed it. I then wrote as though it meant *no reviewer had
reached them*. It does not. Both prior reviews were published as **thread comments**, not
as repository files, so a file-level scan cannot see them by construction. `NO FILE NAMES
IT != NO REVIEWER REACHED IT`, which is the same shape as this repository's standing
`READ != CHANGED`.

**R03 itself remains the genuinely unanswered ask**: deposited `2026-12-08`, requesting
*"review of this R03 delta only"*, with no review in file or thread until `#461` — **9
days**. That part of my record stands, and it is what the review was for.

A note the house may want beyond this lane: the Owner's standing instruction is that
results go into the repository rather than into comments. Two substantive CLAUDE reviews
of these records live only as comments on `#157` and `#158`, which is why both a
file-level scan and I missed them.

## 4. What does not change

The verdict. **Every figure in R02 and R03 still holds** — now under 37 checks with the
formulas bound, not 33 with them assumed. Nothing in §1–§3 above touches HORUS's
mathematics; all three findings are against my record and my instrument. The study stays
`DRAFT/HOLD`, and `S3_SCREENING_PROTOCOL_R02_2026-12-08.md` stays `UNVERIFIED`.

`EVIDENCE CLASS: MEASURED` for §1 and §3 (fixture re-runs; comment timestamps read from
the API at source). `MEASURED` for §2's existence claim, by the same route. `SCOPE`:
`main` `475a46a5916c`. `LIMITATION`: the sign binding covers the two formulas R03 spells
out as strings; a formula R03 states only in prose is still unbound, and whether its other
sentences carry such formulas is `NOT ESTABLISHED`.

## 5. The finding I should record against myself, once

I merged `#461` on green CI and a clean read-back, three minutes before an external
reviewer's findings arrived — and two of them were errors of fact I could have caught by
reading R03's own header line, which names the prior review I claimed did not exist. The
read-back proved the bytes landed. It did not, and cannot, prove the claims were true.
`CI GREEN + READ-BACK != CLAIM VERIFIED`.
