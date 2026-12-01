# THOTH — RR EXTERNAL RECORD MULTI-STEP PROTOCOL FREEZE

Date: 2026-10-07
Status: PRE-RUN PROTOCOL FREEZE
Base correction: RESEARCH_RR_STRUCTURAL_DOMINATION_THEOREM.md
Human Action Required: NONE

## 0. Research question

Can a more destructive diagnostic action become optimal at a longer horizon because it creates an external record that can be exploited repeatedly?

Target pattern:

```text
H=1 first action: LOW
H=2 first action: CLAMP
```

This is no longer a terminal-search question. It is an external-record amortization question.

## 1. State and belief

Hidden class:

```text
C in {c1, c2, c3}
```

Belief / external record state:

```text
b = P(C | current external record Z)
```

The first toy collapses Z into the belief b. That is acceptable only for this minimal external-record sanity test.

A later model may separate:

```text
Z_quality
Z_decay
Z_action_scope
Z_confidence
```

## 2. Actions

The first external-record toy uses:

```text
ACT_k   : exploit current external record once and continue
LOW     : weakly update external record, no physical damage
CLAMP   : strongly update external record, pay fixed diagnostic/destructive cost
STOP    : terminate / no further value
```

`ACT_k` is intentionally non-terminal here. This is the key departure from the previous pure terminal model.

## 3. Payoff

For a belief b, one exploitation use has value:

```text
G(b) = max_k [ b_k * R - (1 - b_k) * L ]
```

A diagnostic action updates b through its observation channel and then permits one operational use of the updated record in the current stage, plus future use through Bellman continuation.

Thus:

```text
Q_LOW(h,b)   = E_y [ G(b_y) + V(h-1,b_y) ]
Q_CLAMP(h,b) = -lambda_D * D_CLAMP + E_y [ G(b_y) + V(h-1,b_y) ]
Q_ACT(h,b)   = G(b) + V(h-1,b)
Q_STOP       = 0
```

and:

```text
V(h,b) = max(Q_ACT, Q_LOW, Q_CLAMP, Q_STOP)
```

## 4. Why this avoids the earlier artifact

The earlier terminal model had only one final decision payoff. In that setting CLAMP could not amortize a fixed cost over several future operations.

This model makes the missing mechanism explicit:

```text
one diagnostic cost -> several later external exploitation uses
```

Now a short horizon can prefer LOW because one use is not enough to pay for CLAMP, while a longer horizon can prefer CLAMP because the same record will be used repeatedly.

## 5. Baseline parameters, frozen before run

```text
prior = uniform over 3 classes
LOW channel diagonal = 0.40
CLAMP channel diagonal = 0.80
R = 1.0
L = 0.2
lambda_D = 1.0
D_CLAMP = 0.50
D_LOW = 0.0
horizons = 1..4
```

Interpretation:

- LOW is weak but cheap.
- CLAMP is stronger but costly.
- Exploitation reward is repeated across horizon stages.

## 6. Pre-run prediction

The baseline is expected to support:

```text
H=1: LOW
H=2: CLAMP
```

Reason:

```text
At H=1, CLAMP's stronger record is used only once, so its fixed cost can exceed its extra benefit.
At H=2, CLAMP's stronger record is used twice, so the fixed cost is amortized.
```

## 7. Falsification conditions

Treat the design as falsified or narrowed if:

1. The result only appears by tie-breaking.
2. The result requires intrinsic information reward.
3. The result disappears when ACT is non-terminal but repeated exploitation remains.
4. The result depends on unreported parameter tuning after seeing output.
5. The model silently reverts to terminal search semantics.

## 8. Scope limit

This is still a toy POMDP.

It proves only that the missing external-record mechanism can produce the target pattern in a clean finite model. It does not claim broad empirical realism.
