# THOTH — RR PURE TASK TERMINAL PROTOCOL FREEZE

Date: 2026-10-07
Status: PRE-RUN PROTOCOL / HARDENED DESIGN
Branch: `thoth/rr-pure-task-terminal-run-20261007`
Base research head: `556ac1d950755479c76b9d332933d0e39511f3b6`

Human Action Required: NONE

---

## 0. Why this file exists

This file freezes the experimental semantics BEFORE running the reverse-reversal simulation.

The goal is to prevent a post-hoc artifact where a result is manufactured by mixing:

- intrinsic information reward;
- task payoff from a later decision;
- structural killing of CLAMP;
- non-terminal decision actions;
- a flattened belief-only stopping boundary.

This run deliberately separates those mechanisms.

---

## 1. Primary objective: pure task payoff

The primary experiment does NOT reward information directly.

For probe actions:

```text
r_probe = - lambda_D * D_pl
```

For terminal decision actions:

```text
r_commit(ACT_k, C, X) = v(X) * (+R if k=C else -L)
```

Information has value only through posterior improvement that changes the expected payoff of the terminal decision.

Therefore:

```text
NO alpha * Delta I in the primary run.
```

A hybrid epistemic/task objective may be studied later as a separate sensitivity arm:

```text
r_probe = alpha * Delta I(C;Y) - lambda_D * D_pl
```

That arm is not part of the primary run.

---

## 2. Terminal ACT semantics

Decision actions are terminal commitments.

Once the model selects `ACT_k`, the testing phase ends. The agent may not do:

```text
LOW -> ACT_2 -> HIGH -> ACT_1
```

The value recursion is:

```text
V_h(b,X) =
max(
  max_k G_k(b,X),
  max_probe_a [-lambda_D E(D_a) + E_Y V_{h-1}(b',X')]
)
```

with:

```text
G_k(b,X) = v(X) * [b_k R - (1-b_k)L]
```

The implementation also allows `ABSTAIN = 0`, so the agent is not forced to take a negative terminal action.

---

## 3. Correct decision geometry

The stopping boundary is not a single fixed partition of `Delta^2`.

For observable specimen state `X`, the policy slices are indexed by:

```text
Delta^2 x X x {h}
```

Therefore the run must report policies by both `X` and remaining horizon `h` when analyzing boundaries.

---

## 4. Model variants

### RR-A — External exploitation

```text
CLAMP: X -> ERASED
v(ERASED) = 1
```

The class information may still support an external terminal decision even after the specimen is destroyed.

Important semantic restriction in this first run:

```text
ERASED means no further specimen probes.
```

This restriction is crucial. If later work wants post-CLAMP external analysis, it must introduce an explicit external-record state/action rather than silently using specimen probes after erasure.

### RR-B — Same-specimen exploitation

```text
CLAMP: INTACT -> PARTIAL
0 < v(PARTIAL) < 1
```

This avoids the automatic structural death of CLAMP and creates a real tradeoff between diagnostic gain and reduced specimen usability.

### RR-B-STRICT — Damage limit control

```text
CLAMP: X -> ERASED
v(ERASED) = 0
```

This is not expected to support CLAMP. It is a control proving that total destruction kills same-specimen exploitation.

---

## 5. Topological stability statement

For finite state, finite action, finite observation, finite horizon POMDPs:

- every fixed policy tree `pi` has a continuous expected return `J_pi(theta)` when the primitive transition, observation, and reward functions are continuous in `theta`;
- the finite-horizon policy-tree set `Pi_H` is finite;
- therefore `V_H(theta) = max_{pi in Pi_H} J_pi(theta)` is continuous;
- if an action is a strict unique winner at an interior point `theta_*`, then there is an open neighborhood around `theta_*` preserving that strict action ordering.

```text
Finite policy trees
+ continuous primitives
+ strict interior winner
=> locally stable open region.
```

---

## 6. Pre-run expectation matrix

These are the frozen expectations before reading any simulation result.

| Track | CLAMP transition | v after CLAMP | Frozen expectation |
| --- | --- | --- | --- |
| RR-A | `X -> ERASED` | `v(ERASED)=1` | More permissive than same-specimen models, but only if the semantics provide actual future decision or external-record value. |
| RR-B | `INTACT -> PARTIAL` | `0<v(PARTIAL)<1` | Conditional belt: possible only where diagnostic gain beats reduced usability. |
| RR-B-STRICT | `X -> ERASED` | `v(ERASED)=0` | Structurally hostile to CLAMP. |

Important pre-run warning:

Under pure terminal payoff, if `CLAMP` destroys future probe access and its only downstream value is immediate commit from the posterior, then its value may be horizon-flat. In that case, a strict `LOW_H1 -> CLAMP_H2` reversal is structurally suspect, not merely numerically unlikely.

---

## 7. Run discipline

- Do not tune parameters after seeing the result.
- Do not mix intrinsic information reward into the primary payoff.
- Do not silently allow probes from `ERASED`.
- Do not interpret absence of `LOW_H1 -> CLAMP_H2` as failure unless the semantics genuinely permitted a future advantage for CLAMP.
- Preserve falsification as a result.

Human Action Required: NONE.
