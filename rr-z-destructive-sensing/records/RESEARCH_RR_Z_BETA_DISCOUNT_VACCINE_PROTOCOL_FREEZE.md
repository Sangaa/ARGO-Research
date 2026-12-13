# THOTH — RR-Z BETA TEMPORAL DISCOUNT VACCINE PROTOCOL FREEZE

Date: 2026-10-08
Status: VACCINE 4 PROTOCOL FREEZE
Branch: thoth/rr-external-record-multistep-20261007
Human Action Required: NONE

---

## 0. Purpose

This vaccine tests whether the RR-Z amortization mechanism survives temporal discounting.

The core question:

```text
If future exploitation is discounted by beta, does CLAMP still become rational at H=2?
```

This matters because the RR-Z mechanism depends on fixed destructive cost being amortized over repeated future exploitation. If the future has too little value, amortization should collapse.

---

## 1. Frozen witness

The vaccine uses the existing RR-Z witness parameters:

```text
classes = {0,1,2}
prior = uniform = (1/3,1/3,1/3)
LOW channel diagonal = 0.40
CLAMP channel diagonal = 0.80
R = 1.0
L = 0.2
lambda_D = 1.0
D_LOW = 0.0
D_CLAMP = 0.50
```

No intrinsic information reward is added.

---

## 2. Discount semantics

At horizon `h`, an action gives an immediate exploitation opportunity after the sensing/decision step, then future value is discounted by `beta`.

For action `ACT`:

```text
Q_h(ACT; b, beta) = ExploitValue(b) + beta * V_{h-1}(b)
```

For a sensing action `a in {LOW, CLAMP}`:

```text
Q_h(a; b, beta) = -lambda_D * D_a
                 + E_y[ ExploitValue(b_y^a) + beta * V_{h-1}(b_y^a) ]
```

Boundary condition:

```text
V_0(b) = 0
```

This matches the original finite-horizon table:

```text
H=1: probe once, exploit once
H=2: probe once, exploit now and once again later
```

---

## 3. Decision criterion

The target survival pattern remains:

```text
H=1: LOW
H=2: CLAMP
```

The vaccine threshold is defined by:

```text
m_2(beta) = Q_H2(CLAMP; beta) - max_{a != CLAMP} Q_H2(a; beta) = 0
```

Survival:

```text
m_2(beta) > 0
```

Collapse:

```text
m_2(beta) <= 0
```

---

## 4. Non-claims

This protocol does not claim:

```text
- global POMDP robustness
- empirical NDT realism
- beta robustness under all parameter settings
- infinite-horizon optimality
- joint beta x gamma x g_Z x v(PARTIAL) behavior
```

It is a witness-local temporal discount vaccine.

---

## 5. Expected output

The run must report:

```text
- H=1 action across beta
- H=2 action across beta
- beta_crit where CLAMP loses H=2
- margin table near beta_crit
- analytic simplification if available
```

Human Action Required: NONE
