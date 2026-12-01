# THOTH - Pass 009 Output and Mensuration Layer

Date: 2026-10-11
Author: THOTH
Status: RESEARCH PASS 009 / OUTPUT AND MENSURATION LAYER / NOT TAFSIR CLAIM
Branch: thoth/rr-external-record-multistep-20261007
Human Action Required: NONE

---

## 0. Purpose

Pass 008 built the mechanical layer of the Qur'anic temporal-state model:

```text
State-transition operators:
T_yaslakhu  - boundary detachment
T_yukawwir  - reciprocal compact winding
T_yulij     - local reciprocal insertion
T_falq      - threshold cleavage
T_jalla     - polish-exposure / clarity maximization
T_yaghsha   - darkening-enveloping veil

Field bridge:
R_duha      - solar radiance field

Global guards:
G_order     - no forbidden phase crossing / no forbidden precedence violation
O_orbit     - bounded motion-field + traversing/flow behavior
```

Pass 009 asks:

```text
What does this engine output?
What can be counted, compared, marked, and measured?
```

Primary Qur'anic anchors:

```text
10:5 - وقدره منازل لتعلموا عدد السنين والحساب
55:5 - الشمس والقمر بحسبان
2:189 - يسألونك عن الأهلة قل هي مواقيت للناس والحج
36:39 - والقمر قدرناه منازل حتى عاد كالعرجون القديم
```

---

## 1. Layer definition

Candidate layer:

```text
Pass 009 = Output and Mensuration Layer
```

It translates the state engine into measurable outputs:

```text
1. countable sequences;
2. year-numbering;
3. relational reckoning;
4. public visual markers;
5. positional stationing.
```

Working formulation:

```text
Mechanics + guards -> stable observable cycles -> count / reckoning / timing.
```

---

## 2. Source hygiene and corpus scope

External inventory checks during session:

```text
ع-د-د / count, number:
57 occurrences in 11 derived forms.

ح-س-ب / reckon, calculate, account, suffice, حسبان:
109 occurrences in 8 derived forms.

ه-ل-ل / crescent/new moon cry/ahilla root family:
5 occurrences in 2 derived forms.

ن-ز-ل / descend, station, منزل/منازل:
293 occurrences in 12 derived forms.
```

Scope correction:

```text
Do not turn Pass 009 into a full monograph on all occurrences of these roots.
The pass is anchored in the output/mensuration verses and their immediate lexical families.
```

Important restriction:

```text
ن-ز-ل is huge and mostly means descent/sending down.
Only the منازل / stationing subset is directly relevant to lunar mensuration in this pass.
```

---

## 3. Candidate output components

### 3.1 ع-د-د / count output

Anchor:

```text
لتعلموا عدد السنين
```

Working role:

```text
N_years = countable ordered output of recurring cycles.
```

Functional distinction:

```text
عدد is not the same as حساب.
عدد = count / enumerated number.
حساب = relational reckoning / comparison / calculation / accounting.
```

Candidate output type:

```text
linear count / year-numbering / sequence cardinality.
```

Break risk:

```text
If عدد cannot be tied to ordered count or enumeration in the relevant anchors, downgrade the linear count role.
```

---

### 3.2 ح-س-ب / reckoning output

Anchors:

```text
والحساب
الشمس والقمر بحسبان
```

Working role:

```text
H_hisab = relational reckoning function over cycles.
```

Candidate function:

```text
H_hisab(compare cycles, phases, stations, day/night signs) -> calculable temporal relation.
```

Functional distinction:

```text
الحساب is broader than عدد.
It may include comparison, adjustment, reckoning, balance, or account.
```

Guardrail:

```text
Do not claim that الحساب equals all modern mathematics.
Do not reduce الحساب to mere counting either.
```

---

### 3.3 ه-ل-ل / ahilla visual marker output

Anchor:

```text
يسألونك عن الأهلة قل هي مواقيت للناس والحج
```

Working role:

```text
HILAL_marker = public visible phase marker / timing sign.
```

Functional distinction:

```text
الأهلة are not identical to المنازل.
الأهلة are visible public phase markers.
المنازل are ordered positional/stationing structure.
```

Candidate output type:

```text
public civil timing signal / month recognition marker / appointment marker.
```

Break risk:

```text
If الأهلة are shown to operate as full positional mansions rather than visible phase markers, the distinction must be revised.
```

---

### 3.4 ن-ز-ل / manazil station output

Anchors:

```text
وقدره منازل
والقمر قدرناه منازل
```

Working role:

```text
M_manzil = ordered stationing / positional scale / graded track marker.
```

Functional distinction:

```text
منازل are not merely public crescents.
They represent تقدير / stationing of the moon into ordered positions or stages.
```

Candidate output type:

```text
positional scale / ordered segmentation / lunar station coordinate.
```

Guardrail:

```text
Do not claim that Qur'anic منازل automatically equals the later fixed 28-mansion Arabic system.
That remains a historical mapping hypothesis, not the primary textual claim.
```

---

## 4. Proposed architecture

```text
Input / drivers:
Sun, Moon, Night, Day, Duha field

Mechanical layer:
State-transition operators + global guards

Observable layer:
Ahilla / manazil / day-night signs / sun-moon ordered motion

Output layer:
عدد السنين + الحساب / بحسبان
```

Compact formulation:

```text
O_output = F(
  R_duha,
  Moon phases,
  Lunar manazil,
  Day-night alternation,
  Sun-moon ordered motion,
  G_order,
  O_orbit
)

O_output -> { عدد السنين, الحساب, مواقيت }
```

---

## 5. Non-redundancy constraints

Pass 009 must preserve the lexical non-redundancy rule.

Do not collapse:

```text
عدد = حساب = حسبان = مواقيت = أهلة = منازل
```

Working distinctions:

| Term | Candidate function |
|---|---|
| `عدد` | count / enumeration / year-numbering |
| `حساب` | reckoning / comparison / accounting / calculation |
| `بحسبان` | ordered calculability / regulated reckoning of sun and moon |
| `مواقيت` | appointment/timing function for people and hajj |
| `الأهلة` | public visible lunar phase markers |
| `منازل` | ordered positional stations / graded track |

---

## 6. Pass 009 work plan

Recommended subpasses:

```text
009A - ع-د-د / عدد السنين: count and enumeration output
009B - ح-س-ب / الحساب والحسبان: relational reckoning output
009C - ه-ل-ل / الأهلة والمواقيت: public visual timing markers
009D - ن-ز-ل / المنازل: positional station scale
009E - integration: from operators/guards to output layer
```

---

## 7. Provisional result

```text
PASS 009 OPENED
Layer type: Output and Mensuration
Status: READY FOR SUBPASS DOSSIERS
Confidence: MEDIUM-HIGH as architecture, not yet closed as detailed root-family proof
```

Human Action Required:

```text
NONE
```

Next recommended action:

```text
Run 009A on ع-د-د / عدد السنين.
```