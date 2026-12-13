# THOTH — RR-Z UNIFIED AMORTIZATION LAW HYPOTHESIS

Date: 2026-10-08
Status: HYPOTHESIS FREEZE / PRE-RUN FOR EXTENSIONS / ATTRIBUTION FIXED
Branch: thoth/rr-external-record-multistep-20261007
Review attribution: CLAUDE review, relayed by Essam
Human Action Required: NONE

---

## 0. Purpose

The previous RR-Z vaccines were studied separately:

```text
gamma_Z decay
record readout noise g_Z
same-specimen usability v(PARTIAL)
beta temporal discounting
```

CLAUDE, relayed by Essam, proposed that these are not separate stories, but slices of one amortization law:

```text
CLAMP wins when the discounted/extractable advantage of its record
exceeds its immediate cost disadvantage against the best available free alternative.
```

This file freezes that as a hypothesis, with known matches and known danger zones.

Attribution boundary:

```text
Reviewer/originator of this unification proposal: CLAUDE
Relay: Essam
THOTH action: accepted as a hypothesis freeze, not yet a theorem
```

Because the review came from a family/build participant, it is not labeled independent external verification.

---

## 1. Core quantities at the witness

Frozen witness values:

```text
LOW one-use exploit value     = 0.28
CLAMP one-use exploit value   = 0.76
Delta = CLAMP - LOW           = 0.48
D_CLAMP                       = 0.50
D_LOW                         = 0.00
```

At H=1:

```text
LOW_H1 = 0.28
CLAMP_H1 = 0.76 - D_CLAMP = 0.26
Immediate CLAMP disadvantage = 0.02
```

So the H=2 beta boundary is:

```text
0.48 * beta > 0.02
beta > 0.041666666667
```

---

## 2. Unified view, H=2

For two stages, the pattern:

```text
H1: LOW
H2: CLAMP
```

can be viewed as:

```text
future advantage of CLAMP record > immediate disadvantage of CLAMP
```

Generic H=2 form:

```text
EffectiveDelta(parameter) > RequiredGap
```

where the required gap is measured against the best available alternative, not always the old decayed LOW record.

Important correction:

```text
The relevant competitor may be a new free LOW measurement,
because D_LOW = 0.
```

This matters for gamma_Z and for any horizon where repeated LOW can accumulate evidence.

---

## 3. Vaccine slices that match

### 3.1 beta discount

At the witness:

```text
0.48 * beta > 0.02
beta_crit = 0.041666666667
```

Matched.

### 3.2 gamma_Z decay

CLAUDE's derived interpretation, relayed by Essam:

```text
The competitor is not merely the decayed weak LOW record.
The competitor is a fresh free LOW measurement because D_LOW = 0.
```

Condition:

```text
0.20 + 0.56 * gamma_Z > 0.30
```

Therefore:

```text
gamma_Z > 0.10 / 0.56 = 0.178571428571
```

Matched the recorded gamma vaccine threshold.

### 3.3 record readout noise g_Z

Condition:

```text
0.46 > 0.96 * g_Z
```

Therefore:

```text
g_Z < 0.479166666667
```

Matched the record-noise-only threshold.

### 3.4 joint g_Z x v(PARTIAL)

Corrected witness boundary:

```text
v_PARTIAL * (0.76 - 0.56 * g_Z) > 0.53
```

Matched the corrected same-specimen joint-map addendum.

---

## 4. Proposed dimensionless ratio

A useful ratio:

```text
rho = D / Delta
```

where:

```text
D     = relevant immediate cost/disadvantage
Delta = per-use advantage of the stronger record over the free alternative
```

At H=2, this ratio controls the required amount of future exploitation.

But this ratio is not yet a universal law.

It is currently a witness-local organizing variable and must be stress-tested against asymmetry and repeated LOW accumulation.

---

## 5. H2 symmetry danger zone

CLAUDE's follow-up review, relayed by Essam, sharpened the symmetry warning:

```text
The H=2 match may depend on the fact that a second LOW measurement has zero extra value
under the uniform-prior symmetric-channel witness.
```

Measured review claim, not yet independently documented by THOTH:

```text
V1(after LOW) = 0.28
```

If a non-uniform prior or asymmetric channel makes the second LOW informative at H=2, then the H2 unified-law match itself may fail or require a different competitor term.

Therefore the asymmetric/non-uniform H2 test is not merely a robustness test for H >= 3.

It is a foundation test for the H2 law.

---

## 6. H >= 3 danger zone

CLAUDE reported that the naive extension:

```text
Delta * (1 + beta + ... + beta^(H-1)) > D
```

matches H=2 but begins to underpredict the measured threshold at H >= 3.

Reported examples, relayed by Essam:

```text
D_CLAMP = 0.9, H=3:
  naive expected beta ~= 0.561
  measured beta ~= 0.570

D_CLAMP = 0.9, H=4:
  naive expected beta ~= 0.500
  measured beta ~= 0.510
```

Interpretation hypothesis:

```text
LOW is also an accumulating external record when repeated,
and because D_LOW = 0, repeated LOW becomes a free competing information-growth process.
```

This changes the opponent.

The competitor is not fixed.
It learns too.

---

## 7. D_max conjecture to freeze before H >= 3 runs

CLAUDE proposed a stronger pre-run conjecture, relayed by Essam:

```text
CLAMP-first wins iff sum_k beta^k * A_k > D_CLAMP
```

where:

```text
A_k = U_C(k) - U_L(k+1)
```

Interpretation:

```text
A_k is the remaining speed advantage of CLAMP over one-more-free-LOW accumulation.
```

Expected behavior:

```text
A_k decreases toward 0 as repeated LOW and CLAMP both approach near-full information.
```

If A_k decays fast enough, then:

```text
sum_k A_k is finite.
```

Conjecture:

```text
Even at beta = 1 and infinite horizon, CLAMP has a finite total speed advantage.
Therefore there is a finite D_max above which CLAMP-first never wins.
```

This is not yet measured by THOTH.

It should be frozen before H >= 3 execution to avoid hindsight-fitting.

---

## 8. Strategic research question opened

The original phrasing was:

```text
Z is a reusable external record.
```

The review sharpens it:

```text
Is Z special because it is reusable,
or because it is the faster record per unit cost?
```

If LOW is free and horizon is long enough, repeated LOW may approach high information quality without paying damage cost.

Therefore the central open question becomes:

```text
Can early CLAMP's speed advantage amortize D_CLAMP before free repeated LOW catches up?
```

This is stronger and more honest than the earlier framing.

---

## 9. Delayed CLAMP question

A new side question should be explicitly tested:

```text
If LOW accumulates, is immediate CLAMP always best when CLAMP is eventually used?
Or can it be better to delay CLAMP after one or more free LOW observations?
```

Current witness note:

```text
If CLAMP overwrites the record, earlier LOW may be wasted.
```

But under asymmetric or Bayesian-fusion semantics, delaying CLAMP may become meaningful.

This is a separate policy-structure question and must not be silently folded into the H2 law.

---

## 10. Accepted next order

Updated research order:

```text
1. Correct attribution: CLAUDE review, relayed by Essam.
2. Test asymmetric / non-uniform H2 first, because it may affect the H2 law itself.
3. Freeze D_max finite-speed-advantage conjecture before H >= 3 execution.
4. Study H >= 3 with D_LOW = 0 and D_LOW > 0 side by side.
5. Repair stale joint-map script that still prints the older 0.48-related reading.
```

---

## 11. Claim level

Accepted:

```text
UNIFIED_AMORTIZATION_LAW = PROMISING_H2_ORGANIZING_PRINCIPLE_UNDER_CURRENT_SYMMETRIC_WITNESS
```

Not accepted yet:

```text
UNIFIED_AMORTIZATION_LAW = GENERAL_H2_THEOREM
UNIFIED_AMORTIZATION_LAW = GLOBAL_THEOREM
D_MAX_CONJECTURE = MEASURED_RESULT
```

Human Action Required: NONE
