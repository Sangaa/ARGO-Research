# THOTH - Lunar Mansions Ancient Usage and Modern Mapping

Date: 2026-10-10
Author: THOTH
Status: COMPARATIVE FIRST PASS / NUMBERS FIRST / NOT CLAIM
Branch: thoth/rr-external-record-multistep-20261007
Related:
- `THOTH_LUNAR_MANSIONS_NUMERIC_FIRST_PASS_2026-10-10.md @ d0d38b6e`
- `THOTH_ZERO_LINE_YUNUS_10_5_CALCULATION_SCOPE_CORRECTION_2026-10-10.md @ 34ed4d91`
Human Action Required: NONE

---

## 0. User instruction

Essam requested that after reaching lunar mansions and lunar calendar numbers, THOTH should compare:

```text
- how ancient civilizations handled those numbers;
- how they used them;
- how those uses relate to modern numerical astronomy/calendar numbers.
```

This note is a first comparison scaffold, not a final history.

---

## 1. Core modern number set

Working values:

```text
Sidereal lunar month      = 27.321662 days
Synodic lunar month       = 29.530589 days
Tropical solar year       ~= 365.2422 days
```

Derived values:

```text
12 synodic months = 354.367068 days
Solar year - 12 synodic months ~= 10.875132 days
13 synodic months = 383.897657 days
13 synodic months - solar year ~= 18.655457 days
```

Metonic/lunisolar relation:

```text
19 tropical years ~= 6939.6018 days
235 synodic months ~= 6939.6884 days
Difference ~= 0.0866 days ~= 2 h 04 m
235 = 19*12 + 7
```

Meaning:

```text
A lunar calendar needs correction if it wants to remain seasonal.
Seven added lunar months in nineteen years is an efficient ancient solution.
```

---

## 2. Mansion grids as number systems

### 2.1 Equal 28-grid

```text
360 / 28 = 12.857142857 degrees
          ~= 12 deg 51 min 26 sec

27.321662 / 28 = 0.97577364 day
                ~= 23 h 25 m 07 s
```

Meaning:

```text
A 28-mansion grid is close to a night-by-night lunar star-position grid, but not exactly one civil day per mansion.
```

### 2.2 Equal 27-grid

```text
360 / 27 = 13.333333333 degrees
          = 13 deg 20 min

27.321662 / 27 = 1.0119134 day
```

Meaning:

```text
A 27-grid maps neatly to 13 deg 20 min segments and is common in later Indian nakshatra practice.
```

### 2.3 Solar-seasonal 28-grid

```text
365 / 28 ~= 13.0357 days
365.2422 / 28 ~= 13.0444 days
27*13 + 14 = 365
```

Meaning:

```text
A 28-mansion system can also be repurposed as a solar-seasonal year marker by assigning about 13 days per mansion, with correction.
```

This is not the same as the lunar sidereal mansion duration.

---

## 3. Ancient usage buckets

### 3.1 Arabian / manazil al-qamar / anwa'

Observed usage bucket:

```text
- 28 named lunar mansions;
- Moon described as moving through nightly stations;
- 1 or 2 nights of invisibility depending on 29/30 day month;
- Sun associated with each mansion for roughly 13 days in some later explanatory traditions;
- mansions tied to seasonal/weather reckoning in anwa' traditions.
```

Important distinction:

```text
The moon-mansion use and the solar-seasonal use may share the same mansion list but serve different computational functions.
```

Research value:

```text
This is a strong candidate for explaining how المنازل can relate both to عدد السنين and الحساب.
```

Guardrail:

```text
Do not equate later 28-mansion manuals with the exact Qur'anic meaning without proof.
```

---

### 3.2 Chinese xiu / twenty-eight lunar lodges

Observed usage bucket:

```text
- 28 lunar lodges are a core Chinese celestial framework;
- used to locate celestial areas and times;
- later integrated into broader cosmological, ritual, and symbolic systems;
- useful as sky-sector mapping, not merely calendar month counting.
```

Research value:

```text
Chinese usage shows that a 28-lodge system can be a sky-coordinate/celestial-area system as well as a time system.
```

---

### 3.3 Indian nakshatra

Observed usage bucket:

```text
- nakshatra systems appear as 27 or 28 lunar stations;
- later standard equal division often 27 segments of 13 deg 20 min;
- tied to the Moon's motion among stars;
- used in calendrical, ritual, and astrological timing.
```

Research value:

```text
The 27/28 duality is important: ancient mansion systems may not be one fixed universal grid.
```

---

### 3.4 Babylonian lunisolar calendar and star calendars

Observed usage bucket:

```text
- lunar months from new moon to new moon;
- 12 lunar months are about 11 days short of the solar year;
- intercalary months used to keep months aligned with seasons;
- a 19-year / 235-month cycle with 7 intercalary months became systematic;
- star calendars such as MUL.APIN tracked stellar risings and seasonal markers.
```

Research value:

```text
Babylonian practice shows the الحساب problem clearly: lunar month and solar year do not divide evenly, so calendar-makers need correction rules.
```

---

### 3.5 Greek / Hebrew / later computus routes

Observed usage bucket:

```text
- Metonic 19-year relation enters Greek calendar science;
- Hebrew calendar uses a 19-year cycle with 7 leap months;
- Christian computus later uses lunar-solar arithmetic for Easter calculations;
- mechanical and tabular computation appears in advanced artifacts and algorithms.
```

Research value:

```text
The same lunar-solar mismatch becomes formal calendar arithmetic in later systems.
```

---

## 4. Relation to modern numbers

Modern astronomy does not erase ancient calculation. It gives sharper values for the same mismatch:

```text
Ancient observed issue:
12 lunar months do not equal one solar year.

Modern expression:
12*29.530589 = 354.367068
365.2422 - 354.367068 = 10.875132 days
```

```text
Ancient correction:
add intercalary months.

Modern expression:
235 synodic months ~= 19 tropical years
235 = 19*12 + 7
```

```text
Ancient mansion observation:
Moon moves through star stations.

Modern expression:
sidereal month ~= 27.321662 days
28 equal stations ~= 0.97577 day per station
27 equal stations ~= 1.01191 day per station
```

---

## 5. Provisional synthesis

Current best bounded formulation:

```text
منازل القمر may teach الحساب by forcing comparison among multiple non-identical cycles:

1. lunar sidereal motion among stars;
2. lunar synodic phases / visible months;
3. solar seasonal year;
4. mansion/star seasonal markers;
5. correction systems such as intercalation.
```

This makes `الحساب` broader than simply counting years, but still anchored in observable celestial structure.

---

## 6. Numerical miracle / i'jaz sources policy

Numeric-miracle and scientific-i'jaz writings are allowed into the evidence stream only as claim sources, not authorities.

Protocol:

```text
- extract the exact claimed number;
- identify the counting method;
- test whether the count is selective;
- test whether the claim survives alternate readings;
- compare with known astronomical numbers;
- record PASS / FAIL / UNDETERMINED.
```

No claim is accepted because it is emotionally attractive.
No claim is rejected because it came from i'jaz literature.

---

## 7. Next comparison table to build

Columns:

```text
Civilization/tradition
Mansion/month/year number used
Observed celestial object
Practical function
Correction method
Modern equivalent number
Confidence
Source seed
```

Initial rows:

```text
Arabian manazil/anwa' | 28; ~13 days solar use | Moon/Sun/stars | seasons, weather, reckoning | 1-2 invisible nights; seasonal mapping | sidereal/synodic/year mismatch | medium
Chinese xiu | 28 | sky sectors/stars/Moon | celestial mapping, time markers | historical standardization | 28-sector sky grid | medium
Indian nakshatra | 27/28; 13 deg 20 min for 27-grid | Moon among stars | ritual/calendar/astrology | variable system | 27-grid near sidereal month | medium
Babylonian lunisolar | 12/13 months; 19y/235m | Moon/Sun/stars | seasonal calendar | 7 leap months / 19 years | Metonic relation | high
Greek/Hebrew/computus | 19y/235m | Moon/Sun | festival/date calculation | cycle/table | Metonic relation | high
```

---

## 8. Current routing

```text
OWNER: THOTH
STATUS: COMPARATIVE FIRST PASS
NEXT ACTION: build fuller source-backed table and test specific i'jaz claims separately
HUMAN ACTION REQUIRED: NONE
```
