# THOTH — RR EXTERNAL RECORD MULTI-STEP FIRST RUN

Date: 2026-10-07
Status: FIRST COMPUTATIONAL WITNESS / TOY MODEL ONLY
Protocol freeze: RESEARCH_RR_EXTERNAL_RECORD_MULTISTEP_PROTOCOL_FREEZE.md
Script: rr_external_record_multistep_sanity.py
Human Action Required: NONE

## 0. Execution summary

The external-record mechanism was added explicitly:

```text
probe/update record -> exploit updated record repeatedly
```

This is not the old terminal-search model. `ACT_k` is non-terminal and can be repeated across horizon stages.

## 1. Baseline parameters

```text
prior = uniform over c1,c2,c3
LOW diagonal = 0.40
CLAMP diagonal = 0.80
R = 1.0
L = 0.2
lambda_D = 1.0
D_CLAMP = 0.50
D_LOW = 0.0
horizons = 1..4
```

## 2. Baseline result

```text
actions = {1: 'LOW', 2: 'CLAMP', 3: 'CLAMP', 4: 'CLAMP'}
```

Q-values:

```text
H=1 {'ACT': 0.200000, 'STOP': 0.000000, 'LOW': 0.280000, 'CLAMP': 0.260000}
H=2 {'ACT': 0.480000, 'STOP': 0.000000, 'LOW': 0.560000, 'CLAMP': 1.020000}
H=3 {'ACT': 1.220000, 'STOP': 0.000000, 'LOW': 1.300000, 'CLAMP': 1.780000}
H=4 {'ACT': 1.980000, 'STOP': 0.000000, 'LOW': 2.060000, 'CLAMP': 2.540000}
```

Target pattern appears:

```text
LOW at H=1 -> CLAMP at H=2
```

## 3. Grid sanity sweep

Grid axes:

```text
diag_low   in {0.35, 0.40, 0.45, 0.50, 0.55, 0.60}
diag_clamp in {0.70, 0.75, 0.80, 0.85, 0.90, 0.95}, constrained diag_clamp > diag_low
R          in {0.5, 1.0, 2.0, 3.0}
L          in {0.1, 0.2, 0.5, 1.0, 2.0}
D_CLAMP    in {0.1, 0.2, 0.3, 0.4, 0.5, 0.75, 1.0, 1.5, 2.0}
```

Result:

```text
tested = 6480
LOW_H1_TO_CLAMP_H2 = 1059
```

First example:

```text
diag_low=0.35, diag_clamp=0.70, R=0.5, L=0.1, D_CLAMP=0.3
actions={1: 'LOW', 2: 'CLAMP', 3: 'CLAMP', 4: 'CLAMP'}
```

## 4. Interpretation

The pattern did not appear in the terminal-search model because the model had only one final exploitation payoff. There was no mechanism by which CLAMP could amortize a fixed destructive cost over multiple future uses.

After adding repeated external exploitation, the pattern appears immediately in a simple baseline and in a nontrivial portion of the sanity grid.

The mechanism is:

```text
short horizon: LOW's cheap weak record is enough for one use
longer horizon: CLAMP's stronger record earns repeated future value, paying back its fixed cost
```

## 5. What this proves and does not prove

Supported:

```text
The missing mechanism diagnosis was correct.
A finite external-record multi-step toy can produce LOW_H1 -> CLAMP_H2 without intrinsic information reward.
```

Not claimed:

```text
No broad empirical realism is claimed.
No continuous-parameter open region has been proven yet.
No same-specimen RR-B-Z variant has been tested here.
No robustness to decay, record noise, or action mismatch has been tested yet.
```

## 6. Next clean falsification

Next tests should vary:

1. external record decay;
2. CLAMP cost;
3. LOW record quality;
4. whether CLAMP overwrites or accumulates evidence;
5. same-specimen exploitation with v(PARTIAL) and repeated use;
6. open-region proof around a strict interior witness.

## 7. Frozen conclusion

```text
EXTERNAL_RECORD_MECHANISM_CONFIRMED_IN_TOY
TERMINAL_SEARCH_NEGATIVE_RESULT_EXPLAINED
LOW_H1_TO_CLAMP_H2_WITNESS_FOUND
MAIN_UNTOUCHED
```
