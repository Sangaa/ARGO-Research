# Technical Note v0.1 — When Destructive Sensing Becomes Rational

Date: 2026-10-07
Status: TECHNICAL NOTE / RESEARCH ANCHOR
Branch: thoth/rr-external-record-multistep-20261007
Scope: finite-horizon toy POMDP / local theorem / corrected joint boundary
Human Action Required: NONE

---

## Working title

**When Destructive Sensing Becomes Rational: External Information Assets and Amortized Exploitation in Finite-Horizon Decision Models**

Internal name:

```text
RR-Z Amortized Destructive Sensing
```

---

## Abstract draft

A destructive diagnostic action is often expected to be disfavored when gentler sensing is available. In a terminal-search model with a single final decision payoff, this expectation can be made structural: if the destructive diagnostic action fully reveals or resets the decision-relevant state, then performing a gentle probe before it is weakly or strictly dominated, because the later destructive probe overwrites the informational value of the earlier one while preserving its cost.

This note shows that the conclusion changes when destructive sensing creates a reusable external informational asset `Z` whose value can be exploited repeatedly across future stages. In that model class, a short horizon can favor gentle sensing while a longer horizon favors destructive sensing, not because information is intrinsically rewarded, but because a fixed destructive cost can be amortized over repeated future use of the record.

We document: (1) a structural domination theorem for terminal search, (2) an external-record mechanism that produces the pattern `LOW at H=1 -> CLAMP at H=2`, (3) a local open-neighborhood proof around a strict witness, (4) robustness vaccines for record decay and record readout noise, and (5) a corrected closed-form joint phase boundary for record noise and same-specimen usability.

---

## 1. Research contribution

The core contribution is not a parameter setting.

The core contribution is a mechanism distinction:

```text
Terminal Search:
  information is consumed once in a final decision.

External-Record Multi-step Exploitation:
  destructive measurement creates a reusable informational asset Z,
  and the fixed damage cost can be amortized over repeated exploitation.
```

The central sentence:

```text
Destructive measurement creates a reusable external asset Z whose exploitation amortizes the one-time damage cost.
```

This establishes a clean separation between:

```text
more information now
```

and:

```text
an externally persistent informational asset usable many times later
```

---

## 2. Terminal-search structural domination

### Setting

Let:

```text
pi_1 = CLAMP -> COMMIT
pi_2 = LOW -> CLAMP -> COMMIT
```

Assume:

1. pure task payoff only, no intrinsic information reward;
2. one terminal decision payoff;
3. `CLAMP` is a full reveal/reset diagnostic for the decision-relevant class;
4. `LOW` leaves no durable side-effect that survives `CLAMP`;
5. `LOW` has nonnegative cost, strictly positive for strict domination.

Then:

```text
Payoff(pi_1) = V(b_CLAMP) - lambda_D * D_CLAMP
Payoff(pi_2) = V(b_CLAMP) - lambda_D * (D_LOW + D_CLAMP)
```

Therefore:

```text
Payoff(pi_1) - Payoff(pi_2) = lambda_D * D_LOW
```

So:

```text
D_LOW > 0  => LOW -> CLAMP is strictly dominated by CLAMP
D_LOW = 0  => LOW -> CLAMP is weakly dominated by CLAMP
```

### Boundary of theorem

This theorem does **not** apply globally to all POMDPs. It does not apply without revision if:

- `CLAMP` is merely a noisy Bayesian channel whose evidence accumulates with `LOW`;
- `LOW` creates a persistent external record;
- the episode includes repeated future exploitation payoffs;
- the search horizon and exploitation horizon are distinct;
- material state changes alter later action payoffs.

This theorem is a structural result for a specific terminal-search semantics, not a universal impossibility theorem.

---

## 3. External-record model

### Mechanism

Introduce:

```text
Z = external reusable informational record / operational knowledge asset
```

Actions:

```text
LOW:
  weakly updates the record/belief with no destructive cost.

CLAMP:
  strongly updates the record/belief,
  pays fixed destructive cost,
  may damage local specimen usability.

ACT_k:
  exploits the current record repeatedly;
  it is non-terminal in the multi-step model.
```

This means `ACT_k` can extract payoff on several future stages rather than consuming the information in one final decision.

### Baseline witness

Frozen witness:

```text
prior = uniform over c1,c2,c3
diag_low = 0.40
diag_clamp = 0.80
R = 1.0
L = 0.2
lambda_D = 1.0
D_CLAMP = 0.50
D_LOW = fixed 0.0
```

Baseline result:

```text
H=1: LOW
H=2: CLAMP
H=3: CLAMP
H=4: CLAMP
```

The target pattern appears:

```text
LOW at H=1 -> CLAMP at H=2
```

---

## 4. Local open-neighborhood proof

At the witness:

```text
H=1:
  Q(LOW)   = 0.280000
  Q(CLAMP) = 0.260000
  epsilon_H1 = 0.020000 > 0

H=2:
  Q(CLAMP) = 1.020000
  Q(LOW)   = 0.560000
  epsilon_H2 = 0.460000 > 0
```

Combined strict margin:

```text
epsilon = min(0.020000, 0.460000) = 0.020000 > 0
```

Because the model has finite states, finite actions, finite observations, and finite horizon, every fixed policy-tree return `J_pi(theta)` is continuous in the primitive parameters. Since each fixed horizon has finitely many policy trees, the action-conditioned values `Q_H(a; theta)` are continuous.

Therefore the positive margins at `theta*` imply an open neighborhood `U` around the witness such that:

```text
forall theta in U:
  argmax Q_H1(theta) = LOW
  and
  argmax Q_H2(theta) = CLAMP
```

Certified claim:

```text
RR-Z-OPEN-REGION-AROUND-WITNESS = PROVED_LOCAL
```

Non-claims:

```text
No explicit numerical radius r is computed.
No global robustness volume is claimed.
No empirical realism is claimed.
```

---

## 5. Robustness vaccines

### Vaccine 1: record decay

Semantics:

```text
Decay_gamma(b) = prior + gamma_Z * (b - prior)
```

Witness-local result:

```text
gamma_Z^crit ~= 0.178571428571
```

Phase:

```text
gamma_Z > ~0.178571  -> H1 LOW, H2 CLAMP
gamma_Z < ~0.178571  -> H1 LOW, H2 LOW
```

Interpretation:

```text
The witness survives substantial confidence decay;
it survives the requested gamma_Z interval [0.5, 1.0].
```

### Vaccine 2: operational record noise

Semantics:

```text
usable(b, g_Z) = prior + (1 - g_Z) * (b - prior)
```

Witness-local result for record noise alone:

```text
g_Z^crit ~= 0.479166666667
```

Phase:

```text
g_Z < ~0.479167 -> H1 LOW, H2 CLAMP
g_Z > ~0.479167 -> H1 LOW, H2 LOW
```

Important distinction:

```text
This value belongs to the record-noise-only vaccine semantics,
not to the corrected joint g_Z x v(PARTIAL) same-specimen boundary.
```

---

## 6. Corrected joint phase boundary: g_Z x v(PARTIAL)

The joint same-specimen map combines:

```text
g_Z = operational record readout noise
v(PARTIAL) = remaining specimen usability after CLAMP
```

Under the corrected closed-form analysis for the witness:

```text
Q_LOW(H=2) = 0.56
Q_CLAMP(H=2; g_Z, v) = -0.50 + 2 * v * [1.2 * (0.80(1-g_Z) + g_Z/3) - 0.20]
```

The CLAMP survival condition is:

```text
Q_CLAMP - Q_LOW > 0
```

which simplifies to:

```text
v(PARTIAL) * (0.76 - 0.56 * g_Z) > 0.53
```

Therefore:

```text
v_crit(g_Z) = 0.53 / (0.76 - 0.56 * g_Z)
```

Critical values:

```text
v_crit(0.0) = 0.697368...
g_Z^crit(v=1.0) = 0.410714...
```

Interpretation:

```text
Even with a clean record, same-specimen use requires the damaged specimen
retain more than roughly 69.74% usability.

Even with perfect specimen usability, operational record noise above roughly
41.07% breaks the joint same-specimen CLAMP advantage.
```

Correction note:

```text
The earlier joint phase-map file reported a higher joint g_Z threshold near 0.479.
That value should be read as belonging to the record-noise-only vaccine, not the
corrected joint same-specimen closed-form boundary.
```

---

## 7. Why this matters for learning

This result is useful as a learning-transfer anchor because it demonstrates a full scientific loop:

```text
hypothesis -> negative result -> theorem -> missing mechanism -> model repair ->
witness -> local proof -> robustness vaccines -> correction from counter-analysis
```

It is stronger than mere imitation or pattern repetition because the system did not only preserve a claim; it preserved the failure, extracted a theorem from it, introduced a missing state variable, then corrected a later mismatch.

Internal learning maxim:

```text
CONTINUITY != IMITATION
```

Research maxim:

```text
A failed expected pattern may be a theorem, not a bug.
```

Modeling maxim:

```text
Information is not always a one-shot decision aid; sometimes it is an asset.
```

---

## 8. Relation to scientific areas needing literature review

This technical note should be compared against:

- finite-horizon POMDPs;
- active sensing / active perception;
- value of information;
- optimal inspection and monitoring;
- destructive vs non-destructive testing;
- information acquisition with action costs;
- active learning for NDT and structural health monitoring;
- dual control and exploration/exploitation under physical damage.

Current status:

```text
Related-work scan is not yet exhaustive.
Novelty should be claimed conservatively until a proper literature review is completed.
```

Likely conservative novelty statement:

```text
This note isolates a minimal finite-horizon mechanism by which destructive sensing
can become rational because it creates a reusable external informational asset
whose future exploitation amortizes a one-time damage cost.
```

---

## 9. Non-claims

This note does not claim:

```text
- broad empirical realism;
- a global theorem over all POMDPs;
- universal thresholds;
- a complete NDT model;
- continuous radius bounds for every robustness coordinate;
- superiority of destructive testing in general;
- fully reviewed novelty against the literature.
```

---

## 10. Next steps toward a publishable draft

### Minimal publishable technical report

1. clean reproducible code;
2. one canonical script for each model variant;
3. unit tests for witness values;
4. corrected joint phase-map figures;
5. theorem/proof section in formal notation;
6. related-work review;
7. limitations and application framing.

### Follow-up research

1. beta-discounted horizon;
2. record overwrite vs Bayesian fusion;
3. gamma_Z and g_Z combined;
4. open-neighborhood proof for corrected joint-map interior points;
5. explicit numerical radius around witness;
6. NDT-inspired material-damage model;
7. multi-sample or multi-target exploitation.

---

## 11. Research status

```text
PAPER-WORTHY CORE: YES
READY AS FINAL JOURNAL PAPER: NO
READY AS INTERNAL TECHNICAL NOTE: YES
READY AS PREPRINT SEED: YES, after literature review and code cleanup
MAIN UNTOUCHED: YES
HUMAN ACTION REQUIRED: NONE
```

---

## 12. Closing sentence

The result is not that destructive sensing is generally good.

The result is sharper:

```text
A destructive measurement can become rational when it creates a reusable external
information asset Z whose repeated exploitation repays the one-time damage cost.
```
