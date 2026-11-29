# THOTH - Lunar Calendar / Manazil Quran-Observation-Civilization Grid

Date: 2026-10-11
Author: THOTH
Status: RESEARCH PASS 003 / STRUCTURED GRID / NOT FINAL CLAIM
Branch: thoth/rr-external-record-multistep-20261007
Human Action Required: NONE

---

## 0. Purpose

Continue the lunar calendar / manazil research line after the sleep handoff.

This pass builds the requested grid:

```text
Qur'anic term | Observational mechanism | Ancient usage | Modern numeric mapping | Confidence / status
```

Method constraints:

```text
QURAN FIRST
NUMBERS SECOND
HISTORICAL SYSTEMS THIRD
NO NASA/JPL BASELINE FOR THIS LINE
NO MIRACLE-NUMBER AUTHORITY
NO FATWA
```

---

## 1. Core working distinction

Do not collapse the Qur'anic lunar-time terms into one flat meaning.

Working distinction:

```text
Ahilla / الأهلة:
visible phase markers used publicly as mawāqīt.

Manāzil / المنازل:
ordered lunar stations/positions, likely tied to calculation by repeated positional motion.

Ḥisāb / الحساب:
not merely calendar naming; a broader reckoning that may emerge from comparing non-identical cycles.
```

Current thesis, still open:

```text
Ahilla track socially visible phase time.
Manazil track ordered positional motion.
Hisab emerges when phase, position, and year/season cycles are compared.
```

---

## 2. Structured grid

| Qur'anic term / anchor | Observational mechanism | Ancient usage bucket | Modern numeric mapping | Confidence / status |
|---|---|---|---|---|
| `الأهلة` / Baqarah 2:189 | Visible changing lunar phases, especially crescent visibility | Public month timing, appointments, pilgrimage timing, civil coordination | Synodic month ≈ 29.530589 days; visible crescent is observational/civil and may differ from conjunction | HIGH for phase/public timing; do not reduce all lunar science to it |
| `مواقيت` / Baqarah 2:189 | Shared visible markers become social time appointments | Hajj, fairs, social obligations, travel coordination | Repeating visible lunar phase cycle; month alternates 29/30 days in practical calendars | HIGH as public/social function |
| `القمر` | Phase + altitude + position against background stars | Navigation, night-time awareness, month tracking, route memory | Synodic cycle for phases; sidereal cycle for star-relative motion | HIGH that both layers exist observationally |
| `منازل` / Yunus 10:5; Ya-Sin 36:39 | Ordered stations/positions of the Moon; also visible late-cycle morphology in 36:39 | Arabian 28 manazil; Indian 27/28 nakshatra; Chinese 28 xiu; practical night-sky mapping | Sidereal month ≈ 27.321662 days; 27-grid = 13°20′; 28-grid ≈ 12°51′26″ | MEDIUM-HIGH for positional frame; exact Qur'anic identification with later lists remains OPEN |
| `عدد السنين` / Yunus 10:5 | Counting repeated cycles into years | Lunisolar correction, seasonal reckoning, anwa' calendars, civil years | 12 synodic months ≈ 354.367 days; solar year gap ≈ 10.875 days | MEDIUM; mechanism likely cycle comparison, exact Qur'anic scope OPEN |
| `الحساب` / Yunus 10:5; Rahman 55:5 | Difference, remainder, ratio, correction, prediction between cycles | Intercalation, anwa', astronomical tables, calendar rules | Solar-lunar mismatch; 19y/235m relation; 27/28/29.5 cycle comparisons | OPEN but STRONG as broader reckoning category |
| `بحسبان` / Rahman 55:5 | Sun and Moon as ordered/reckonable celestial bodies | Formal astronomy, calendars, seasonal agriculture/navigation | Periodic motions can be modeled arithmetically | HIGH for order/reckoning; LOW for specifying any one calendar rule |

---

## 3. Numerical implications

### 3.1 Phase cycle / ahilla layer

```text
Mean synodic lunar month ≈ 29.530589 days
```

This layer supports:

```text
- public month recognition;
- crescent-based timing;
- social coordination;
- civil religious appointments.
```

But it does not by itself solve:

```text
- seasonal year alignment;
- star-position tracking;
- long-term solar-lunar drift.
```

---

### 3.2 Positional mansion layer

```text
Mean sidereal lunar month ≈ 27.321662 days
```

If 27-grid:

```text
360° / 27 = 13°20′
27.321662 / 27 ≈ 1.011913 days per station
```

If 28-grid:

```text
360° / 28 ≈ 12°51′26″
27.321662 / 28 ≈ 0.975774 days per station
```

Meaning:

```text
A mansion grid is close to night-by-night Moon tracking, but not identical to one civil day per mansion.
```

Research consequence:

```text
The manazil layer naturally generates حساب because the Moon's visible phase cycle and its star-position cycle do not have the same length.
```

---

### 3.3 Solar-year correction layer

```text
12 synodic months ≈ 354.367 days
Tropical year ≈ 365.2422 days
Gap ≈ 10.875 days/year
```

Meaning:

```text
A pure lunar year drifts through seasons.
A seasonal/lunisolar system must correct by rule, observation, or intercalation.
```

Babylonian-style relation:

```text
19 solar years ≈ 235 synodic months
235 = 19 × 12 + 7
```

Meaning:

```text
Seven extra months in nineteen years is a correction strategy for lunar-solar mismatch.
```

---

## 4. Civilizational comparison

### 4.1 Arabian manazil / anwa'

Observed pattern:

```text
- 28 named lunar mansions;
- later practical anwa' traditions divide the solar year into 27 periods of 13 days plus one period of 14 days;
- tied to rain, cold/heat, pasture, travel, and Bedouin life;
- works as practical meteorological/seasonal reckoning, not only abstract astronomy.
```

Key caution:

```text
Arabian anwa' usage is not identical to Qur'anic intent, but it is a strong historical witness for practical sky computation.
```

### 4.2 Indian nakshatra

Observed pattern:

```text
- 27 or 28 lunar stations;
- standard 27-grid gives 13°20′ per nakshatra;
- tied to Moon's sidereal motion;
- supports calendrical/ritual timing and sky-position reckoning.
```

Research value:

```text
Shows that lunar mansions can be treated as angular sky sectors, not just named nights.
```

### 4.3 Chinese xiu

Observed pattern:

```text
- 28 lunar lodges;
- used as a sky-sector and lunar-position framework;
- confirms that a 28-lodge model can function as celestial mapping.
```

Research value:

```text
Shows cross-civilizational recurrence of 28-fold sky division tied to Moon/star tracking.
```

### 4.4 Babylonian lunisolar calendar

Observed pattern:

```text
- months based on lunar phases;
- solar seasons require correction;
- intercalary months used;
- 19-year / 235-month relation became systematic;
- seven intercalations in nineteen years was a major correction pattern.
```

Research value:

```text
Babylon is the clearest example that calendar حساب grows from mismatch between lunar months and solar years.
```

---

## 5. Working model

The current model has three layers:

```text
Layer A - Ahilla / phase layer:
Visible lunar phases create public/social time.

Layer B - Manazil / position layer:
Moon's ordered stations create positional tracking and star-relative reckoning.

Layer C - Hisab / correction layer:
Mismatch between phase, position, and solar-year cycles creates arithmetic: difference, remainder, ratio, correction, prediction.
```

This model keeps the Qur'anic terms distinct while allowing them to interact.

---

## 6. Current risks and guardrails

Do not claim yet:

```text
- that Qur'anic manazil are exactly the later 28 Arabic manazil list;
- that ahilla and manazil mean the same thing;
- that hisab is only calendar arithmetic;
- that hisab is full modern mathematics in all senses;
- that all ancient mansion systems come from one source;
- that miracle-number literature is authoritative;
- that modern institutions are automatically authoritative.
```

Allowed claim:

```text
The Qur'anic wording supports investigating lunar time as layered: public phases, ordered positions, and broader reckoning.
```

---

## 7. Next recommended pass

Build a lexical and occurrence grid from the Qur'an itself:

```text
Term | Occurrences | Local context | Function | Relation to lunar-time model
```

Terms:

```text
هلال / أهلة
قمر
منازل
عدد
سنين
حساب
بحسبان
مواقيت
شهر
```

Then compare only after the Qur'anic grid is stable.

---

## 8. Closing state

```text
OWNER: THOTH
STATUS: PASS 003 COMPLETE
NEXT ACTION: Qur'anic lexical occurrence grid
HUMAN ACTION REQUIRED: NONE
```