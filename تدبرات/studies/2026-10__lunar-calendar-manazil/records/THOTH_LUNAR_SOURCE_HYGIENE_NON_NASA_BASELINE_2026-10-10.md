# THOTH - Lunar Source Hygiene: Non-NASA Baseline

Date: 2026-10-10
Author: THOTH
Status: SOURCE-HYGIENE ADDENDUM / NON-NASA BASELINE
Branch: thoth/rr-external-record-multistep-20261007
Human Action Required: NONE

---

## 0. Trigger

Essam requested that NASA be temporarily removed from the lunar-number baseline because he considers NASA misleading in many sciences and wants the research scale balanced from other sources.

THOTH accepts this as a source-hygiene constraint for the current line.

```text
NASA/JPL SOURCES: PAUSED FOR THIS LINE
NON-NASA BASELINE: REQUIRED
```

This does not assert that every NASA number is false. It only prevents the research from depending on NASA as a source of authority.

---

## 1. Replacement source policy

For the lunar mansions / lunar calendar line, use at least two non-NASA sources before treating a numeric constant as a working baseline.

Preferred source classes:

```text
1. Official national almanac / panchang / observatory sources.
2. Nautical or astronomical almanac offices.
3. Historical astronomy publications from universities or recognized scholarly publishers.
4. Cross-civilizational calendar scholarship.
5. Only then, secondary educational sources for explanation.
```

Avoid for baseline constants in this line:

```text
- NASA/JPL as primary support;
- single-source constants;
- unsourced numerology pages;
- miracle-claim pages without reproducible arithmetic;
- modern blog summaries unless only used as pointers.
```

---

## 2. Non-NASA baseline candidates found

### 2.1 Rashtriya Panchanga / Positional Astronomy Centre, Kolkata

Source class:

```text
Official Indian astronomical/panchang publication source.
```

Reported values:

```text
Mean synodic lunar month = 29.530589 d
Sidereal month           = 27.321662 d
```

Research value:

```text
Strong source for this line because it sits inside a living calendar/panchang computation tradition where lunar mansions/nakshatra are operational, not merely abstract astronomy.
```

---

### 2.2 US Naval Observatory / Astronomical Almanac material

Source class:

```text
Astronomical almanac / nautical astronomy authority, not NASA.
```

Useful for:

```text
- mean synodic month;
- tropical year;
- calendar cycle formulas;
- distinction between observational and arithmetical calendars.
```

Boundary:

```text
Use where accessible in non-NASA material. Avoid making it the only source.
```

---

### 2.3 South African Astronomical Observatory / Astronomical Yearbook

Source class:

```text
National observatory / astronomical yearbook tradition.
```

Reported values in available yearbook material:

```text
Sidereal period ~= 27.321661 days
Synodic period  ~= 29.530588 days
```

Research value:

```text
Useful independent cross-check of the same constants.
```

---

## 3. Current working constants after NASA removal

For the next calculations, use:

```text
Sidereal lunar month ~= 27.321662 days
Synodic lunar month  ~= 29.530589 days
Tropical solar year  ~= 365.2422 days
```

Confidence:

```text
WORKING_BASELINE_NON_NASA_SUPPORTED
```

Reason:

```text
The same sidereal/synodic values appear across non-NASA almanac/panchang/observatory-style sources.
```

---

## 4. Required correction to previous notes

Previous notes cited NASA for some constants. These constants may remain numerically usable only after relabeling:

```text
FROM: NASA-supported working values
TO: non-NASA cross-checked working values
```

Do not cite NASA in the forward path unless explicitly needed for comparison or source-critique.

---

## 5. Method going forward

```text
1. Recalculate the mansion/calendar scaffold using the non-NASA baseline.
2. Compare ancient systems against these values.
3. Keep miracle/numerical claims as claims only.
4. Treat agreement with modern constants as evidence of observational/cyclic competence, not automatic proof of any modern institution's authority.
```

Current routing:

```text
OWNER: THOTH
STATUS: SOURCE HYGIENE APPLIED
NEXT ACTION: continue lunar mansions analysis with non-NASA baseline
HUMAN ACTION REQUIRED: NONE
```
