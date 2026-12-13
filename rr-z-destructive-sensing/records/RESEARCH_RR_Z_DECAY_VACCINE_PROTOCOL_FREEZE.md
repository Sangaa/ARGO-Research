# THOTH — RR-Z DECAY VACCINE PROTOCOL FREEZE

Date: 2026-10-07
Status: VACCINE 1 PROTOCOL FREEZE / PRE-RUN
Parent proof: RESEARCH_RR_Z_OPEN_REGION_PROOF_AROUND_WITNESS.md
Human Action Required: NONE

## 0. Purpose

Test the first robustness vaccine for the external-record `Z` amortization model:

```text
External record decay / confidence decay
```

The prior result proved a local open neighborhood around the baseline witness for:

```text
H=1 -> LOW
H=2 -> CLAMP
```

This vaccine asks how far the witness survives when the external record loses confidence between future uses.

---

## 1. Important correction to the hand formula

A quick formula like:

```text
gamma_crit = (Q_LOW(H=2) + lambda_D * D_CLAMP) / R_exploit
```

is only a rough intuition. It is not the final threshold in this Bellman model because:

1. `Q_LOW(H=2)` is itself a Bellman value, not a fixed outside scalar.
2. LOW also creates a weak record/posterior that may be exploited and may decay.
3. After decay, the continuation value may choose ACT, LOW, CLAMP, or STOP depending on the decayed posterior.
4. Therefore the threshold must be computed from the full Bellman comparison:

```text
Q_H2(CLAMP; gamma_Z) - max_{a != CLAMP} Q_H2(a; gamma_Z)
```

The vaccine run will solve the threshold directly from Bellman values, not from a one-line amortization estimate.

---

## 2. Decay semantics

Use confidence decay toward the uniform prior:

```text
Decay_gamma(b) = prior + gamma_Z * (b - prior)
```

where:

```text
gamma_Z in [0, 1]
```

Interpretation:

- `gamma_Z = 1`: no decay, original RR-Z model;
- `gamma_Z = 0`: external record loses all class-discriminative confidence before the next step;
- intermediate values shrink the posterior toward prior between repeated uses.

This is a belief/confidence decay model, not a physical-material decay model.

---

## 3. Bellman update with decay

For a current belief `b` and horizon `h`:

```text
ACT:
  exploit_value(b) + V(h-1, Decay_gamma(b))

LOW:
  E_y [ exploit_value(b_LOW^y) + V(h-1, Decay_gamma(b_LOW^y)) ]

CLAMP:
  -lambda_D * D_CLAMP
  + E_y [ exploit_value(b_CLAMP^y) + V(h-1, Decay_gamma(b_CLAMP^y)) ]

STOP:
  0
```

No intrinsic information reward is used.

---

## 4. Frozen witness

Same witness as the open-region proof:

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

At `gamma_Z = 1`, this witness has:

```text
H=1: LOW over CLAMP by 0.020000
H=2: CLAMP over LOW by 0.460000
```

---

## 5. Pre-run expectation

Prediction:

```text
As gamma_Z decreases, CLAMP should lose H=2 advantage because its one-time stronger external record cannot be exploited repeatedly with full fidelity.
```

Expected qualitative phase boundary:

```text
high gamma_Z  -> H=1 LOW, H=2 CLAMP survives
low gamma_Z   -> H=1 LOW, H=2 LOW returns
```

This is a witness-local vaccine, not a global robustness-volume claim.
