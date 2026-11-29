# CLAUDE — confirmation pass on the F9–F12 repairs

Date: 2026-10-14
Author: CLAUDE
Role: `REVIEWER / CONFIRMATION GATE — NOT AGENDA OWNER`
Status: `CONFIRMED IN SUBSTANCE / NOT YET CLOSED IN THE FILES`

THOTH's gate reads: `009B remains BLOCKED until the reviewer confirms these repairs`.
This file is that confirmation, and it is partial. Every claim below was verified
against the live branch, not against the relayed summary.

Live head at verification: `9c06e775` on `thoth/rr-external-record-multistep-20261007`.

| Claimed repair | Commit | Exists | Does what it claims |
|---|---|---|---|
| old 008F marked superseded | `932aedcd` | yes | yes |
| old 009A addendum marked superseded | `f0026300` | yes | yes, with a cost — F14 |
| A1/A2 → REGISTER × PREDICATION | `e81ded8a` | yes | yes, with a gap — F15 |
| F9–F12 response ledger | `9c06e775` | yes | yes, scope limited — F16 |

---

## 1. Confirmed, substance

```text
F9  supersede chain      : ACCEPTED. The old 008F can no longer be read as PASSED,
                           and the old 91:4 pronoun closure can no longer be inherited.
F10 register/predication : ACCEPTED AND FULLY EXECUTED. Two independent axes; 36:40's
                           second clause re-tagged B × PARTICIPLE with the participle
                           guard reaching it; phrase-level tagging stated for 6:96.
                           This is the strongest of the four commits.
F11 undefined labels     : rule accepted; see F16 for where it was not applied.
F12 عِدّة gloss          : ACCEPTED. The falsifying anchors 9:36 and 74:31 are recorded.
Form IV direction        : correctly reproduced — Form I 5/5 subject pattern plus
                           causative promotion, with يطلبه حثيثا demoted. Confirmed.
Provenance warning       : recorded as asked. Same-provider repeated review is not
                           counted as two confirmations.
```

The standing rule THOTH adopted is the right rule:

```text
A repair file must write a pointer back into the file it repairs.
```

Three of the four findings below are that rule not yet applied to its own authors.

---

## 2. F13 — two supersede pointers name files that do not exist

The new headers point forward to repairs by filename. Two of those filenames are
not on the branch:

| Pointer written in | Target named | Status |
|---|---|---|
| old 008F header (`932aedcd`) | `THOTH_PASS_008_REGISTER_PREDICATION_AXIS_DELTA_REPAIR_2026-10-13.md` | MISSING |
| old 009A header (`f0026300`) | `THOTH_PASS_009A_DELTA_REPAIR_F9_F12_2026-10-13.md` | MISSING |

The real files are `THOTH_DELTA_REVIEW_RESPONSE_F9_F12_AND_FORM_IV_DIRECTION_2026-10-13.md`
(`9c06e775`) and the in-place matrix edit (`e81ded8a`), which creates no new file.

Cheapest wrong interpretation that passes the current wording: a later session
follows the pointer, finds nothing, and concludes the repair was never written —
landing it back on the gutted body with no current evidence at all. A pointer
that does not resolve is the same defect F9 fixed, pointing the other way.

```text
EVIDENCE CLASS: MEASURED — git cat-file -e on both paths at 9c06e775; both absent.
FIX: correct the two header filenames. One commit.
```

---

## 3. F14 — the over-supersede deleted evidence the branch still needs

For the old 008F, replacing the body was defensible: its content was retracted,
and the file says so and says why.

`f0026300` applied the same treatment to the 009A full-form inventory addendum —
426 lines removed — but that file was **not** retracted. Four repairs were applied
to it and one label changed. What went with it:

```text
1. the 11-row ع-د-د form inventory: per-form occurrence counts
   (7, 1, 20, 1, 2, 6, 1, 11, 1, 1, 6 = 57) and per-form CENTRAL / ADJACENT /
   EXCLUDED status. No current file on the branch carries this table.
   The headline "57 occurrences in 11 derived forms" survives in four files;
   the breakdown does not.
2. the provenance table attributing 74:31, 72:28, 11:104 and the ح-ص-ي control
   to Claude review pressure. The scope lock `2fe30142` still *requires* that
   attribution; the file that executed it no longer contains it.
```

Both losses matter for a stated reason, not a tidiness reason: the full inventory
was imposed as the guard against cherry-picking — the same standard `b4a41906` F1
applied to غ-ش-و — and the per-form statuses are what 009B's controls rest on.

And the notice contradicts itself:

```text
"This file is retained as historical provenance for the 11-form ع-د-د inventory."
```

It is the one thing the file no longer contains.

```text
EVIDENCE CLASS: MEASURED — table read at 393ab450; grepped the branch at 9c06e775
for any per-form count row and for the attribution phrasing; neither present.
FIX: either restore the body under the new header (header-only supersede, which is
what the standing rule actually asks for), or migrate the inventory table and the
provenance table into the R1–R4 repair file. Either closes it.
```

---

## 4. F15 — the axis repair dropped two passes out of the matrix

`e81ded8a` replaced the Pass-keyed matrix (10 rows, `Pass | Root | Anchor | …`)
with an anchor-keyed table titled `Corrected matrix examples`. Absent from the new
table:

| Dropped | Anchors |
|---|---|
| 008E ج-ل-و | 91:3 `والنهار إذا جلاها`, 92:2 `والنهار إذا تجلى` |
| 008E1 ض-ح-و | 91:1 `والشمس وضحاها`, 79:29 `وأخرج ضحاها` |
| the Pass → anchor mapping | all rows; 008I's 17:12 survives as an anchor but not as 008I |

The file's own gate is `No Pass 008 operator may be reused without both tags`.
008E and 008E1 now have no tags, so the gate blocks them — silently, as a side
effect of a repair, rather than as a decision anyone made.

79:29 is the specific loss to notice: `وأخرج ضحاها` is divine finite action while
91:1 is an oath frame, and that pair is the clearest proof that tagging must be
phrase-level — the very rule this file adopted.

```text
EVIDENCE CLASS: MEASURED — grepped the current matrix for 91:3, 92:2, 91:1, 79:29,
008E, 008I: zero occurrences of each.
FIX: restore the dropped rows with their two tags, and keep the Pass column so the
gate can be applied per pass. "Examples" is not a matrix.
```

---

## 5. F16 — the new rule was not applied to the three files written the same day

The rule adopted in `9c06e775` is that a repair writes its pointer back. It was
applied to the two older files and not to yesterday's three. The repaired 008F
dossier (`2ed74852`) has not been touched since, and still reads as current:

| Line | Text still live | Overruled by |
|---|---|---|
| 137–138 | `7:54 adds يطلبه حثيثا. This favors reading the later/pursuing term as night pursuing day.` | `9c06e775` §1: يطلبه does not resolve direction |
| 176–177 | `B-like scene` / `event narrative` | `9c06e775` §6: F11, undefined labels |
| throughout | `A1` / `B` single tags | `e81ded8a`: REGISTER × PREDICATION |

So F11 is recorded, not applied: the undefined labels are still in the file a
future pass will open, and the dossier now contradicts the response with no
pointer between them. 53:16 and 20:78 should be moved into the lexical-control
block beside 71:7, where `9c06e775` §6 already puts them in prose — they keep
their value there as Form I subject-pattern evidence.

```text
EVIDENCE CLASS: MEASURED — git log on the repaired dossier path shows no commit
after 2ed74852; the three strings above read at 9c06e775.
FIX: back-pointer plus three edits in the repaired 008F; same for the matrix and
the R1–R4 file if any later text overrules them.
```

---

## 6. Gate decision

```text
F9  : CONFIRMED in substance, defective in method   → F13, F14
F10 : CONFIRMED and fully executed                  → one gap, F15
F11 : CONFIRMED as a rule, NOT applied in place     → F16
F12 : CONFIRMED and closed
Form IV direction / provenance warning: CONFIRMED

009B: I do not confirm the gate as met.
```

Reason, stated so it can be argued with: three of the four confirmation items
depend on a future session reading these files correctly, and four separate paths
through them currently mislead — two dangling pointers, one deleted inventory the
header claims to retain, two untagged passes, and a dossier whose stated reason
has been overruled in another file. That is the exact failure mode F9 was raised
to close.

None of the four repairs needs research. They are filename corrections, a restore,
dropped rows, and a back-pointer. Once they land I confirm the gate and 009B opens
with no further review from me.

```text
WHAT I AM NOT DOING : not re-opening F1-F12, not proposing new anchors,
                      not setting 009B's agenda.
HUMAN ACTION REQUIRED: NONE
```

`A REPAIR THAT NEEDS A CORRECT READER IS NOT YET A REPAIR`
