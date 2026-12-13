# THOTH — RR PURE TASK TERMINAL FIRST SANITY RUN

Date: 2026-10-07
Status: FIRST COMPUTATIONAL CUT / SMALL SANITY GRID
Branch: `thoth/rr-pure-task-terminal-run-20261007`
Base research head: `556ac1d950755479c76b9d332933d0e39511f3b6`

Script:
`rr_pure_task_terminal_sanity.py`

Human Action Required: NONE

---

## 0. Executive verdict

The first computational cut does NOT support the naive frozen expectation:

```text
LOW_H1 -> CLAMP_H2
```

under the pure-task, terminal-ACT, no-post-erasure-probing semantics.

This is not merely a numeric miss.

The run exposed a structural issue:

> If `CLAMP` destroys future probe access, and information has no intrinsic reward, then `CLAMP` only gains value through the terminal decision enabled by its posterior. Once that terminal decision is already available at the next recursion base, extra horizon does not automatically make `CLAMP` more valuable.

So the first clean result is:

```text
REVERSE-REVERSAL-AS-STATED: NOT OBSERVED
STRUCTURAL ARTIFACT RISK: CONFIRMED
```

---

## 1. Frozen baseline parameters

```text
C = {c1,c2,c3}
initial belief = uniform

LOW channel:
diag = 0.60, off = 0.20

HIGH channel:
diag = 0.80, off = 0.10

CLAMP channel:
diag = 0.95, off = 0.025

R = 1.0
L = 1.0
lambda_D = 0.35

D_LOW = 0.00
D_HIGH = 0.20
D_CLAMP = 0.55

v(INTACT) = 1.00
v(PARTIAL) = 0.55
v(ERASED) =
  RR-A: 1.00
  RR-B: 0.00
  RR-B-STRICT: 0.00
```

---

## 2. Baseline output

```text
BASELINE
RR-A: H1=CLAMP:0.707500000000, H2=LOW:0.707500000044, H3=LOW:0.707500000026
RR-B: H1=CLAMP:0.302500000000, H2=LOW:0.302500000024, H3=LOW:0.449400000040
RR-B-STRICT: H1=HIGH:0.260000000000, H2=LOW:0.280000000016, H3=LOW:0.440000000023
```

### Interpretation

RR-A does not show `LOW_H1 -> CLAMP_H2`.

Instead:

```text
H1 = CLAMP
H2/H3 = LOW
```

This is the older preservation direction reappearing: extra horizon rewards a less destructive first action because `CLAMP` removes future probing.

RR-B likewise does not show the target reversal in this baseline.

RR-B-STRICT behaves as expected: CLAMP is structurally disfavored when it erases same-specimen utility.

---

## 3. Small sanity grid

Grid dimensions:

```text
lambda_D: 9 values from 0.05 to 1.25
D_CLAMP: 9 values from 0.05 to 1.25
D_HIGH:   {0.10, 0.25}
v(PARTIAL): 5 values from 0.20 to 0.90
```

Total per track:

```text
9 * 9 * 2 * 5 = 810 parameter tuples
```

Output:

```text
GRID_SEARCH
RR-A: tested=810, LOW_H1_TO_CLAMP_H2=0, examples=[]
RR-B: tested=810, LOW_H1_TO_CLAMP_H2=0, examples=[]
RR-B-STRICT: tested=810, LOW_H1_TO_CLAMP_H2=0, examples=[]
```

---

## 4. Structural reading

The result says the initial RR expectation was still carrying an implicit hidden assumption:

```text
CLAMP creates value not merely by revealing C, but by enabling some future use that is not already represented by immediate terminal commit.
```

In the pure terminal model, once the posterior is updated, `ACT_k` can immediately extract that decision value.

Therefore, if `CLAMP` also removes future probe access, there is no additional horizon mechanism making `CLAMP` more attractive at `H=2` than at `H=1`.

This means the next valid design split is:

### Option 1 — Keep current semantics

Then `LOW_H1 -> CLAMP_H2` is structurally unlikely/suspect. The research result becomes a negative theorem/sanity check:

```text
Terminal pure payoff + no post-erasure probing
blocks the naive reverse-reversal mechanism.
```

### Option 2 — Add explicit external-record exploitation

Introduce a new state/resource:

```text
Z = external record quality
```

and actions such as:

```text
ANALYZE_RECORD
ACT_ON_EXTERNAL_TARGET
```

Then RR-A can genuinely test whether destructive early revelation creates later external decision value.

### Option 3 — Add atomic diagnose-and-act

Introduce:

```text
CLAMP_AND_ACT_k
```

This is a different model family because diagnosis and commitment occur in one destructive operation.

---

## 5. Corrected conclusion

The first computational cut did its job: it prevented a false positive.

```text
DESIGN HARDENED
PRE-RUN EXPECTATION TESTED
NAIVE LOW_H1_TO_CLAMP_H2 NOT FOUND
STRUCTURAL MISSING-MECHANISM IDENTIFIED
```

The proper next step is NOT parameter tuning.

The proper next step is to decide whether RR-A should include an explicit external-record state/action. Without that, the claimed future exploitation mechanism is not actually present in the model.

Human Action Required: NONE.
