# THOTH — REVERSE REVERSAL PRE-RUN MODEL AUDIT

Date: 2026-10-06
Status: MODEL-SEMANTICS AUDIT / PRE-RUN FREEZE
Parent:
RESEARCH_H309_OPEN_REGION_ROBUSTNESS.md
@ 7e9171be7cf0c5fca8542ed9d3aff264b2585e8d

Originality: NONE CLAIMED
Human Action Required: NONE

## 0. The proposed question

Can increasing planning horizon make a MORE destructive early action optimal?

Candidate narrative:

H=1 -> LOW
H=2 or H=3 -> CLAMP

because early destructive revelation enables valuable later exploitation.

This narrative is plausible in some POMDPs.

It is NOT yet a prediction of the current frozen H298/H309 toy.

---

# 1. First correction: exploitation is absent from the frozen objective

The frozen toy reward is:

incremental information about C
minus
lambda_D * expected damage
plus Bellman continuation.

Actions are:

LOW, HIGH, CLAMP, STOP.

There is no downstream class-dependent exploitation action and no reward for making a correct class-specific operational decision.

Therefore:

"CLAMP becomes worthwhile because its revelation can be exploited later"

cannot be the causal explanation inside the current model.

To test OPTION VALUE OF EARLY REVELATION in that sense, the model must be extended explicitly rather than obtained by parameter tuning.

Minimal extension:

ACT_1, ACT_2, ACT_3

with class-dependent utility, for example:

R(ACT_k,C=c_k)=+R_correct
R(ACT_k,C!=c_k)=-R_wrong.

Then early information can change future action utility.

This is a NEW MODEL, not a parameter sweep of the frozen H309 model.

---

# 2. Second correction: PWLC is a belief-space theorem, not a generic parameter-space theorem

For a standard finite-horizon finite POMDP with fixed transition/observation model and linear rewards, the value function is piecewise-linear and convex in the BELIEF state.

That does not imply that Q is piecewise-linear/convex in arbitrary physical/channel parameters theta.

For H309 open-set robustness, only continuity in theta was required.

Keep the proof:

strict interior inequalities + continuity -> open neighborhood.

Do not overclaim generic PWLC structure in theta.

---

# 3. Important semantic audit of ERASED

Current reproducibility script:

h309_robustness_sweep.py
@ f7c35b759a1fcae95acdb6be2d9bb0dde71cd607

contains:

q = {"STOP": 0.0, "LOW": mi(p, LOW)}
if x == "E":
    return q

Therefore LOW remains class-informative even when X=ERASED.

This is mathematically valid if:

C is an immutable latent class that LOW can still sense independently of the erased material-memory state.

But it is NOT consistent with the stronger verbal interpretation:

"ERASED means no future specimen-based information about C remains."

So before using this toy to reason about destructive revelation versus preservation, choose the semantics explicitly.

Two legitimate models:

A. CLASS-SURVIVES-ERASURE
- X memory is erased;
- C remains physically observable through LOW;
- CLAMP destroys one carrier/state but not all class information.

B. SPECIMEN-INFORMATION-ERASURE
- after X=ERASED, all specimen-based LOW/HIGH channels collapse to class-independent noise or become unavailable;
- only already externalized record remains informative.

H309 numerical result remains a result of the frozen model as implemented.

Its physical-language interpretation must respect model A unless the implementation is changed and re-run as model B.

---

# 4. Can reverse reversal occur in the frozen information-only model?

Do not assume yes.

A longer horizon can favor an early informative action when its posterior enables better future EXPERIMENT SELECTION.

But for terminal CLAMP specifically, if CLAMP truly removes all future specimen information and reward is only non-double-counted incremental information minus damage, then extra horizon gives CLAMP no special future exploitation dividend.

In the strict specimen-erasure semantics, the continuation after CLAMP is zero except STOP/external non-specimen actions.

Then:

Q_H(CLAMP)
=
immediate information
-
damage

for all larger H.

Other nonterminal actions weakly gain continuation opportunities.

Under those conditions, horizon alone cannot make CLAMP newly win by an "early revelation" mechanism.

This is a structural anti-hypothesis.

If a LOW@H1 -> CLAMP@H2 result appears under those conditions, inspect:
- reward double counting;
- hidden post-CLAMP information channels;
- horizon-dependent terminal reward;
- action availability changes;
- or a coding/model-semantics error.

---

# 5. Minimal clean experiment for genuine early-revelation option value

Introduce an exploitation stage explicitly.

State:
C in {c1,c2,c3}
X in {INTACT,PARTIAL,ERASED}

Diagnostic actions:
LOW, HIGH, CLAMP

Decision actions:
ACT_1, ACT_2, ACT_3

STOP remains available.

Exploit reward:
correct class -> +R
wrong class -> -L

Optional physical viability:
if exploitation requires an intact specimen, multiply reward by viability v(X).
This creates a genuine conflict:

revelation benefit
versus
destruction of the thing to be exploited.

That is scientifically more interesting than granting exploitation reward independent of whether CLAMP destroyed the usable specimen.

Bellman term:

Q_diag(b,X,a)
=
I(C;Y_a|b)
-
lambda_D E[D_a]
+
E[V_{h-1}(b',X')].

Q_exploit(b,X,ACT_k)
=
v(X) * [b_k R - (1-b_k)L].

Now a reverse reversal has a clean meaning.

---

# 6. Parameters to pressure BEFORE running

Do not tune post hoc. Pre-register directional predictions.

To favor H=1 LOW but H>=2 destructive revelation:

1. LOW information:
moderate, not zero.
It must beat destructive sensing on one-step net utility.

2. Destructive diagnostic information:
high.
CLAMP/HIGH must sharply reduce decision uncertainty.

3. Damage weight:
intermediate.
Too low -> destructive action already wins H=1.
Too high -> destructive action never wins.

4. Exploitation reward R:
high enough that certainty has future economic/task value.

5. Wrong-action loss L:
high enough that residual ambiguity after LOW matters.

6. Viability after destruction v(ERASED):
critical.
If zero, a fully destructive CLAMP cannot help an exploitation action that needs the specimen.
If exploitation concerns an external decision that does not need the specimen, v(ERASED) may legitimately be 1.

7. Horizon:
must leave at least one step after diagnosis for exploitation.
Otherwise there is no early-revelation option value.

Expected Goldilocks region:

one-step:
LOW > destructive diagnostic

multi-step:
destructive diagnostic + future correct exploitation
>
LOW + future uncertain exploitation.

---

# 7. Stronger scientific design: two reverse-reversal models

Run both, do not blur them.

RR-A — EXTERNAL DECISION
The specimen may be destroyed, but the learned class is used to make a decision elsewhere.
Set v(ERASED)=1.

Question:
Can future decision value rationally pay for destructive diagnosis?

RR-B — SAME-SPECIMEN DECISION
The later reward requires the same specimen to remain usable.
Set v(INTACT)=1, v(PARTIAL) in (0,1), v(ERASED)=0.

Question:
Does destructive revelation defeat itself by destroying the substrate needed for exploitation?

Prediction:
RR-A should admit reverse-reversal regions more readily than RR-B.

This comparison separates:
OPTION VALUE OF EARLY REVELATION
from
OPTION VALUE OF PRESERVING THE OBJECT OF ACTION.

---

# 8. Pre-run falsification conditions

The proposed mechanism fails if:

- destructive diagnosis wins already at H=1;
- destructive diagnosis never wins at longer horizon;
- the reversal disappears when information rewards are not double counted;
- the result depends on allowing informative sensing from an allegedly information-erased specimen;
- or the longer-horizon advantage is caused by an unrelated horizon-dependent reward artifact.

---

# 9. Bounded conclusion

Do NOT pressure the existing H309 parameters to manufacture the desired story.

First fix the semantic question:

WHAT SURVIVES "ERASURE"?

Then distinguish:

A) adaptive future experiment value in the existing information-only model;

from

B) genuine future exploitation value in an explicitly extended POMDP.

The cleanest next run is RR-A vs RR-B with predictions frozen before computation.

Human Action Required: NONE.
