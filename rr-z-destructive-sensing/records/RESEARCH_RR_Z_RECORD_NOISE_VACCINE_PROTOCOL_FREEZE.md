# THOTH — RR-Z RECORD-NOISE VACCINE PROTOCOL FREEZE

Date: 2026-10-07
Status: VACCINE 2 PROTOCOL FREEZE / WITNESS-LOCAL
Parent state: RR_Z_DECAY_VACCINE_STATE.json
Human Action Required: NONE

## 0. Purpose

Apply the second robustness vaccine to the certified RR-Z witness:

```text
Record-noise / operational garbling g_Z
```

The aim is to test whether the `LOW at H=1 -> CLAMP at H=2` witness survives when the external record is stored but each exploitation use reads it imperfectly.

This is separate from `gamma_Z` decay:

- `gamma_Z` decay weakens the stored belief/confidence before future use;
- `g_Z` operational noise garbles the record at the moment of exploitation.

## 1. Frozen witness

Use the same certified baseline witness:

```text
diag_low = 0.40
diag_clamp = 0.80
R = 1.0
L = 0.2
lambda_D = 1.0
D_CLAMP = 0.50
D_LOW = fixed 0.0
prior = uniform over c1,c2,c3
```

## 2. Garbling semantics

For any stored belief / record state `b`, define the operationally usable belief:

```text
usable(b, g_Z) = prior + (1 - g_Z) * (b - prior)
```

Thus:

```text
g_Z = 0 -> perfect operational readout of the stored record
g_Z = 1 -> readout collapses to the prior
```

The stored record itself is not erased by this vaccine. The noise is a per-use exploitation readout impairment.

## 3. Bellman change

The exploitation payoff uses `usable(b, g_Z)`:

```text
ExploitValue_g(b) = max_k [ usable(b,g_Z)_k * R - (1 - usable(b,g_Z)_k) * L ]
```

The continuation state remains the stored belief `b` unless a new probe changes it.

Therefore the threshold must be computed from the Bellman comparison, not from a one-line threshold formula:

```text
m2(g_Z) = Q_H2(CLAMP; g_Z) - max_{a != CLAMP} Q_H2(a; g_Z)
```

The critical point is where:

```text
m2(g_Z) = 0
```

## 4. Pre-run expectations

Expected:

```text
- The witness should survive for low-to-moderate record noise.
- It should eventually fail as g_Z approaches 1, because exploitation of Z becomes uninformative.
- The critical threshold must come from Bellman values because LOW also creates a weak record whose exploitation is garbled.
```

## 5. Non-claims

This vaccine does not claim:

```text
- global robustness volume;
- universal g_Z threshold;
- same-specimen robustness;
- empirical NDT realism;
- interaction with gamma_Z decay.
```
