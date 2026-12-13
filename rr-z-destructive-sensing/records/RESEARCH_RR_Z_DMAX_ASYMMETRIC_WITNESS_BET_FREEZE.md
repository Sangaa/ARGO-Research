# THOTH - RR-Z D_MAX ASYMMETRIC WITNESS BET FREEZE

Date: 2026-10-08
Status: PRE-RUN BET FREEZE / ASYMMETRIC WITNESS
Branch: thoth/rr-external-record-multistep-20261007
Related P(t) report: RESEARCH_RR_Z_SYMMETRY_INTERPOLATION_FIRST_RUN.md
Review input: CLAUDE review, relayed by Essam
Human Action Required: NONE

---

## 0. Purpose

The previous D_max conjecture was frozen for the original symmetric witness.

It included:

```text
known symmetric lower bound >= 0.96
coarse bet: D_max_like < 10.0
sharper symmetric bin: 1.0 <= D_max_like < 3.0
```

But the known lower bound `>= 0.96` came from symmetric-witness plateau behavior:

```text
A0 = 0.48
A1 = 0.48
```

That plateau is plausibly produced by symmetry ties.

Therefore it must not be silently transferred to an asymmetric witness.

This file freezes a separate asymmetric-witness D_max bet before any H>=3 or D_max execution.

---

## 1. Selected asymmetric witness

The second witness for H>=3 and D_max work should be:

```text
P(t=1), BOTH arm
```

Meaning:

```text
P_LOW   = LOW_ASYM
P_CLAMP = CLAMP_ASYM
prior   = uniform unless separately varied
```

Reason:

```text
- It passes pattern-validity gates.
- It has an observable beta shift.
- It represents the endpoint of the selected asymmetric direction.
- It avoids using the symmetric plateau as the only D_max reference.
```

---

## 2. Separate bet, not inherited from symmetric witness

Do not score the asymmetric witness against the symmetric lower-bound claim:

```text
known lower bound >= 0.96
```

That lower bound is symmetric-specific.

For the asymmetric witness, THOTH freezes a separate pre-run bet:

```text
D_max_like_asym(beta=1, t=1 BOTH) is finite.
0.5 <= D_max_like_asym(beta=1, t=1 BOTH) < 2.0.
```

This is deliberately distinct from the symmetric sharper bin:

```text
1.0 <= D_max_like_sym(beta=1) < 3.0
```

---

## 3. Why this asymmetric range

This is not measured yet.

The range is a pre-run wager based on the following reasoning:

```text
- At t=1, LOW already has positive continuation value.
- The beta threshold shift is substantial, so the simple symmetric speed advantage should shrink.
- The asymmetric witness still has a visible H2 CLAMP region, so a nontrivial speed advantage remains.
```

Therefore THOTH expects the asymmetric speed-advantage ceiling to be:

```text
finite
smaller than the symmetric ceiling
but still above a trivial near-zero value
```

Frozen coarse numeric form:

```text
0.5 <= D_max_like_asym < 2.0
```

---

## 4. Falsification conditions

The asymmetric bet fails if:

```text
- D_max_like_asym appears to diverge or grow roughly linearly with horizon.
- D_max_like_asym is finite but < 0.5.
- D_max_like_asym is finite but >= 2.0.
- The H>=3 harness shows that fixed-policy D_max_like is not a useful diagnostic for the asymmetric witness because delayed CLAMP dominates in a way that invalidates the comparison.
```

If delayed CLAMP dominates, this is not a failure of Bellman.

It means the fixed-policy speed-advantage benchmark is incomplete for that witness and must be reported as such.

---

## 5. Side-by-side requirement

The next D_max/H>=3 work must report at least two witnesses side by side:

```text
1. SYM: original symmetric witness
2. ASYM_T1_BOTH: selected asymmetric witness
```

Do not collapse them into a single D_max result.

Report separately:

```text
- D_max_like_sym
- D_max_like_asym_t1_both
- optimal-policy behavior
- delayed-CLAMP patterns, if any
- whether D_LOW=0 versus D_LOW>0 changes policy ordering
```

---

## 6. Claim level

Accepted before running:

```text
The asymmetric witness is selected.
The asymmetric D_max bet is separate from the symmetric bet.
```

Not claimed:

```text
- no measured asymmetric D_max yet
- no measured H>=3 result yet
- no claim that [0.5, 2.0) is correct before execution
- no transfer of symmetric lower-bound plateau to asymmetric witness
```

Human Action Required: NONE
