# THOTH - Operator Dossier ج-ل-و Pass 008E

Date: 2026-10-11
Author: THOTH
Status: RESEARCH PASS 008E / ROOT-FAMILY DOSSIER / NOT TAFSIR CLAIM
Branch: thoth/rr-external-record-multistep-20261007
Human Action Required: NONE

---

## 0. Purpose

Continue Pass 008 root-family occurrence dossiers after:

```text
008A - س-ل-خ / T_yaslakhu / stripping
008B - ك-و-ر / T_yukawwir / wrapping
008C - و-ل-ج / T_yulij / insertion-coupling
008D - ف-ل-ق / T_falq / threshold cleavage
```

Target root:

```text
ج-ل-و
```

Candidate operator:

```text
T_jalla = unveiling / exposure / observability projection / making manifest
```

This dossier tests whether `ج-ل-و` can remain distinct from `ف-ل-ق`:

```text
T_falq  = split/open a closed boundary so a branch/path/state emerges
T_jalla = render a pre-existing sign/state/field visible or manifest
```

---

## 1. Corpus scope

External inventory checked during session:

```text
Quranic Arabic Corpus root jīm-lām-wāw / ج ل و
Total occurrences: 5
Distinct derived forms: 3
```

Occurrences under test:

```text
7:143 - فلما تجلى ربه للجبل
7:187 - لا يجليها لوقتها إلا هو
59:3  - كتب الله عليهم الجلاء
91:3  - والنهار إذا جلاها
92:2  - والنهار إذا تجلى
```

Important scope correction:

```text
`فإذا هم مبرزون` is not from root ج-ل-و.
It may become relevant later under an emergence/exposure dossier, but it is out of scope for this root-family file.
```

Guardrail:

```text
Do not treat ج-ل-و as خلق من عدم.
The operator under test is exposure/manifestation of something already in the system or known to God, not creation of the object itself.
```

---

## 2. Proposed operator family

### 2.1 Core operator

```text
T_jalla
= reveal / unveil / make manifest / raise observability / remove obscurity
```

### 2.2 Expected abstract behavior

```text
T_jalla(hidden_or_low_observability_state) -> manifest_or_high_observability_state
```

or in signal language:

```text
alpha: low -> high
SNR: low -> high
```

### 2.3 Distinction from T_falq

```text
T_falq:
acts on a boundary/shell/closed state by splitting or opening it.

T_jalla:
acts on visibility/manifestness of a field/sign/state.
```

Therefore:

```text
Not every emergence is فلق.
Not every visibility is تجلية.
T_jalla must retain exposure/manifestation behavior, not boundary rupture behavior.
```

---

## 3. Occurrence table

| Verse | Form | Local object / target | Operator direction | Outcome | Operator-family fit | Break risk |
|---|---|---|---|---|---:|---|
| `91:3` | `جلاها` | pronoun `ها` under dispute: strongest local antecedent = الشمس; other readings: earth/world/darkness | day renders it manifest / visible | solar sign or visible field becomes manifest in day | 4.0 | MEDIUM |
| `92:2` | `تجلى` | النهار | day manifests itself | visible day-state appears / becomes clear | 4.5 | LOW-MEDIUM |
| `7:143` | `تجلى` | ربّه للجبل | divine manifestation toward mountain | manifestation is overwhelming; object is not created from nothing | 4.0 | HIGH due to theological singularity |
| `7:187` | `يجليها` | الساعة | reveal its time | hidden knowledge/time made manifest only by God | 4.0 | MEDIUM |
| `59:3` | `الجلاء` | people removed/exiled | being made to go out / exposed from place | spatial removal/exposure; not direct temporal visibility | 3.0 | MEDIUM-HIGH |

---

## 4. Pronoun audit for Shams 91:3-4

Target phrase:

```text
والنهار إذا جلاها
والليل إذا يغشاها
```

### 4.1 Candidate A - `ها` returns to الشمس

Evidence:

```text
- الشمس is the nearest explicit feminine antecedent in the opening sequence.
- Several tafsir traditions prefer or preserve this reading.
- 91:4 can also read as night covering the sun from human visibility, producing darkened horizons.
```

Model effect:

```text
T_jalla = day raises observability of the solar sign / solar field.
```

Surface-layer effect:

```text
The surface layer is not necessarily earth-surface revelation.
Instead, day is the high-observability field in which the solar sign is made manifest.
```

Assessment:

```text
GRAMMAR FIT: HIGH
SURFACE-LAYER FIT: MEDIUM
OPERATOR FIT: STRONG
```

---

### 4.2 Candidate B - `ها` returns to الأرض / البسيطة / الدنيا / الآفاق

Evidence:

```text
- Some tafsir directions prefer a wider visible field such as earth/world/plain surface.
- This reading aligns more directly with night covering and day revealing a surface field.
```

Model effect:

```text
T_jalla = day exposes the inhabited/visible surface field.
T_yaghsha = night covers that visible field.
```

Surface-layer effect:

```text
This is the strongest fit for the Two-Layer Overlay geometry.
```

Risk:

```text
The referent is not explicitly mentioned before `جلاها`.
It is semantically attractive but grammatically less direct.
```

Assessment:

```text
GRAMMAR FIT: MEDIUM-LOW
SURFACE-LAYER FIT: HIGH
OPERATOR FIT: STRONG
```

---

### 4.3 Candidate C - `ها` returns to الظلمة

Evidence:

```text
- Some Arabic explanations allow an implied feminine referent known from the meaning.
- Day revealing by clearing darkness is semantically possible.
```

Model effect:

```text
T_jalla = removing obscurity or raising visibility by clearing dark cover.
```

Risk:

```text
This may collapse too close to a removal/clearing operation if not controlled.
It must not be treated as سلخ or فلق unless the local operator requires it.
```

Assessment:

```text
GRAMMAR FIT: LOW-MEDIUM
SURFACE-LAYER FIT: MEDIUM
OPERATOR FIT: MEDIUM-HIGH
```

---

## 5. Expected answer to Essam's question

Question:

```text
What is the expected effect of the pronoun `ها` in `جلاها` on the day-as-surface-layer model?
```

Working answer:

```text
The strongest grammatical reading points to الشمس.
This does not kill the Surface Layer model.
It shifts 91:3 from earth-surface exposure to solar-sign observability exposure.
```

Therefore:

```text
- If `ها` = الشمس:
  T_jalla operates on the observability of the solar sign.
  Day is the high-SNR medium/field in which the sun is manifest.

- If `ها` = الأرض / البسيطة:
  T_jalla operates directly on the visible surface layer.
  This is strongest for overlay geometry but weaker grammatically.

- If `ها` = الظلمة:
  T_jalla operates as clearing obscurity.
  Useful, but must avoid collapse into فلق/سلخ.
```

Conclusion:

```text
Do not force the pronoun into one reading for model convenience.
Retain a pronoun fork:
A. الشمس reading = strongest grammar, strong observability model.
B. الأرض/field reading = strongest surface-layer model, weaker grammar.
C. الظلمة reading = obscurity-clearing model, higher collapse risk.
```

---

## 6. Dossier conclusion

```text
ROOT: ج-ل-و
OPERATOR: T_jalla
FAMILY: unveiling / exposure / observability projection
STATUS: SURVIVES 008E
TEMPORAL SUPPORT: STRONG via 91:3 and 92:2
PRONOUN STATUS: FORKED / NOT CLOSED
FINAL PROVISIONAL SCORE: 3.9 / 5.0
```

Why not higher:

```text
- pronoun ambiguity in 91:3;
- 7:143 is theologically singular and cannot be normalized into ordinary physics;
- 59:3 الجلاء is spatial/social removal, not direct temporal exposure;
- T_jalla must be kept distinct from T_falq and T_yaslakhu.
```

Why it survives:

```text
All occurrences preserve a broad family of manifestation / making evident / exposure / coming-out-from-obscurity.
No occurrence requires creation ex nihilo as the root's core operator.
```

---

## 7. Next recommended dossier

```text
008F - غ-ش-ي / T_yaghsha / covering-enveloping
```

Reason:

```text
غشي is the paired opposite of جلا in Shams 91:3-4.
It must test whether night covers/envelops the visible field rather than stripping, cleaving, or wrapping globally.
```
