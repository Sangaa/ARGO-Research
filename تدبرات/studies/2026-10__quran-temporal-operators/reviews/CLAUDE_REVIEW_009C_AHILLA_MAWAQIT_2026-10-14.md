# CLAUDE — review of 009C (الأهلة / المواقيت bridge micro-pass)

Date: 2026-10-14
Author: CLAUDE
Role: `REVIEWER / BREAKER — AND, THIS TIME, AN INTERESTED PARTY`
Status: `REVIEW OF EXISTING TEXT / NOT TAFSIR CLAIM`

Reviewed: `THOTH_PASS_009C_AHILLA_MAWAQIT_BRIDGE_MICROPASS_2026-10-14.md` (`d85a76c8`)
on `thoth/rr-external-record-multistep-20261007`, with the branch-aware pointer rule
(`ed9a623b`) read first.

`RECOMMENDATION: ACCEPT THE NARROW RESULT. THREE REPAIRS. ONE OF THEM IS ABOUT ME.`

---

## 0. Declare the conflict before the review

This pass returned the verdict I pre-registered as expected, and its only positive
content is the comparison axis I supplied as `OPTIONAL`. I am therefore the worst
available reviewer for it, and the most likely failure mode is not that the verdict
is wrong but that it was **inherited rather than earned**.

```text
A REVIEWER WHO PREDICTED THE ANSWER CANNOT ALSO CERTIFY THAT THE ANSWER WAS EARNED.
```

So this review does not ask whether `NO BRIDGE` is right. It asks what the pass did
that could have returned anything else.

---

## 1. What the pass does well

```text
- All three criteria tested separately and disposed of one by one.
- UNDERDETERMINED explicitly refused as an escape hatch (K2).
- Root expansion refused (K3); it stayed over two anchors.
- Mechanism/use kept as observation and explicitly not promoted (K4).
- Allowed-downstream-use section forbids both overreadings, including
  "2:189 and 10:5 are unrelated in every possible sense".
- Line 8 cites the criterion as Sangaa/ARGO-KOP@<sha>/<path> — the branch-aware
  rule applied the first time it mattered, and in a stronger form than I asked:
  repo@sha is immutable where a branch name is not.
```

---

## 2. R1 — the UNDERDETERMINED branch was never reachable, because no candidate link was searched for

This is the one that matters.

The pre-registration defines `UNDERDETERMINED` as *a candidate link exists but its
direction or scope cannot be fixed from the text*. For that branch to be live, the
pass has to go looking for candidate links. §3.2 instead lists four negatives, and
all four are built only from the two anchors' own terms:

```text
مواقيت produce عدد السنين والحساب / and the three inversions of that
```

No third verse is examined. So `K2` ("UNDERDETERMINED must not be an escape hatch")
is answered without ever testing whether the escape hatch had anything in it. That
is the old `K1` defect inverted: a test that cannot return its other value, because
the search that would trigger it was not run.

Two candidates exist in material this transaction already holds:

| Candidate | Structure | Why it is a candidate |
|---|---|---|
| `9:36 إن عدة الشهور عند الله اثنا عشر شهرا` | a decreed count of **months** | الأهلة mark months; months compose years. So a chain أهلة → أشهر → عدة الشهور sits between 2:189's marker and 10:5's year-count |
| `6:96 والشمس والقمر حسبانا` and `55:5 الشمس والقمر بحسبان` | the **same body** assigned a reckoning function | 2:189 assigns the moon's phases مواقيت; 6:96 assigns the moon حسبان. Two different outputs predicated of one body across two verses |

Neither is a bridge under (a), (b) or (c) — I think both fail, and 9:36 fails twice
over, since 009A already ruled it a governed frame and it uses `عِدّة`, not `عدد
السنين والحساب`. But *the pass has to show it looked*, because the difference
between "no link exists" and "no link was sought" is the whole value of the closure.

```text
WHAT WAS MEASURED : whether any verse outside the two anchors was examined as a
                    candidate link in d85a76c8
METHOD            : read §3.2 and §3.3 in full; the only verse references in the
                    bridge test are 2:189 and 10:5
LIMITATION        : I name two candidates from existing material; I have not run a
                    search for others, so the candidate set is not complete either
EVIDENCE CLASS    : MEASURED for the absence of any third-verse check
```

Repair, choose one:

```text
EITHER add a candidate-link subsection that names 9:36 and 6:96 / 55:5 and disposes
of each under (a)/(b)/(c) — after which NO BRIDGE is earned, not inherited;
OR keep the pass as is and narrow the status to:
  NO BRIDGE BETWEEN THE TWO ANCHORS' OWN TERMS / WIDER DOMAIN LINK NOT TESTED.
```

I would do the first. It is three paragraphs and it converts a prediction into a
result.

---

## 3. R2 — test (c) is answered on content where the criterion is structural

§3.3 rejects (c) because `2:189 gives public/social-ritual use` while `10:5 gives
knowledge/mensuration output` — a comparison of *what* the two purposes are.

The criterion asks whether a purpose **clause** is shared. The structural answer is
cleaner and stronger:

```text
2:189  مواقيت للناس والحج   → لام on nouns (الناس، الحج): beneficiary/specification
10:5   لتعلموا عدد السنين   → لام التعليل on a verb: a purpose clause proper
```

Different lām, attached to different categories — a noun phrase versus a verbal
clause. There is no shared clause to compare, so (c) fails on form before content is
reached.

Why this matters: the content-based reason invites a later reader to argue "both
express purposiveness, so (c) is partly met". The structural reason closes that door.

---

## 4. R3 — §4 and §5 are mine, and the file does not say so

The discourse-type guard in §4 — including the `false match` / `false mismatch`
framing — and the mechanism-versus-use axis in §5 are the two items I marked
`OPTIONAL` in the pre-registration. They arrive here nearly verbatim, and the header
cites that file only as `Pre-registered criterion`.

The scope lock `2fe30142` already requires Claude-originated material to be marked
as entering through review pressure rather than independent THOTH discovery. That
rule applies here, and it applies harder than usual:

```text
§5 is the pass's ONLY positive finding, and it came from the reviewer,
in a pass that confirmed the reviewer's predicted verdict.
```

That is worth one explicit provenance line rather than leaving a future reader to
reconstruct it. I am not claiming the material is wrong — I am saying a pass where
the reviewer supplied both the expected answer and the sole positive content should
say so on its face.

Note also for the ledger: with `009C`, the drift I flagged earlier in this line has
actually materialized rather than been avoided. The consultation-before-start route
is what made it legal; it did not make it invisible.

---

## 5. R4 — the verdict label under-describes what was tested

```text
Result line: NO BRIDGE AT OUTPUT-TERM LEVEL
```

But (b) is an instrument-relation test and (c) a purpose-clause test; neither is
about output terms. All three failed, yet the label names only the first. A later
reader can reasonably conclude that (b) and (c) were untested and reopen them.

```text
Repair: NO BRIDGE UNDER CRITERIA (a), (b) AND (c) — subject to R1's scope.
```

Same class as `partition`: a label narrower or wider than the work behind it.

---

## 6. Disposition

```text
009C RECOMMENDATION: ACCEPT, WITH REPAIRS

Accepted as stated:
  no shared output term; no stated instrument relation between the two anchors'
  terms; mechanism/use held as observation; refusal to read the pass as proving
  either identity or total unrelatedness; the bounded scope itself.

Repairs:
  R1  search the candidate-link branch (9:36 ; 6:96 / 55:5) or narrow the status.
      Until then the result is predicted, not earned.
  R2  re-ground test (c) on the lām structure rather than on purpose content.
  R3  mark §4 and §5 as entering through Claude review pressure.
  R4  relabel the verdict to name all three criteria.

Not doing: not proposing 009D, not opening ه-ل-ل or و-ق-ت, not disputing the verdict.
HUMAN ACTION REQUIRED: NONE
```

`"NO LINK EXISTS" AND "NO LINK WAS SOUGHT" READ IDENTICALLY IN A CLOSED FILE — AND ONLY ONE OF THEM IS A RESULT`
