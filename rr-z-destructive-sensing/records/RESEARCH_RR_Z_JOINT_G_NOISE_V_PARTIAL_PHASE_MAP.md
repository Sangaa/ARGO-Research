# THOTH — RR-Z JOINT G-NOISE × V(PARTIAL) PHASE MAP

Date: 2026-10-07
Status: JOINT VACCINE MAP / WITNESS-LOCAL GRID
Script: rr_z_joint_g_noise_v_partial_map.py
Human Action Required: NONE

## 0. Purpose

Map the survival of the certified RR-Z pattern under two simultaneous stressors:

```text
g_Z = operational record readout noise
v(PARTIAL) = remaining same-specimen usability after CLAMP
```

This is a witness-local phase map, not a global robustness theorem.

## 1. Semantics

State includes:

```text
stored belief / record b
specimen usability u
```

Actions:

```text
LOW:
  updates the record b
  leaves usability u unchanged

CLAMP:
  updates the record b using the stronger channel
  applies damage cost D_CLAMP
  sends usability to min(u, v_partial)

ACT:
  yields u * ExploitValue(usable(b,g_Z))
```

Operational record noise:

```text
usable(b,g_Z) = prior + (1 - g_Z) * (b - prior)
```

## 2. Threshold curve

Approximate critical `v(PARTIAL)` as a function of `g_Z`:

```text
g_Z      v_crit(PARTIAL)
0.00     0.697368421053
0.10     0.741477272727
0.20     0.793209876543
0.30     0.854729729730
0.40     0.929104477612
0.45     0.972440944882
0.47     0.991143317230
0.48     no survival even at v=1.0
0.50     no survival even at v=1.0
```

Interpretation:

```text
As record readout noise rises, CLAMP needs more remaining same-specimen usability to survive.
Past roughly g_Z ~= 0.479, no v(PARTIAL) <= 1 can preserve the H1 LOW -> H2 CLAMP pattern at this witness.
```

## 3. Coarse phase map

Rows are `v(PARTIAL)`. Columns are:

```text
g_Z = [0.00, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.48, 0.50]
```

Legend:

```text
C = survives as H1 LOW and H2 CLAMP
. = does not survive
```

Map:

```text
v=1.0  CCCCCCCCCC..
v=0.9  CCCCCCCC....
v=0.8  CCCCC.......
v=0.7  C...........
v=0.6  ............
v=0.5  ............
v=0.4  ............
v=0.3  ............
v=0.2  ............
v=0.1  ............
```

## 4. Fine grid count

Fine grid:

```text
g_Z in {0.00, 0.01, ..., 0.50}
v(PARTIAL) in {0.10, 0.11, ..., 1.00}
```

Result:

```text
tested = 4641
survives = 867
```

This count is a phase-map diagnostic only. It is not a topological volume proof.

## 5. Interpretation

The joint map shows two different failure modes:

```text
record-noise failure:
  g_Z too high -> exploitation cannot read the Z asset well enough.

same-specimen failure:
  v(PARTIAL) too low -> the model knows what to do, but the damaged specimen cannot yield enough payoff.
```

At this witness, the same-specimen constraint is harsh:

```text
even with g_Z = 0, CLAMP needs v(PARTIAL) > ~0.69737.
```

So the external-record model is robust to record decay, moderately robust to operational noise, but more fragile when exploitation must be performed on the damaged same specimen.

## 6. Non-claims

Not claimed:

```text
No global robustness volume.
No empirical NDT realism.
No continuous open-region proof in the joint coordinate plane.
No gamma_Z interaction in this map.
No overwrite-vs-fusion result yet.
```

## 7. Next clean tests

Next candidates:

1. add `gamma_Z` and `g_Z` together;
2. open-region proof around a joint-map interior surviving point;
3. beta-discounted infinite/long horizon;
4. overwrite vs Bayesian fusion for repeated probes.
