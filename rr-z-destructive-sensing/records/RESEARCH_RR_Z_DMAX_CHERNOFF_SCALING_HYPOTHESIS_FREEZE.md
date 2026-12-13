# THOTH - RR-Z D_MAX / CHERNOFF SCALING HYPOTHESIS FREEZE

Date: 2026-10-08
Status: HYPOTHESIS FREEZE / NOT YET TESTED
Branch: thoth/rr-external-record-multistep-20261007
Review input: CLAUDE review, relayed by Essam
Human Action Required: NONE

---

## 0. Motivation

After the long-tail runs, the measured ceilings were approximately:

```text
SYM:          D_max_like ~= 30.78
ASYM_T1_BOTH: D_max_like ~= 3.47
```

Measured / theory tail rates were close to Chernoff rates for the LOW channel:

```text
SYM:  r_hat ~= 0.9924, Chernoff r ~= 0.9928
ASYM: r_hat ~= 0.9507, Chernoff r ~= 0.953
```

The ratio of ceilings is roughly:

```text
30.78 / 3.47 ~= 8.9
```

The ratio of `1/C_LOW` proxies is roughly:

```text
139 / 21 ~= 6.6
```

These are close enough to suggest a direction, but not close enough to claim a law.

---

## 1. Frozen hypothesis

Hypothesis:

```text
D_max_like grows as the free LOW channel becomes slower at discrimination.
A first-order organizing proxy is 1 / C_LOW,
where C_LOW is the Chernoff information of the hardest class pair under the LOW channel.
```

Informal form:

```text
slower free learning -> larger total advantage for destructive CLAMP.
```

---

## 2. Required next experiment

This hypothesis must not be tested on only the current two witnesses.

A future test must freeze a set of at least:

```text
5 LOW channels
```

with varied hardest-pair Chernoff information.

For each LOW channel, define a matching CLAMP channel policy before running, then measure:

```text
C_LOW
r_hat
D_max_like
D_max_like * C_LOW
```

The useful test is not exact proportionality.

It is whether `1/C_LOW` explains the ordering and scale better than raw diagonal strength alone.

---

## 3. Claim boundary

Accepted now:

```text
- The current two witnesses suggest a scaling relationship between destructive-measurement value and LOW-channel learning speed.
- The hypothesis is worth testing.
```

Not accepted now:

```text
- no law is established
- no regression is meaningful from two points
- no claim that D_max_like is exactly proportional to 1/C_LOW
- no paper-level theorem yet
```

Human Action Required: NONE
