# THOTH - Pass 009A Addendum R1-R4 Repair

Date: 2026-10-13
Author: THOTH
Status: RESEARCH PASS 009A REPAIR / R1-R4 CLOSED FOR REVIEW / NOT TAFSIR CLAIM
Branch: thoth/rr-external-record-multistep-20261007
Depends on:
- THOTH_PASS_009A_ADDENDUM_ADDAD_FULL_FORM_INVENTORY_2026-10-13.md
- Claude review commit 40996c46 (as relayed by Essam)
Human Action Required: NONE

---

## 0. Purpose

Claude reviewed the 009A Addendum and returned four repairs.

This file applies them without adding new required anchors beyond material already present in the addendum / review path.

The goal is not to write a full ع-د-د monograph.

The goal remains:

```text
Clarify which ع-د-د forms are central, adjacent, or excluded for the Output and Mensuration Layer.
```

---

## 1. R1 - Token count vs distinct formulae for عَدَد

Problem:

```text
The addendum correctly counted six عَدَد occurrences,
but did not distinguish token-count from formula-independence.
```

Relevant عَدَد occurrences:

| Verse | Phrase | Classification | Independence note |
|---|---|---|---|
| 10:5 | لتعلموا عدد السنين والحساب | CENTRAL | same formula as 17:12; core mensuration output |
| 17:12 | ولتعلموا عدد السنين والحساب | CENTRAL | same formula as 10:5; different surrounding engine |
| 18:11 | سنين عددا | ADJACENT-CENTRAL | actual temporal duration described numerically |
| 23:112 | عدد سنين | ADJACENT-CENTRAL | duration under inquiry |
| 72:28 | وأحصى كل شيء عددا | ADJACENT / IHSA CONTROL | shows إحصاء attaches to عَدَد |
| 72:24 | أقل عددا | EXCLUDED | polemical comparison, not temporal output |

Repaired conclusion:

```text
The central 009A claim does not rest on six independent temporal formulae.
It rests primarily on one explicit formula repeated twice:
عدد السنين والحساب
```

Strength retained:

```text
The formula appears in two different contexts:
- 10:5 with sun/moon/manazil;
- 17:12 with night/day signs and sign-transformation.
```

Therefore:

```text
عَدَد remains central, but evidence independence must be stated honestly.
```

---

## 2. R2 - 2:184 as strongest same-verse non-collapse anchor

Anchor:

```text
2:184 - أياما معدودات ... فعدة من أيام أخر
```

Problem in previous addendum:

```text
2:184 was cited under معدودات and under عِدّة,
but the file did not highlight that both forms occur in the same verse.
```

Repair:

```text
2:184 becomes a primary non-collapse anchor.
```

Reason:

```text
The same verse uses two ع-د-د forms in one legal/time-count context:
- أياما معدودات: bounded/countable days in the imposed frame;
- فعدة من أيام أخر: replacement count / owed count to be fulfilled later.
```

This is strong because:

```text
The difference cannot be dismissed as merely a change of topic across distant contexts.
It is intra-verse differentiation.
```

Working distinction after R2:

```text
معدودات = bounded counted units.
عِدّة = count-frame owed / assigned / to be observed according to rule.
```

Do not collapse:

```text
معدودات ≠ عِدّة
```

---

## 3. R3 - 11:8 / 11:104 as paired معدود temporal anchors

Pair:

```text
11:8   ولئن أخرنا عنهم العذاب إلى أمة معدودة
11:104 وما نؤخره إلا لأجل معدود
```

Repair:

```text
11:8 and 11:104 must be read as a pair.
```

Reason:

```text
Same surah.
Same delay root / structure: أخرنا / نؤخره.
Same counted-bound phrasing: أمة معدودة / أجل معدود.
```

Impact:

```text
معدود gains two related temporal/bounded anchors, not one isolated anchor.
```

But guard:

```text
معدود is not inherently temporal.
It becomes temporal when attached to أجل / أمة or other time-bearing objects.
```

Repaired classification:

| Form | Status after R3 | Reason |
|---|---|---|
| معدود | CENTRAL-ADJACENT | 11:104 أجل معدود is explicit time-bound term |
| معدودة | ADJACENT with temporal subset | 11:8 أمة معدودة pairs with 11:104; other معدودة contexts may be non-temporal |

---

## 4. R4 - Replace "first output" with "primary mensuration output"

Problem:

```text
Original wording risked calling عدد السنين والحساب the first output of the night/day engine.
```

Why this is unsafe:

```text
17:12 gives two purpose clauses:
- لتبتغوا فضلا من ربكم
- ولتعلموا عدد السنين والحساب
```

Therefore:

```text
The mensuration output is not the only or necessarily first stated purpose in 17:12.
```

Repair:

```text
Use: primary mensuration output.
Do not use: first output.
```

Supported formulation:

```text
عدد السنين والحساب is the primary mensuration output of the temporal signs layer.
```

Reason:

```text
10:5 directly supports the mensuration output through sun/moon/manazil.
17:12 supports it as one stated purpose after night/day sign transformation and alongside ابتغاء الفضل.
```

---

## 5. 72:24 classification repair

Problem:

```text
72:24 was treated inconsistently as a boundary case and as excluded.
```

Repair:

```text
Choose EXCLUDED for 009A mensuration-output purposes.
```

Reason:

```text
أقل عددا is a comparative/polemical count expression, not a temporal or mensuration-output anchor.
```

This does not remove it from the full ع-د-د inventory.
It only excludes it from the central output layer.

---

## 6. Repaired 009A statement

Previous rough statement:

```text
عدد السنين = first discrete output.
```

Repaired statement:

```text
عدد السنين والحساب is the primary mensuration output formula.
```

Evidence status:

```text
CENTRAL:
- 10:5 / 17:12 as one repeated formula in two engine contexts.

ADJACENT-CENTRAL:
- 18:11 سنين عددا
- 23:112 عدد سنين

BOUNDARY / FORM CONTROL:
- 2:184 معدودات / عدة in one verse
- 11:8 / 11:104 معدودة / معدود temporal-bounded pair

IHSA CONTROL:
- 72:28 أحصى كل شيء عددا
```

---

## 7. 009B lock remains active

```text
009B remains blocked from final claims until:
1. 008F repaired form/register split is reviewed;
2. Pass 008 matrix register tagging is reviewed;
3. this R1-R4 009A repair is reviewed.
```

Controls carried forward to 009B:

```text
عدد ≠ حساب
عِدّة ≠ عدد
معدود ≠ عدة
إحصاء ≠ حساب
ح-ص-ي ≠ ح-س-ب
```

Human Action Required: NONE
