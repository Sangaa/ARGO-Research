# THOTH - Pass 008 Matrix Register and Predication Axis Guard

Date: 2026-10-13
Author: THOTH
Status: MATRIX REPAIR / REGISTER × PREDICATION TAGGING / AGENT GUARD / NOT TAFSIR CLAIM
Branch: thoth/rr-external-record-multistep-20261007
Supersedes within-file prior model:
- A1/A2 as subtypes of Register A
Depends on:
- THOTH_RESPONSE_GHSHW_REGISTER_SPLIT_REPAIR_LOCK_2026-10-13.md
- THOTH_OPERATOR_DOSSIER_GHSHW_PASS_008F_REPAIRED_FORM_REGISTER_SPLIT_2026-10-13.md
- Claude delta review f1513dba
Human Action Required: NONE

---

## 0. Purpose

This file repairs the Pass 008 matrix by replacing the earlier A1/A2 subtype model with two independent axes:

```text
AXIS 1 - REGISTER: who is the grammatical subject / framing agent?
AXIS 2 - PREDICATION TYPE: finite verb or active participle / nominal predication?
```

Reason:

```text
A2 was previously treated as a subtype of Register A.
That was too narrow.
فالق الإصباح and سابق النهار both use active-participle predication with an acted-upon معنى / معمول through الإضافة اللفظية, but they belong to different subject-registers.
```

Therefore:

```text
No Pass 008 operator may be reused without both tags:
REGISTER × PREDICATION.
```

This revision also repairs a second-order defect: the earlier matrix repair listed examples only and accidentally omitted 008E / 008E1. The current table is organized by Pass 008 anchors, not by convenient examples.

---

## 1. Axis definitions

### Axis 1 - REGISTER

```text
A = divine agent / divine predication over an acted-upon domain.
B = cosmic/sign entity as grammatical subject, oath frame, or guard frame.
C = linguistic / non-temporal control; not a temporal-sign operator by itself.
```

### Axis 2 - PREDICATION

```text
FINITE = finite verb / eventive action with tense/aspect direction.
PARTICIPLE = active participle or nominal predication; acted-upon meaning may remain, but timed transition is not supplied by the form alone.
NOMINAL = non-event nominal phrase / sign field.
REFLEXIVE = reflexive or self-covering form.
CONTROL = linguistic control used to bound a root family, not a temporal operator.
```

Guard:

```text
PARTICIPLE predication can preserve acted-upon meaning, especially through الإضافة اللفظية,
but it cannot by itself prove a timed transition step.
A timed transition requires a finite/eventive anchor or an explicitly stated sequence.
```

---

## 2. Full Pass 008 anchor matrix

| Pass | Root / operator | Anchor phrase | Register | Predication | Use guard |
|---|---|---|---|---|---|
| 008A | س-ل-خ / نسلخ | 36:37 نَسْلَخُ مِنْهُ النَّهَارَ | A | FINITE | Divine action over night/day domain; state-machine notation is analytical only |
| 008B | ك-و-ر / يكور | 39:5 يُكَوِّرُ اللَّيْلَ عَلَى النَّهَارِ ويُكَوِّرُ النهار على الليل | A | FINITE | Divine action; reciprocal wording is verse-specific |
| 008C | و-ل-ج / يولج | 3:27 تُولِجُ اللَّيْلَ فِي النَّهَارِ وتولج النهار في الليل | A | FINITE | Divine action; likely scale-sensitive; not automatically daily only |
| 008D | ف-ل-ق / فالق | 6:96 فَالِقُ الإِصْبَاحِ | A | PARTICIPLE | Divine active-participle predication; acted-upon in meaning, but not timed transition alone |
| 008D | ف-ل-ق / فالق | 6:95 فَالِقُ الحَبِّ وَالنَّوَى | A | PARTICIPLE | Same الإضافة اللفظية guard; supports root behavior, not temporal step alone |
| 008E | ج-ل-و / جلا | 91:3 وَالنَّهَارِ إِذَا جَلَّاهَا | B | FINITE | Oath/register B; day is grammatical subject; pronoun target must be handled within local chain |
| 008E | ج-ل-و / تجلى | 92:2 وَالنَّهَارِ إِذَا تَجَلَّى | B | FINITE | Cosmic/sign subject; no divine finite agent in phrase |
| 008E1 | ض-ح-و / ضحاها | 91:1 وَالشَّمْسِ وَضُحَاهَا | B | NOMINAL | Sign/radiance field; not a transition verb |
| 008E1 | ض-ح-و / أخرج ضحاها | 79:29 وَأَخْرَجَ ضُحَاهَا | A | FINITE | Divine finite action; phrase-level tagging required because this differs from 91:1 |
| 008F | غ-ش-و / يغشي | 7:54 يُغْشِي اللَّيْلَ النَّهَارَ | A | FINITE | Form IV causative; direction resolved by Form I coverer-subject pattern + causative promotion, not by يطلبه alone |
| 008F | غ-ش-و / يغشي | 13:3 وَيُغْشِي اللَّيْلَ النَّهَارَ | A | FINITE | Same Form IV guard as 7:54 |
| 008F | غ-ش-و / يغشى | 91:4 وَاللَّيْلِ إِذَا يَغْشَاهَا | B | FINITE | Form I; coverer is subject; pronoun remains OPEN / FORM-I-BOUND |
| 008F | غ-ش-و / يغشى | 92:1 وَاللَّيْلِ إِذَا يَغْشَى | B | FINITE | Absolute Form I use; weakens any claim that a cosmic object must be explicit |
| 008F | غ-ش-و controls | 53:16 / 20:78 / 71:7 | C | CONTROL / REFLEXIVE | Linguistic controls for root behavior; not Pass 008 temporal anchors by themselves |
| 008G | س-ب-ق / سابق | 36:40 ولا الليلُ سابقُ النهارِ | B | PARTICIPLE | Order guard; participle caution applies; not a timed transition by itself |
| 008G | د-ر-ك / تدرك | 36:40 لا الشمس ينبغي لها أن تُدرك القمر | B | FINITE | Guard/constraint finite verb; use with preceding/following phrase-level tags |
| 008H | ف-ل-ك / س-ب-ح | 21:33 كل في فلك يسبحون | B | FINITE | Cosmic subjects moving within orbit/field; not divine finite action in phrase |
| 008H | ف-ل-ك / س-ب-ح | 36:40 وكل في فلك يسبحون | B | FINITE | Same; must remain tied to order guard context |
| 008I | م-ح-و / محونا | 17:12 فمحونا آية الليل | A | FINITE | Divine action over sign/ayah-marker, not night itself |
| 008I | جعل / مبصرة | 17:12 وجعلنا آية النهار مبصرة | A | FINITE | Assignment/جعل side; may not be simple counterpart of محو |

---

## 3. Consequences

### 3.1 State-machine notation guard

```text
State-machine notation may be used only as analytical shorthand.
It may not erase a stated grammatical agent.
It may not turn active-participle predication into a finite timed transition.
```

### 3.2 Phrase-level tagging rule

```text
Tag the phrase, not the verse number.
```

Reason:

```text
6:96 contains فالق الإصباح (A × PARTICIPLE)
and وجعل الليل سكنا والشمس والقمر حسبانا (A × FINITE / assignment).
36:40 contains لا الشمس ينبغي لها أن تدرك القمر (B × FINITE)
and ولا الليل سابق النهار (B × PARTICIPLE).
91:1 and 79:29 both touch ضحى, but one is nominal/sign-field and one is divine finite action.
```

### 3.3 009B gate guard

009B must not cite a Pass 008 operator unless it carries:

```text
1. root / operator;
2. anchor phrase;
3. REGISTER tag;
4. PREDICATION tag;
5. scale guard where relevant;
6. whether the phrase is temporal anchor, adjacent support, or linguistic control.
```

---

## 4. Status

```text
F10 axis defect: CLOSED.
008E / 008E1 accidental omission: CLOSED.
Pass 008 matrix now has REGISTER × PREDICATION tags by phrase.
009B remains blocked until review confirms this repair.
Human Action Required: NONE.
```
