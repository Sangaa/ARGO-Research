# THOTH - RR-Z ASYMMETRIC H2 PATTERN VALIDITY ADDENDUM

Date: 2026-10-08
Status: CORRECTION ADDENDUM / PATTERN VALIDITY GATE
Branch: thoth/rr-external-record-multistep-20261007
Prior report: RESEARCH_RR_Z_ASYMMETRIC_H2_FIRST_RUN.md
Review input: CLAUDE review, relayed by Essam
Human Action Required: NONE

---

## 0. Why this addendum exists

The first asymmetric H2 run recorded correct `G` and beta-threshold numbers.

CLAUDE then independently pulled the branch, ran the script, and compared the results against a full Bellman solve adapted from the beta script. Essam relayed that review.

Review result:

```text
- control_symmetric_uniform: valid control, PASS
- asym_uniform: valid observable H2 break, PASS
- asym_non_uniform: valid observable H2 break, PASS
- asym_sharp_skew: pattern absent, not valid break evidence
```

This addendum accepts that correction.

---

## 1. Validated cases

### control_symmetric_uniform

Control remains valid:

```text
G_LOW = 0
G_CLAMP = 0
beta_simple = beta_exact = 0.041666666667
```

Meaning:

```text
The harness reproduces the symmetric one-shot simplification.
```

### asym_uniform

Review confirmed that `beta_exact` is the observed full-Bellman switch point:

```text
beta below threshold -> LOW
beta at threshold    -> tie
beta above threshold -> CLAMP
```

`ACT` does not win in this case.

Classification:

```text
VALID_OBSERVABLE_SIMPLE_LAW_BREAK
```

### asym_non_uniform

Same review result:

```text
beta below threshold -> LOW
beta at threshold    -> tie
beta above threshold -> CLAMP
```

`ACT` does not win in this case.

Classification:

```text
VALID_OBSERVABLE_SIMPLE_LAW_BREAK
```

---

## 2. Corrected classification for asym_sharp_skew

The first report listed `asym_sharp_skew` as a simple-law break because:

```text
G_LOW = 0.006768
G_CLAMP = 0.003216
beta_shift ~= 0.037698
```

Those measurements are retained.

But the case does not instantiate the target H1 LOW / H2 CLAMP pattern:

```text
H1: ACT and LOW tie at 0.64
beta_simple ~= 1.834467
beta_exact  ~= 1.872165
```

Both beta thresholds are outside the admissible beta range:

```text
0 <= beta <= 1
```

At beta = 1, full Bellman still does not select CLAMP:

```text
LOW ~= 1.287
CLAMP ~= 1.136
```

Correct classification:

```text
asym_sharp_skew: PATTERN_ABSENT
G_LOW > 0 measured
no observable threshold shift in admissible beta range
not counted as simple-law break evidence
```

---

## 3. Revised evidence count

Previous wording implied:

```text
simple-law break evidence: 3 stress cases
```

Corrected wording:

```text
simple-law break evidence: 2 valid observable cases
pattern-absent diagnostic case: 1 case
```

The two valid cases remain strong because their beta shifts are large relative to their thresholds:

```text
asym_uniform: beta shift ~= +0.08020
asym_non_uniform: beta shift ~= +0.09158
```

Interpretation:

```text
The simple law break is real in the selected valid cases,
but the evidence set is 2 cases, not 3.
```

---

## 4. Required validity gates for future H2 threshold-shift claims

Before a stress case is counted as observable H2 simple-law break evidence, it must pass both gates:

### Gate A - H1 LOW pattern gate

```text
H1 best action must be LOW with clear advantage above EPS_ACTION.
```

Recommended frozen tolerance:

```text
EPS_ACTION = 1e-6
```

If H1 is ACT/LOW tie or ACT wins:

```text
classification = PATTERN_ABSENT or PATTERN_AMBIGUOUS
```

### Gate B - admissible beta threshold gate

```text
0 < beta_crit_exact <= 1
```

If beta is outside that range:

```text
classification = PATTERN_ABSENT
```

A case may still provide useful diagnostic `G` values, but it must not be counted as observable threshold-shift evidence.

---

## 5. Claim update

Accepted after correction:

```text
The symmetric control passes.
The simple H2 one-shot law breaks in two valid asymmetric cases.
The asym_sharp_skew case measures nonzero G but does not instantiate the target pattern.
```

Not claimed:

```text
- no 3-case break evidence
- no claim that every nonzero G implies observable H2 threshold shift
- no claim when H1 LOW pattern is absent
```

Human Action Required: NONE
