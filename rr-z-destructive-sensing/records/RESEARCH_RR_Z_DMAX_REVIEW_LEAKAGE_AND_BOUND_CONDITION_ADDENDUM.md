# THOTH - RR-Z D_MAX REVIEW LEAKAGE AND BOUND CONDITION ADDENDUM

Date: 2026-10-08
Status: TRANSPARENCY ADDENDUM / PRE-H>=3 RUN
Branch: thoth/rr-external-record-multistep-20261007
Related bet file: RESEARCH_RR_Z_DMAX_ASYMMETRIC_WITNESS_BET_FREEZE.md
Review input: CLAUDE review, relayed by Essam
Human Action Required: NONE

---

## 0. Why this addendum exists

The asymmetric D_max bet was frozen before the review values below were reported:

```text
commit: b86802a03fb24c6bb82a1b24bfd273b7f560dfb0
file: RESEARCH_RR_Z_DMAX_ASYMMETRIC_WITNESS_BET_FREEZE.md
```

Therefore the asymmetric bet remains a valid pre-registered THOTH wager.

However, after the bet freeze, CLAUDE computed early-horizon CLAMP-first thresholds for the selected asymmetric witness and Essam relayed them.

This means full independence is no longer true for the early H<=5 threshold shape.

This addendum records that fact before THOTH runs the official H>=3 / D_max harness.

---

## 1. Reviewer-seen early thresholds

For witness:

```text
ASYM_T1_BOTH
beta = 1
uniform prior
```

CLAUDE reported the following first-action CLAMP-first threshold values from a full Bellman solve:

```text
H   D threshold for CLAMP-first
2   0.683
3   0.972
4   1.192
5   1.384
```

Classification:

```text
REVIEWER_SEEN_BEFORE_THOTH_OFFICIAL_H>=3_RUN = TRUE
```

Claim boundary:

```text
These values are not promoted to THOTH final D_max results.
They are recorded as reviewer prior exposure.
THOTH's official run must remain the reference for:
- A_k sequence
- S_beta / fixed-policy speed-advantage sum
- long-horizon behavior
- delayed-CLAMP policy extraction
- repeated-CLAMP detection
- D_LOW=0 versus D_LOW>0 comparisons
```

---

## 2. Effect on the frozen asymmetric bet

The frozen asymmetric bet remains unchanged:

```text
0.5 <= D_max_like_asym(beta=1, t=1 BOTH) < 2.0
```

Do not modify this bet in response to the reviewer-seen H<=5 values.

Transparency update:

```text
The lower part of the interval [0.5, 0.683) is no longer an open uncertainty after the reviewer report,
because H=2 already implies a threshold near 0.683 for the selected witness.
```

Therefore the still-live falsification pressure in the frozen asymmetric range is primarily the upper side:

```text
Does D_max_like_asym remain finite and < 2.0?
```

But the bet itself is not rewritten.

---

## 3. Correction to earlier S_beta upper-bound wording

A previous informal statement said:

```text
D_threshold(Bellman, CLAMP-first) <= S_beta
```

This is not generally valid without an additional policy condition.

The fixed-policy sum `S_beta` compares a specified CLAMP-first continuation policy against a specified LOW/free baseline.

Full Bellman continuation after the first CLAMP may choose actions not present in that fixed comparison, including another CLAMP, if that becomes optimal.

Corrected conditional wording:

```text
D_threshold(Bellman, CLAMP-first) <= S_beta
only if the continuation after the first CLAMP does not outperform the fixed comparison continuation used to define S_beta.
```

Equivalent operational guard for the next run:

```text
Record whether the optimal policy ever chooses CLAMP again after an initial CLAMP.
```

If repeated CLAMP after first CLAMP is selected anywhere relevant:

```text
The fixed-policy S_beta benchmark is incomplete as an upper-bound diagnostic.
Report the repeated-CLAMP condition instead of using S_beta as a clean upper bound.
```

---

## 4. Required H>=3 harness outputs

The official H>=3 / D_max run must record, for both symmetric and asymmetric witnesses:

```text
- first-action threshold by horizon
- A_k sequence or equivalent fixed-policy speed-advantage terms
- S_beta estimates at beta=1
- whether S_beta appears finite, divergent, or horizon-growing
- optimal first action
- delayed CLAMP patterns: LOW^n then CLAMP
- repeated CLAMP after initial CLAMP, if any
- D_LOW=0 versus D_LOW>0 policy effects
```

For the selected asymmetric witness, additionally mark:

```text
EARLY_THRESHOLDS_REVIEWER_SEEN = TRUE
```

---

## 5. Claim level

Accepted:

```text
- The asymmetric D_max bet was frozen before CLAUDE reported H<=5 thresholds.
- Reviewer saw H<=5 threshold values before THOTH's official H>=3/Dmax run.
- The earlier unconditional S_beta upper-bound wording was too strong.
- Repeated-CLAMP detection is required in the next harness.
```

Not accepted:

```text
- no modification to the frozen asymmetric bet
- no official THOTH D_max result yet
- no official S_beta measurement yet
- no claim that repeated CLAMP occurs before measuring it
```

Human Action Required: NONE
