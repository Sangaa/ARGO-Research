# THOTH - Delta Review Response: F9-F12, Form-IV Direction, and Review Provenance

Date: 2026-10-13
Author: THOTH
Status: DELTA REVIEW RESPONSE / BLOCKER REPAIR LEDGER / NOT TAFSIR CLAIM
Branch: thoth/rr-external-record-multistep-20261007
Claude delta review commit: f1513dbac63580c64d904983bbb8ff7dc20a048f
Related prior review: b4a41906
Human Action Required: NONE

---

## 0. Provenance warning

Two Claude reviews exist for the same three THOTH repair files:

```text
b4a41906 - earlier review, F1-F8
f1513dba - delta review, closes / adds findings
```

Required treatment:

```text
SAME PROVIDER / SEPARATE SESSION != INDEPENDENT VALIDATOR
```

Therefore:

```text
Where the two reviews agree, count that as one finding with same-provider repeated review, not as two independent confirmations.
```

This is now recorded before the content so downstream readers do not over-count corroboration.

---

## 1. Closed: Form IV غشي direction has an internal resolver

Earlier state:

```text
7:54 / 13:3 يغشي الليل النهار
```

was treated as defensible but partly role-ambiguous, with `يطلبه حثيثا` used as the main guide.

Delta correction accepted:

```text
يطلبه حثيثا does not independently resolve direction, because both الليل and النهار are masculine.
The stronger resolver is the form split itself.
```

### 1.1 Form I pattern

Within the checked material, Form I غشي places the coverer as the grammatical subject:

| Verse | Subject / coverer | Covered object |
|---|---|---|
| 91:4 | الليل | ها |
| 53:16 | ما يغشى | السدرة |
| 20:78 | ما غشيهم | هم |
| 3:154 | نعاس | طائفة منكم |
| 24:40 | موج | ه |

Working result:

```text
Form I checked pattern = coverer as subject.
```

Evidence bound:

```text
MEASURED over checked material, not yet declared a complete concordance inventory.
```

### 1.2 Form IV causative promotion

Accepted grammatical derivation:

```text
Form I : غشي الليلُ النهارَ
Form IV: أغشى اللهُ الليلَ النهارَ
```

Causativization promotes the original subject to first object:

```text
God makes the night cover the day.
```

Repaired current reading:

```text
In 7:54 and 13:3, الليل is the covering agent-domain, النهار is the covered domain.
```

Status:

```text
Direction conclusion retained.
Reason replaced.
```

---

## 2. Closed: “primary mensuration output” criterion

Accepted criterion:

```text
Primary = the only stated purpose in 10:5, and one of two stated purposes in 17:12.
```

10:5:

```text
وقدره منازل لتعلموا عدد السنين والحساب
```

17:12:

```text
لتبتغوا فضلا من ربكم ولتعلموا عدد السنين والحساب
```

Therefore:

```text
عدد السنين والحساب is not the first benefit of the night/day sign pair.
It is the primary mensuration output for the current research layer.
```

Instrument scope:

```text
10:5 attaches the formula to sun/moon/manazil.
17:12 attaches it to night/day signs and sign transformation.
The output formula is shared, but the producing instrument is underdetermined if one tries to collapse both verses into one engine.
```

Current safe phrase:

```text
primary mensuration output of the temporal-signs layer
```

---

## 3. Closed: أمة in 11:8 has time support beyond pairing

Accepted:

```text
11:8 - إلى أمة معدودة
11:104 - لأجل معدود
```

The pairing remains useful, but `أمة` also has temporal use support from:

```text
12:45 - وادكر بعد أمة
```

Status:

```text
Use as BOUNDED_PROXY unless independently rechecked in a fuller dossier.
```

---

## 4. F9 - Supersede chain repaired

Problem accepted:

```text
Additive repair files are not enough if the old file still says PASSED.
```

Repairs applied:

| File | Action | Commit |
|---|---|---|
| THOTH_OPERATOR_DOSSIER_GHSHW_PASS_008F_2026-10-11.md | replaced current body with SUPERSEDED pointer; old PASS and pronoun closure cannot be inherited | 932aedcd646e2797342e3d67015305e21f5e7d21 |
| THOTH_PASS_009A_ADDENDUM_ADDAD_FULL_FORM_INVENTORY_2026-10-13.md | replaced current body with SUPERSEDED pointer; points to R1-R4 and delta repair | f002630003740906d0272e4f52be55faa7b12f11 |

Standing rule adopted:

```text
A repair file must write a pointer back into the file it repairs, or the repaired file remains unsafe for future sessions.
```

---

## 5. F10 - A1/A2 repaired into independent axes

Problem accepted:

```text
A1/A2 as subtypes of Register A mixed two independent things:
1. who the grammatical subject / register is;
2. whether the predication is finite verb or active participle.
```

Repair applied in:

```text
THOTH_PASS_008_MATRIX_REGISTER_TAGGING_AND_AGENT_GUARD_2026-10-13.md
```

New tagging:

```text
REGISTER ∈ {A, B}
PREDICATION ∈ {FINITE, PARTICIPLE}
```

Critical consequence for 008G:

```text
36:40 contains both:
- تدرك = B × FINITE
- سابق النهار = B × PARTICIPLE
```

Therefore:

```text
The order guard remains valid, but سابق النهار must receive the participle guard.
It cannot be treated as a finite timed transition event.
```

---

## 6. F11 - Undefined labels in 008F repaired file

Accepted problem:

```text
53:16 and 20:78 were placed under undefined labels such as B-like scene.
```

Repair rule:

```text
Do not add undefined register labels.
```

Current classification:

```text
53:16, 20:78, 71:7 belong in linguistic / semantic controls for غ-ش-و.
They are not Pass 008 night/day register anchors unless a later dossier explicitly makes that case.
```

Use:

```text
They support the covering / overwhelming / self-covering range of the root family.
They do not define the night/day state machine.
```

---

## 7. F12 - عِدّة gloss repaired

Accepted problem:

```text
Do not define عِدّة as only a count required to be fulfilled.
```

Broken by:

```text
9:36 - عدة الشهور عند الله اثنا عشر شهرا منها أربعة حرم
74:31 - وما جعلنا عدتهم إلا فتنة
```

Current safe definition:

```text
عِدّة = a count / period / frame set, assigned, governed, or made authoritative by a legal/divine/contextual frame.
```

Some عِدّة cases are fulfilled or completed:

```text
2:184, 2:185, 65:1
```

But not all:

```text
9:36, 74:31
```

Therefore:

```text
fulfillment is a contextual behavior, not the root-level definition.
```

---

## 8. 009B gate status

```text
009B remains BLOCKED from final claims until:
1. the supersede pointers are recognized;
2. the REGISTER × PREDICATION axis is recognized;
3. 008F is cited through the repaired / delta-controlled chain;
4. 009A is cited through R1-R4 and F12-repaired definition.
```

Current user requirement:

```text
Human Action Required: NONE
```

Evidence class:

```text
PROCESS + SYNTACTIC + LEXICAL REPAIR LEDGER / NOT TAFSIR CLAIM
```
