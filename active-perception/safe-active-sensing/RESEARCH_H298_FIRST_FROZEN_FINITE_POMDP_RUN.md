# THOTH — H298 FIRST FROZEN FINITE POMDP RUN

Date: 2026-10-06
Status: FIRST NUMERICAL RUN / PRE-REGISTERED EXPECTATIONS CONSUMED
Pre-run freeze:
RESEARCH_H298_PRERUN_NOISE_PREDICTIONS.md
@ 4788b2d234a7521725cc3d2b2a0c6c43a3a1d311

Originality: NONE CLAIMED
Human Action Required: NONE

## 0. Important scope

This is the FIRST SMALL FINITE POMDP, not a constitutive-mechanics validation.

To keep the run finite and exact in its observation alphabet, the first analog channel is represented by a 3-symbol channel with an explicit garbling parameter g, rather than a continuous Gaussian channel.

This is deliberate:
- g=0: clean analog channel;
- g=1: analog symbol fully randomized;
- increasing g is an explicit garbling of the clean channel.

Therefore this run tests the pre-registered Blackwell/noise logic cleanly.

A continuous Gaussian version remains a later robustness check.

Belief simplex evaluation grid:
66 initial beliefs with spacing 0.1 over Delta^2.

Initial physical state:
X=INTACT.

Target:
C in {c1,c2,c3}.

Physical state:
X in {INTACT, PARTIAL, ERASED}.

Actions:
LOW, HIGH, CLAMP, STOP.

Reward:
incremental information about C
minus
0.8 * expected damage
plus
Bellman continuation value.

Horizons:
H=1,2,3.

---

# 1. Frozen toy parameters

## LOW

No state alteration.

Observation A in {1,2,3}.

Channel:
diagonal 0.50,
off-diagonal 0.25.

Damage:
0.

## HIGH analog channel

Clean base:
diagonal 0.80,
off-diagonal 0.10.

Garbling:
P_g(A|C)
=
(1-g) P_0(A|C)
+
g * Uniform(A).

## HIGH failure channel

For INTACT specimen:

P(H=1|c1)=0.15
P(H=1|c2)=0.50
P(H=1|c3)=0.85.

For PARTIAL:

0.30, 0.65, 0.95.

Failure transition:
INTACT -> PARTIAL,
PARTIAL -> ERASED.

Failure damage:
0.45.

For N1:
H observed exactly for all g.

For N2:
H observation is flipped with probability g/2.
Thus at g=1 the observed H is independent of the true H.

## CLAMP

Strong 3-symbol class observation:
diagonal 0.95,
off-diagonal 0.025.

Physical state:
-> ERASED.

Damage:
0.50.

This strong CLAMP channel was chosen so CLAMP is genuinely competitive rather than trivially dominated by HIGH.

---

# 2. Pre-run prediction P1 — greedy information myopia

RESULT: SUPPORTED IN A SHARPER FORM, BUT NOT WITH THE EXPECTED LOW-SENSE WINNER.

At the uniform initial belief and clean N1 channel g=0:

H=1 values:

LOW   = 0.084963
HIGH  = 0.622546
CLAMP = 0.848566

So the greedy one-step policy chooses:

CLAMP.

At H=2:

LOW   = 0.860615
HIGH  = 0.872344
CLAMP = 0.860615

The optimal action flips to:

HIGH.

At H=3:

LOW   = 0.902715
HIGH  = 0.935669
CLAMP = 0.872535

HIGH remains optimal.

Thus:

GREEDY CLAMP
is overturned by
LONGER-HORIZON HIGH.

The pre-run intuition that option preservation can defeat greedy immediate information is supported.

But the specific prediction that LOW would be the winner is NOT supported at the clean uniform belief.

### Exact H=2 decomposition at uniform belief

LOW:
immediate information = 0.084963
expected damage = 0
immediate net = 0.084963
continuation = 0.775652
total = 0.860615

HIGH:
immediate information = 0.802546
expected damage = 0.225
immediate net = 0.622546
continuation = 0.249798
total = 0.872344

CLAMP:
immediate information = 1.248566
expected damage = 0.500
immediate net = 0.848566
continuation = 0.012049
total = 0.860615

This is a clean option-value witness:

CLAMP wins immediately,
but destroys almost all continuation value.

HIGH accepts a lower immediate reward and wins H=2 because it preserves enough future value.

---

# 3. H306 — failure probability 1/2 is not enough

At uniform prior with INTACT specimen:

failure probabilities:
(0.15,0.50,0.85).

Marginal:

P(H=1)=0.50.

But here the event is also class-discriminative.

Exact mutual information:

I(C;H)
≈
0.260106 bits.

This is a positive diagnostic failure event.

The pre-run correction stands:

P(H=1)=1/2
alone is not the reason.

The information comes from class-dependent hazard.

---

# 4. N1 — analog garbling only, exact H retained

Counts over the 66-point initial belief grid.

Columns:
g | H | LOW | HIGH | CLAMP | STOP

g=0:
H1:  3 | 14 | 46 | 3
H2:  5 | 44 | 14 | 3
H3: 11 | 45 |  7 | 3

g=.25:
H1:  4 |  4 | 55 | 3
H2: 13 | 15 | 35 | 3
H3: 25 | 18 | 20 | 3

g=.50:
H1:  5 |  2 | 56 | 3
H2: 15 |  6 | 42 | 3
H3: 31 |  5 | 27 | 3

g=.75:
H1:  5 |  2 | 56 | 3
H2: 16 |  3 | 44 | 3
H3: 30 |  3 | 30 | 3

g=1:
H1:  5 |  1 | 57 | 3
H2: 16 |  3 | 44 | 3
H3: 30 |  2 | 31 | 3

### N1 verdict

The pre-registered main prediction survives:

HIGH region shrinks strongly as its analog channel is garbled.

But HIGH does NOT vanish at g=1.

Residual HIGH points survive because exact H remains an informative active binary failure channel.

This directly supports H308 in this toy.

---

# 5. N2 — analog garbling plus failure-observation corruption

Counts:

g=0:
H1:  3 | 14 | 46 | 3
H2:  5 | 44 | 14 | 3
H3: 11 | 45 |  7 | 3

g=.25:
H1:  4 |  3 | 56 | 3
H2: 14 |  9 | 40 | 3
H3: 31 |  7 | 25 | 3

g=.50:
H1:  6 |  0 | 57 | 3
H2: 18 |  0 | 45 | 3
H3: 30 |  0 | 33 | 3

g=.75 and g=1:
HIGH remains 0 for H=1,2,3 in this grid.

### N2 verdict

The stronger pre-run expectation is supported in this toy:

when both HIGH information channels are sufficiently degraded while its physical risk remains, HIGH disappears from the tested initial-belief grid.

But do NOT generalize the numerical threshold g=.5.
It is parameter-specific.

---

# 6. P3 — archipelago / topology

The pre-run note explicitly refused to assume an archipelago.

Observed HIGH connected-component counts on the triangular 0.1 grid:

N1:
g=0:
H1 -> 2 components
H2 -> 1
H3 -> 1

for all tested g>0:
the surviving HIGH set was one connected component whenever nonempty.

N2:
same at g=0;
one component at g=.25;
zero after HIGH disappears.

Therefore:

NO GENERAL ARCHIPELAGO APPEARED IN THIS FIRST TOY.

The distinction:

REGION AREA != REGION TOPOLOGY

remains correct.

But this parameterization did not generate the proposed fragmentation pattern.

No post-hoc rescue.

---

# 7. P4 — horizon effect

The original "phase transition / exponential LOW expansion" wording was rejected before the run.

The weaker horizon effect is visible.

Examples:

N1, g=.5:

LOW count:
H1=5
H2=15
H3=31.

N1, g=.25:

LOW:
4 -> 13 -> 25.

So longer horizon can strongly increase LOW territory.

But this is NOT a universal monotone law.

At clean g=0, horizon also dramatically increases HIGH territory:

HIGH:
14 -> 44 -> 45,

while CLAMP collapses:

46 -> 14 -> 7.

Interpretation:

more horizon rewards preservation of future access,
but the preserving action need not be LOW.
At clean sensing, HIGH is informative enough and not destructive enough to capture that option value.

Thus the better statement is:

LONGER HORIZON CAN SHIFT POLICY AWAY FROM TERMINAL DESTRUCTIVE CLAMPING TOWARD ACTIONS THAT PRESERVE EXPLOITABLE FUTURE ACCESS.

Which preserving action wins is model-dependent.

---

# 8. Corner behavior

STOP is selected at exactly the three pure-belief vertices in the 0.1 grid.

So the correction made before the run was right in this reward model:

certainty corners are not automatically CLAMP territory.

No information remains to buy there, while damage remains costly.

---

# 9. What was falsified / narrowed

FALSIFIED OR NOT OBSERVED:

- "LOW must replace greedy CLAMP at longer horizon" — too specific.
  HIGH replaces it at the clean uniform belief.

- "HIGH islands should proliferate under noise" — not observed here.

- "H=2 to H=3 is a phase transition / exponential expansion" — rejected before run and not needed.

SUPPORTED IN THIS TOY:

- greedy immediate information can choose destructive CLAMP too early;
- continuation value can reverse the choice;
- exact failure/no-failure remains useful after analog HIGH information is fully garbled;
- degrading both HIGH channels can eliminate HIGH;
- longer horizon can strongly favor future-access-preserving actions;
- certainty vertices favor STOP under pure information-minus-damage utility.

---

# 10. New exact lesson

The cleanest numerical result is not the shape of the simplex.

It is the decomposition at the uniform belief:

CLAMP:
0.848566 immediate
+
0.012049 continuation

versus

HIGH:
0.622546 immediate
+
0.249798 continuation.

This is the first finite computational witness in this route where:

MYOPIC BEST ACTION
!=
BELLMAN BEST ACTION

because an irreversible action destroys future experimental value.

Call this:

H309 — OPTION-VALUE REVERSAL WITNESS.

Bounded claim only:
true in the frozen toy parameterization.

---

# 11. Next falsification

Do NOT tune parameters to manufacture prettier islands.

Next:
1. preserve this frozen model;
2. test finer belief grids for geometry only;
3. replace ternary garbling with a Gaussian analog channel;
4. vary damage weight and hazard discrimination systematically;
5. test whether H309 survives an open parameter region rather than a single point;
6. search for a counterexample where increasing horizon makes a MORE destructive action optimal because future exploitation of its information dominates.

Human Action Required: NONE.
