# THOTH — RR-Z RECORD-NOISE VACCINE FIRST RUN

Date: 2026-10-07
Status: VACCINE 2 FIRST RUN / WITNESS-LOCAL
Protocol freeze: RESEARCH_RR_Z_RECORD_NOISE_VACCINE_PROTOCOL_FREEZE.md
Script: rr_z_record_noise_vaccine_witness.py
Human Action Required: NONE

## 0. Executive summary

The second robustness vaccine was applied to the certified RR-Z witness using operational record garbling:

```text
usable(b,g_Z) = prior + (1 - g_Z) * (b - prior)
```

The witness survives low-to-moderate record readout noise, but fails before `g_Z = 0.5`.

Result:

```text
g_Z^crit ~= 0.479166666667
```

For:

```text
g_Z < ~0.479167 -> H1 LOW, H2 CLAMP

g_Z > ~0.479167 -> H1 LOW, H2 LOW
```

At the boundary itself the result is tie-sensitive and should not be treated as a stable claim.

---

## 1. Frozen witness

```text
diag_low = 0.40
diag_clamp = 0.80
R = 1.0
L = 0.2
lambda_D = 1.0
D_CLAMP = 0.50
D_LOW = fixed 0.0
```

---

## 2. Noise table

```text
g_Z       H1 action   H2 action   H2 CLAMP margin over next-best
0.000000  LOW         CLAMP       0.460000
0.100000  LOW         CLAMP       0.364000
0.200000  LOW         CLAMP       0.268000
0.300000  LOW         CLAMP       0.172000
0.400000  LOW         CLAMP       0.076000
0.450000  LOW         CLAMP       0.028000
0.470000  LOW         CLAMP       0.008800
0.480000  LOW         LOW        -0.000800
0.500000  LOW         LOW        -0.020000
0.750000  LOW         LOW        -0.260000
1.000000  LOW         LOW        -0.500000
```

Approximate critical point:

```text
g_Z^crit ~= 0.479166666667
```

Crossing check:

```text
g_Z = g_crit - 1e-9 -> H2 = CLAMP, margin > 0

g_Z = g_crit + 1e-9 -> H2 = LOW, margin < 0
```

---

## 3. Interpretation

The operational-noise vaccine is harsher than the decay vaccine at this witness.

`gamma_Z` decay allowed survival down to roughly:

```text
gamma_Z ~= 0.178571
```

But direct exploitation-readout garbling fails near:

```text
g_Z ~= 0.479167
```

Reason:

```text
Decay weakens the stored posterior toward prior between steps.
Operational noise directly reduces every exploitation payoff extracted from the stored record.
```

The Bellman comparison is still the correct judge:

```text
Q_H2(CLAMP; g_Z) - max_{a != CLAMP} Q_H2(a; g_Z) = 0
```

---

## 4. What this vaccine supports

Supported:

```text
The RR-Z witness is robust to operational record noise below about 0.479.
It survives every tested g_Z value up to 0.47.
It fails by g_Z = 0.48 under this witness-local model.
```

Not claimed:

```text
No global g_Z robustness volume is claimed.
No joint g_Z x v(PARTIAL) claim is made here.
No universal threshold is claimed.
No empirical NDT realism is claimed.
```

---

## 5. Next run

The next clean run is the requested joint phase map:

```text
g_Z x v(PARTIAL)
```

That run should introduce specimen usability as a separate state coordinate and mark where `H1 LOW -> H2 CLAMP` survives.
