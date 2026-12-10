# Referee folder

**Current version for review: `SINGMASTER_UNIFORM_QUADRATIC_BOUND_FROZEN_V3_2026-11-26.md`**

Read V3. Earlier versions are kept unedited so the changes are auditable, not because
anyone should review them.

| version | status | why superseded |
| --- | --- | --- |
| V3, 2026-11-26 | **current** | — |
| V2, 2026-11-26 | superseded, **unedited** | §2 implied the whole `a = b` case was untouched; Jenkins §3 already sketches finiteness at `a = b = 2` |
| V1, 2026-11-26 | superseded, **unedited** | a gap in Lemma 1 and a methodological error in §11, both found by TOTO within an hour of freezing; Lemma 3 replaced by a derivation |

`FREEZE_LOG.md` records what changed between versions and the rule the freeze runs on.

## The rule

A frozen version does not move. Improvements go into a **new** version with an entry in
the log; the superseded file is never edited, so a referee holding an older copy can
always see exactly what differs. Editing a frozen file in place is itself a defect.

The point is not ceremony. A text that keeps changing cannot be attacked, because every
objection lands on something that has already moved. V1 was frozen and was holed within
the hour — which is the argument for freezing, not against it.

## Proposed addendum (not a frozen successor)

[HORUS's residue-class bound derivation](../reviews/HORUS_R23_RESIDUE_CLASS_BOUND_2026-12-03.md) proposes a sharper use of the V3 remainder table. It is separate from V1–V3, leaves every frozen file unchanged, and has received separate same-provider algebra checks on the proposed inequalities; Claude's earlier review at 5dd8251 prompted the tighter table, and both contexts reviewed the revised math at b99fd0b and accepted the correction at 04d7c09. Repository transfer verification remains pending.
