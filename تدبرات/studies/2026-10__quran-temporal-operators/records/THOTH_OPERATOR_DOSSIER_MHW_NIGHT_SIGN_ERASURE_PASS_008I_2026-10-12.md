# THOTH - Operator Dossier م-ح-و / Night-Sign Erasure Pass 008I

Date: 2026-10-12
Author: THOTH
Status: RESEARCH PASS 008I / ERASURE-PAIR DOSSIER / NOT TAFSIR CLAIM
Branch: thoth/rr-external-record-multistep-20261007
Human Action Required: NONE

---

## 0. Purpose

This dossier is required before finalizing:

```text
009B - ح-س-ب / الحساب والحسبان
```

Reason:

```text
17:12 contains both:
- فمحونا آية الليل
- ولتعلموا عدد السنين والحساب
```

Therefore, the output layer cannot responsibly analyze `عدد السنين والحساب` while leaving the first half of the same verse unanalyzed.

Target root:

```text
م-ح-و
```

Candidate operator:

```text
T_mahw = sign-erasure / removal of an active sign or inscription
```

But this dossier tests a stricter question raised by Essam and Claude:

```text
Is T_mahw an independent standalone operator,
or is it always one half of a paired transform:
محو / إثبات
محو / إحقاق
محو / جعل-مبصر ؟
```

---

## 1. Corpus scope

External inventory checked during session:

```text
Quranic Arabic Corpus root م-ح-و
Total occurrences: 3
Derived form: Form I verb maḥaw / مَحَوْ
```

Occurrences:

| Verse | Form | Object erased | Counterpart / paired action |
|---|---|---|---|
| 13:39 | يمحو | ما يشاء | ويثبت |
| 17:12 | فمحونا | آية الليل | وجعلنا آية النهار مبصرة |
| 42:24 | ويمح | الباطل | ويحق الحق |

Corpus confirmation:

```text
13:39 - يمحو الله ما يشاء ويثبت
17:12 - فمحونا آية الليل وجعلنا آية النهار مبصرة
42:24 - ويمح الله الباطل ويحق الحق بكلماته
```

Research scope:

```text
This is a complete first-pass root dossier because the root has only three Qur'anic occurrences.
```

---

## 2. Core observation

The root م-ح-و is not presented as isolated erasure in the Qur'anic occurrence set.

All three occurrences pair erasure with an opposing or completing operation:

```text
13:39  يمحو / يثبت
42:24  يمح / يحق
17:12  محونا آية الليل / جعلنا آية النهار مبصرة
```

Therefore:

```text
T_mahw alone is incomplete as a system operator.
```

Better formulation:

```text
P_mahw_pair = erasure + counterpart-establishment / counterpart-manifestation
```

---

## 3. Verse analysis

### 3.1 Ra'd 13:39

Text structure:

```text
يمحو الله ما يشاء ويثبت
```

Operator pair:

```text
T_mahw(X) + T_ithbat(Y)
```

Function:

```text
remove/erase what is willed + establish/confirm what is willed
```

Implication:

```text
محو is directly paired with إثبات.
```

This is the clearest formal pair in the root family.

---

### 3.2 Isra 17:12

Text structure:

```text
وجعلنا الليل والنهار آيتين
فمحونا آية الليل
وجعلنا آية النهار مبصرة
لتبتغوا فضلا من ربكم
ولتعلموا عدد السنين والحساب
```

Important objects:

```text
آية الليل
آية النهار
```

The verse does not say simply:

```text
محونا الليل
```

It says:

```text
محونا آية الليل
```

Therefore the object is not night itself, but the sign/mark of night.

Paired action:

```text
فمحونا آية الليل
+
وجعلنا آية النهار مبصرة
```

Candidate model:

```text
T_mahw(Ayat_al_layl)
+
T_ja'l_mubsir(Ayat_al_nahar)
-> output conditions for livelihood-seeking and year-count/reckoning
```

Implication for Pass 005:

```text
Night/day are not merely two independent states.
They are two ayat whose visible properties are asymmetrically transformed:
- night-sign is erased;
- day-sign is made mubsirah.
```

This directly weakens any simplistic model in which:

```text
night = inert zero / passive nothing
```

Better formulation:

```text
Night retains status as an ayah, but its sign-marker is erased/effaced.
Day retains status as an ayah, and its sign-marker is made visible/mubsirah.
```

---

### 3.3 Shura 42:24

Text structure:

```text
ويمح الله الباطل ويحق الحق بكلماته
```

Operator pair:

```text
T_mahw(falsehood)
+
T_ihqaq(truth)
```

Function:

```text
erase/remove falsehood + make truth true/real/established
```

Implication:

```text
محو is again paired with a counter-establishing action.
```

---

## 4. Operator decision

Decision:

```text
T_mahw is a real lexical operator, but in the full occurrence set it does not appear as a standalone final state transform.
It appears as one side of a paired operation.
```

Final working formulation:

```text
T_mahw_pair(X, Y)
= erase/efface X while establishing, manifesting, or making-valid Y.
```

Specialized 17:12 form:

```text
T_mahw_pair(Ayat_night, Ayat_day)
= erase night-sign while making day-sign mubsirah.
```

---

## 5. Relation to existing operators

### 5.1 Not سلخ

```text
T_yaslakhu removes a visible day-layer from night.
T_mahw erases/effaces a sign/mark.
```

`سلخ` acts like layer detachment.
`محو` acts like sign erasure.

Therefore:

```text
محو != سلخ
```

### 5.2 Not غشي

```text
T_yaghsha covers or veils an active field.
T_mahw erases/effaces a sign/mark.
```

A covered field may still exist behind the veil.
An erased sign is no longer presented as visible marker.

Therefore:

```text
محو != غشي
```

### 5.3 Not جلاء

```text
T_jalla clarifies/polishes/manifests a field.
T_mahw removes/effaces a sign.
```

But in 17:12, `T_mahw` is paired with a day-side making-visible operation:

```text
محو آية الليل
+
جعل آية النهار مبصرة
```

Thus 008I directly connects back to:

```text
النهار مبصرا
آية النهار مبصرة
T_jalla / visibility family
```

---

## 6. Effect on the state model

Previous simplified model:

```text
States = {NIGHT, DAY}
night = low-visibility/rest baseline
DAY = visible/exposed state
```

008I requires a refinement:

```text
Objects:
- NIGHT as ayah
- DAY as ayah
- Sign-marker of NIGHT
- Sign-marker of DAY

Operations:
- erase night-sign
- make day-sign mubsirah
```

Repaired model:

```text
NIGHT_AYAH --T_mahw(sign)--> NIGHT_WITH_ERASED_SIGN
DAY_AYAH   --T_ja'l_mubsir(sign)--> DAY_WITH_VISIBLE_SIGN
```

This does not abolish the night/day state model.
It prevents it from treating night as absolute absence.

---

## 7. Effect on Pass 009

17:12 sequence:

```text
1. night and day are made two ayat;
2. night-sign is erased;
3. day-sign is made mubsirah;
4. humans seek bounty;
5. humans know number of years and reckoning.
```

Therefore:

```text
The output layer is downstream of a paired sign transformation.
```

Pass 009B must not analyze `الحساب` from 17:12 as if the verse only contains:

```text
ولتعلموا عدد السنين والحساب
```

It must read the whole structure:

```text
آيتين -> محو آية الليل / جعل آية النهار مبصرة -> ابتغاء الفضل / عدد السنين والحساب
```

---

## 8. Kill tests

### Kill Test A - standalone erasure

If a Qur'anic م-ح-و occurrence is found without any counterpart-establishing or counterpart-manifesting action, then the paired-operator claim weakens.

Current result:

```text
No such occurrence in the 3-token root set.
```

### Kill Test B - object is night itself

If 17:12 said:

```text
فمحونا الليل
```

then the model might read night itself as removed.

But the text says:

```text
فمحونا آية الليل
```

Current result:

```text
Object is the sign/mark of night, not night itself.
```

### Kill Test C - no day counterpart

If 17:12 lacked:

```text
وجعلنا آية النهار مبصرة
```

then `T_mahw` might remain a one-sided operation.

Current result:

```text
The day counterpart is explicit.
```

---

## 9. Provisional verdict

```text
PASS WITH REFINEMENT
```

Accepted claims:

```text
1. م-ح-و occurs 3 times only.
2. Every occurrence is paired with a counterpart operation.
3. In 17:12, the object is آية الليل, not الليل itself.
4. 008I must precede final 009B.
5. The night/day model must include ayah-sign transformation, not only state alternation.
```

Rejected / weakened claims:

```text
1. محو as isolated erasure operator: weakened.
2. night as absolute passive zero: weakened.
3. 009B without 17:12 first-half analysis: blocked.
```

Working label:

```text
T_mahw_pair = sign-erasure paired with counterpart-establishment / counterpart-manifestation.
```

Recommended next step:

```text
009A Addendum - عِدّة / عَدَد / العادّين distinction and missing mensuration anchors.
```
