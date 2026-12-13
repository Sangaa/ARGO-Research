# THOTH — RR STRUCTURAL DOMINATION THEOREM

Date: 2026-10-07
Status: STRUCTURAL CORRECTION / THEOREM FREEZE
Base branch/head: thoth/rr-pure-task-terminal-run-20261007@bad3dc345c3124821f8e3e5f6c0be49981cd041b
Human Action Required: NONE

## 0. Why this exists

The first pure-task terminal run produced a 0/810 sanity-sweep result for the requested pattern:

```text
LOW at H=1 -> CLAMP at H=2
```

This is not merely a disappointing absence. Under a specific set of semantics it reveals a structural domination fact: if CLAMP overwrites or fully reveals the task-relevant class and there is only one terminal decision payoff, then paying for LOW before CLAMP cannot improve the final decision value and can only add cost.

This note freezes that fact before any external-record / multi-step exploitation rebuild.

## 1. The theorem, with exact conditions

Let the model satisfy all of the following:

1. Pure task payoff only: no intrinsic information reward `alpha * Delta I`.
2. One final task payoff, or a terminal `ACT_k` that ends the decision episode.
3. CLAMP is a full-reveal or state-resetting diagnostic step for the decision-relevant class C, so that after CLAMP the final decision value is independent of whether LOW occurred earlier.
4. LOW has no durable side-effect that remains valuable after CLAMP.
5. LOW has non-negative physical or opportunity cost, and strictly positive cost for strict domination.

Define:

```text
pi_1 = CLAMP -> COMMIT
pi_2 = LOW -> CLAMP -> COMMIT
```

If CLAMP reaches the same post-CLAMP decision state in both policies, then:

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
D_LOW > 0  =>  LOW -> CLAMP is strictly dominated by CLAMP
D_LOW = 0  =>  LOW -> CLAMP is weakly dominated by CLAMP
```

## 2. What this theorem does NOT say

The theorem is not global across all POMDPs.

It does not apply without revision if:

- CLAMP is merely a noisy Bayesian channel and LOW evidence is allowed to combine with CLAMP evidence;
- LOW creates a durable external record that CLAMP does not overwrite;
- there are repeated future exploitation payoffs from an external record;
- the episode has an explicit exploitation horizon separate from the search horizon;
- LOW changes the material system in a way that improves later CLAMP or later exploitation.

Therefore the previous 0/810 result is best read as:

```text
The frozen pure-task terminal model lacks the mechanism needed for LOW->CLAMP reverse reversal.
```

Not as:

```text
LOW->CLAMP can never occur in any finite POMDP.
```

## 3. Mechanism diagnosis

The missing mechanism is not another parameter sweep.

The missing mechanism is an explicit state variable for externally persistent, repeatedly exploitable knowledge:

```text
Z = external record quality / external operational knowledge state
```

Only after Z exists can CLAMP pay a one-time diagnostic/destructive cost and then amortize that cost across several future exploitation steps.

## 4. Correct next model class

A valid reverse-reversal witness now requires a model where:

```text
Specimen probe -> update external record Z -> repeated exploitation using Z
```

The core comparison becomes:

```text
fixed CLAMP cost
vs.
(H - t) repeated external exploitation value
```

This is the mechanism that the pure terminal model did not contain.

## 5. Frozen conclusion

```text
TERMINAL_SEARCH_DOMINATION_CONFIRMED_UNDER_RESET_CONDITIONS
NAIVE_PARAMETER_TUNING_FOR_LOW_TO_CLAMP_PROHIBITED
NEXT_VALID_TEST_REQUIRES_EXTERNAL_RECORD_AND_MULTI_STEP_EXPLOITATION
```
