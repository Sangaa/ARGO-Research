# THOTH - RR-Z ASYMMETRIC H2 PROTOCOL FREEZE

Date: 2026-10-08
Status: PROTOCOL FREEZE / PRE-RUN / METRIC SHARPENED / CONTROL ADDED
Branch: thoth/rr-external-record-multistep-20261007
Review input: CLAUDE review, relayed by Essam
Human Action Required: NONE

---

## 0. Purpose

The unified H2 amortization law matched the current witness.

However, the current witness uses:

```text
uniform prior
symmetric channels
```

CLAUDE's review, relayed by Essam, warns that the match may depend on a symmetry artifact:

```text
a second LOW measurement has zero extra decision value under the symmetric witness.
```

This protocol is sharpened to avoid testing a Bellman identity that must pass by definition.

---

## 1. Bellman identity, not the scientific target

For H=2, the exact Bellman comparison is:

```text
Q2(a) = imm(a) + beta * E[V1 | a]
```

Therefore the exact threshold is:

```text
beta_crit_exact
  = (imm_LOW - imm_CLAMP)
    / (E[V1 | CLAMP] - E[V1 | LOW])
```

If `V1` is the full continuation value, this equation is true for any channel and any prior.

So this exact expression is not the interesting law to test.

The scientific target is the simpler approximation used by the initial witness:

```text
V1(after measurement) ~= one-shot exploit value of the resulting record
```

Under that approximation, the H2 law becomes a simple amortization rule using a fixed per-use advantage.

---

## 2. Actual test metric

Define:

```text
one_shot(b) = ExploitValue(b)
V1_full(b) = Bellman one-step continuation value from record b
```

For each first measurement action `a`:

```text
G_a = E[V1_full(post_a)] - E[one_shot(post_a)]
```

Specifically:

```text
G_LOW   = E[V1_full | after LOW]   - E[one_shot | after LOW]
G_CLAMP = E[V1_full | after CLAMP] - E[one_shot | after CLAMP]
```

Interpretation:

```text
G_a measures the extra value of having another useful sensing/action option
beyond one-shot exploitation after action a.
```

---

## 3. Frozen numerical thresholds

Numerical tolerance:

```text
EPS_G = 1e-6
EPS_BETA = 1e-6
```

Simple-law survival condition:

```text
abs(G_LOW) <= EPS_G
and
abs(G_CLAMP) <= EPS_G
```

Simple-law break condition:

```text
max(abs(G_LOW), abs(G_CLAMP)) > EPS_G
```

Material beta-shift condition:

Let:

```text
beta_crit_simple = threshold from fixed one-shot Delta
beta_crit_exact  = threshold from exact Bellman continuation
```

Then:

```text
abs(beta_crit_exact - beta_crit_simple) > EPS_BETA
```

means the simple H2 law has measurably shifted under the tested case.

Important:

```text
The test does not ask whether Bellman is correct.
Bellman is correct by construction.
The test asks whether the simple one-shot amortization approximation remains adequate.
```

---

## 4. Required symmetric control before stress cases

Before any asymmetric or non-uniform stress result is trusted, run the original symmetric witness as a control.

Control expectation:

```text
G_LOW ~= 0
G_CLAMP ~= 0
abs(G_LOW) <= EPS_G
abs(G_CLAMP) <= EPS_G
```

Control failure condition:

```text
If max(abs(G_LOW), abs(G_CLAMP)) > EPS_G under the original symmetric witness,
then the harness or metric implementation is suspect before interpreting asymmetry.
```

Reason:

```text
The symmetric witness is expected to reproduce the old one-shot H2 simplification.
If the control fails, do not trust asymmetric conclusions yet.
```

---

## 5. Current symmetric baseline

Frozen symmetric witness:

```text
prior = uniform over 3 classes
LOW diag = 0.40
CLAMP diag = 0.80
R = 1.0
L = 0.2
D_LOW = 0.00
D_CLAMP = 0.50
```

At this witness:

```text
V1(after LOW) appears to equal one-shot exploit(after LOW)
```

Review concern:

```text
This equality may be caused by symmetry-induced ties.
```

If asymmetry or non-uniform priors make `G_LOW` or `G_CLAMP` nonzero, the old simple H2 law must be revised.

---

## 6. Planned stress cases

Use matrix orientation:

```text
matrix[c, y] = P(observation y | class c)
```

The first asymmetric LOW matrix should preserve row sums equal to 1.

Candidate LOW stress matrix:

```text
LOW_ASYM = [
  [0.46, 0.34, 0.20],
  [0.18, 0.50, 0.32],
  [0.26, 0.16, 0.58]
]
```

Candidate CLAMP stress matrix:

```text
CLAMP_ASYM = [
  [0.86, 0.10, 0.04],
  [0.08, 0.82, 0.10],
  [0.05, 0.14, 0.81]
]
```

Planned priors:

```text
uniform:      [1/3, 1/3, 1/3]
non-uniform:  [0.50, 0.30, 0.20]
sharp-skew:   [0.70, 0.20, 0.10]
```

---

## 7. Expected outcomes before running

Outcome A:

```text
control passes and G_LOW ~= 0 and G_CLAMP ~= 0 across stress cases.
```

Meaning:

```text
The simple H2 one-shot amortization approximation survives these stress cases.
```

Outcome B:

```text
control passes, but G_LOW > EPS_G or G_CLAMP > EPS_G in asymmetric cases.
```

Meaning:

```text
The simple H2 law was partly an artifact of the symmetric witness.
The exact Bellman threshold still works, but the simple law needs a continuation-correction term.
```

Outcome C:

```text
control passes, and G_LOW > G_CLAMP materially.
```

Meaning:

```text
Free LOW accumulation competes earlier than H>=3.
This would weaken the H2 unified-law story immediately.
```

Outcome D:

```text
control fails.
```

Meaning:

```text
Do not interpret stress cases yet. Fix harness/metric first.
```

---

## 8. Corrected claim level

Accepted before running:

```text
Exact Bellman H2 threshold is tautologically correct if V1 is full continuation.
```

Scientific test:

```text
Does the simple fixed-Delta H2 approximation survive once symmetry is broken?
```

Not claimed:

```text
- no global H2 theorem
- no robustness claim before asymmetric execution
- no claim that exact Bellman identity is a discovery
```

Human Action Required: NONE
