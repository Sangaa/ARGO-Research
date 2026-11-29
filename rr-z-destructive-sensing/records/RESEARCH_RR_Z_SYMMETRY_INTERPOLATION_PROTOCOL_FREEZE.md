# THOTH - RR-Z SYMMETRY INTERPOLATION PROTOCOL FREEZE

Date: 2026-10-08
Status: PROTOCOL FREEZE / PRE-RUN
Branch: thoth/rr-external-record-multistep-20261007
Review input: CLAUDE review, relayed by Essam
Human Action Required: NONE

---

## 0. Purpose

The asymmetric H2 G-metric run showed:

```text
control_symmetric_uniform: G_LOW = G_CLAMP = 0
asym_uniform:              G_LOW > 0 and observable beta shift
asym_non_uniform:          G_LOW > 0 and observable beta shift
```

The question now is whether the symmetric witness is a stable neighborhood or a special isolated point.

---

## 1. Interpolation definition

Use a path between the symmetric and asymmetric channels:

```text
P_LOW(t)   = (1 - t) * P_LOW_sym   + t * P_LOW_asym
P_CLAMP(t) = (1 - t) * P_CLAMP_sym + t * P_CLAMP_asym
```

where:

```text
t in [0, 1]
```

Matrix orientation remains:

```text
matrix[c, y] = P(observation y | class c)
```

Because both endpoints are row-stochastic, every interpolated matrix remains row-stochastic.

---

## 2. Primary measurements

For each grid point `t`, compute:

```text
G_LOW(t)   = E[V1_full | after LOW(t)]   - E[one_shot | after LOW(t)]
G_CLAMP(t) = E[V1_full | after CLAMP(t)] - E[one_shot | after CLAMP(t)]
```

Also record:

```text
H1 best action
H1 margin
beta_simple
beta_exact
beta_shift
pattern_validity
```

Pattern-validity gates from the previous addendum apply:

```text
H1 LOW must be clearly preferred by EPS_ACTION = 1e-6
0 < beta_exact <= 1
```

---

## 3. Control expectation

At t = 0:

```text
G_LOW(0) = 0
G_CLAMP(0) = 0
```

If this fails:

```text
CONTROL_FAIL
```

and stress results must not be trusted until the harness is fixed.

---

## 4. Frozen pre-run hypothesis

THOTH freezes the following expectation before running:

```text
For the selected asymmetric direction, G_LOW(t) > EPS_G for every tested t > 0
where EPS_G = 1e-6.
```

Interpretation if confirmed:

```text
The simple one-shot H2 law holds exactly at the symmetric witness
but is not stable under arbitrarily small movement in this tested asymmetric direction.
```

This would mean the previous gamma/g/beta vaccines were mathematically consistent, but measured on a special symmetric control rather than a representative neighborhood.

---

## 5. Alternative outcome

If there exists a nontrivial interval:

```text
0 < t <= t0
```

where:

```text
abs(G_LOW(t)) <= EPS_G
and abs(G_CLAMP(t)) <= EPS_G
```

then the simple H2 law has a neighborhood of stability around the symmetric witness along this interpolation direction.

This would support using the symmetric witness as more than a single isolated point.

---

## 6. Suggested grid before adaptive search

Initial grid:

```text
t = [0, 1e-6, 1e-5, 1e-4, 1e-3, 1e-2, 0.05, 0.10, 0.25, 0.50, 0.75, 1.0]
```

If sign/threshold behavior is ambiguous, refine near the smallest positive `t` where `G_LOW > EPS_G`.

---

## 7. Relationship to D_max

If `G_LOW(t) > 0` for arbitrarily small positive `t`, then plateau behavior observed at the symmetric witness may be symmetry-induced.

In that case, later `D_max_like` should be measured side by side on:

```text
- the original symmetric witness
- at least one asymmetric witness with valid H1 LOW / H2 threshold pattern
```

This prevents the speed-advantage ceiling from being overfit to symmetry ties.

---

## 8. Claim level

This is a protocol freeze only.

Not yet claimed:

```text
- no measured P(t) curve
- no proof that t=0 is isolated
- no claim across all asymmetric directions
- no D_max implication until measured
```

Human Action Required: NONE
