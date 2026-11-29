# THOTH SYNTHESIS AUDIT — FROM BLACKWELL ORDER TO ACTIVE INFERENCE IN PLASTIC SYSTEMS

Date: 2026-10-04
Owner: THOTH
Status: NON-CANONICAL / PURE RESEARCH SYNTHESIS
Purpose: audit and correct the integrated synthesis before treating it as a reusable research kernel.

---

# 0. OVERALL JUDGMENT

The proposed synthesis is structurally valuable.

However:

STRUCTURAL ANALOGY
!=
FORMAL EQUIVALENCE.

The reliable common backbone is:

1. multiple latent possibilities are observationally grouped;
2. admissible probes / decision tasks determine which distinctions matter;
3. a partial order may fail to provide a unique canonical fusion;
4. an external criterion can select among incomparable possibilities;
5. active probing refines an observational equivalence class;
6. physical cost constrains how aggressively that refinement may occur.

This is the valid bridge.

---

# 1. BLACKWELL PAIR — CORRECTION OF U0 / U1

Fixed sources:

E1:
P(A|theta)=(0.9,0.1,0.1)

E2:
P(C|theta)=(0.1,0.9,0.1)

Let:

t_theta=P(A,C|theta).

## U0

U0 used:

t=(0,0,0).

Thus:

P(A,C|theta)=0

for all theta.

## U1

U1 used the MAXIMAL feasible coincidence:

t=(0.1,0.1,0.1).

This is NOT conditional independence.

The conditionally independent coupling is instead:

t_ind
=
p_theta q_theta
=
(0.09,0.09,0.01).

Therefore any synthesis calling U1 "conditional independence" is incorrect.

Previously proved:

- U0 and U1 are common upper bounds;
- U0 and U1 are Blackwell-incomparable;
- each is a minimal common upper bound;
- therefore E1,E2 have no least upper bound.

This finite proof remains valid.

---

# 2. DECISION THEORY — WHAT INCOMPARABILITY ACTUALLY GIVES

For Blackwell-incomparable experiments,
there is no universal decision-theoretic dominance.

For our pair U0,U1 we explicitly constructed different 0-1 decision tasks such that:

one task favors U1,

another favors U0.

Therefore:

BEST EXPERIMENT
IS LOSS / TASK RELATIVE
WHEN BLACKWELL DOMINANCE FAILS.

But the following stronger labels are NOT yet established:

- U0 is generally "safety-critical";
- U1 is generally "unbiased";
- U1 is the default min-information fusion.

Those require specifying actual loss functions, priors, and design criteria.

Do not attach semantic roles to U0/U1 without proof.

---

# 3. PID — IMPORTANT SCOPE CORRECTION

For BROJA-style PID,
shared and unique information are designed to depend only on the two target-source marginals:

P(theta,X1),
P(theta,X2).

Therefore changing only the source-source coupling can leave BROJA redundancy / unique terms fixed while changing synergy.

This was demonstrated numerically for U0 and U1.

However:

"MARGINALS FIX REDUNDANCY AND UNIQUES"

is NOT a universal statement for all PID proposals.

It is formulation-dependent.

Also:

DIFFERENT SYNERGY
does NOT by itself CAUSE
THE FAILURE OF A BLACKWELL LUB.

Safer statement:

The same degrees of freedom in joint coupling that alter joint information structure can also produce inequivalent common upper bounds.

Our example shows these phenomena coexist and interact.

It does not prove a general theorem:

NO LUB <=> SYNERGY VARIABILITY.

---

# 4. UNION INFORMATION VS ORDER-THEORETIC JOIN

A crucial distinction remains:

BLACKWELL LUB
=
a least channel under the Blackwell partial order.

BLACKWELL / PID UNION INFORMATION
=
a scalar optimization:

inf_Q I(Q;theta)

subject to every source being Blackwell-below Q.

A scalar infimum can exist even when no order-theoretic least upper-bound channel exists.

Thus:

NO CANONICAL JOIN
DOES NOT MEAN
NO OPTIMIZATION-BASED UNION VALUE.

The criterion supplies an extra selection principle that the partial order lacks.

---

# 5. ELASTIC-PLASTIC MODEL — VARIABLE CORRECTIONS

Established minimal model:

q:
generalized displacement / strain-like controlled coordinate.

p:
plastic offset / plastic strain-like internal variable.

F:
generalized force / stress-like response.

Elastic relation:

F=K(q-p)

with:

|F|<=F_y.

Calling q itself "stress" is inconsistent with this constitutive form.

Also:

p is NOT, by itself, kinematic hardening.

Kinematic hardening would require a translated yield surface in stress/force space,
typically via a back-stress variable.

Here p shifts the elastic reference configuration.

---

# 6. OBSERVATION MODEL CHANGES THE ACTIVE-PROBE PROBLEM

This is the most important correction.

If ABSOLUTE FORCE F is measured,
then at q=0:

F=-Kp.

Hence:

p=-F/K.

In the noiseless known-K model,
p is already identifiable without active probing.

Therefore the statement:

"inside the elastic range there is zero epistemic gain"

is false for an absolute-force sensor.

It is valid only under a restricted observation model, such as:

- yield-onset only;
- geometry only;
- force increment only;
- biased/unknown force baseline;
- noisy/partially observed force with nuisance parameters.

Thus:

HIDDENNESS
IS RELATIVE TO
THE OBSERVER INTERFACE.

---

# 7. DISCRETE THREE-STATE PROBE — CORRECT INTERPRETATION

For:

p in {-1,0,+1}

at:

q=0,

the three states are already associated with different residual force values if absolute F is observable.

Therefore an infinitesimal two-sided yield test is NOT universally the minimal probe.

Under a YIELD-ONSET-ONLY sensor:

- p=-1 sits at the positive yield boundary;
- p=+1 sits at the negative yield boundary;
- p=0 lies strictly inside the elastic domain.

Then directional infinitesimal probing can distinguish boundary states in an ideal limit.

But for any finite epsilon,
probing outward from a boundary creates a finite plastic increment.

Thus:

ZERO DAMAGE

is an ideal epsilon->0 limit,
not a finite-resolution experimental fact.

---

# 8. CONTINUOUS p — CORRECT YIELD THRESHOLDS

For:

p in [-1,1]

and:

q_y=F_y/K,

positive yield occurs at:

q_plus=p+q_y.

Negative yield occurs at:

q_minus=p-q_y.

For normalized:

q_y=1:

q_plus=p+1,
q_minus=p-1.

Therefore:

"Delta q = 1+p"

is only the positive-yield branch.

A full design is two-sided and actuator-range dependent.

With q restricted to [-1,1]:

positive sweep can expose only p<=0.

negative sweep can expose only p>=0.

Thus sequential/adaptive probing matters.

---

# 9. CONTINUOUS STATE CHANGES CLASSIFICATION INTO ESTIMATION

Finite hidden state:

Which class?

Continuous hidden state:

To what precision?

Therefore the design requires:
- noise model;
- target resolution;
- confidence level;
- control resolution;
- damage budget.

Examples:

Var[p0|Y]<=delta^2

or:

P(|p0-p_hat|<=delta)>=1-alpha.

Without these,
"minimal probe" is undefined.

---

# 10. PLASTIC DAMAGE / WORK CORRECTION

Plastic strain accumulation:

integral |pdot| dt

is not generally plastic WORK.

For ideal perfectly plastic yield magnitude F_y:

D_pl
=
integral F_y |pdot| dt.

Only under normalized:

F_y=1

do these quantities coincide numerically.

Thus the optimal-control objective should preserve units and physical meaning.

---

# 11. OPTIMAL CONTROL FORMULATION

Scientific target:

initial memory state p0.

Current physical state after probing:

p_t.

These must be separated because destructive probing may alter p.

A clean Bayesian design objective is:

pi*
=
argmax_pi
[
I(p0;Y^pi)
-
beta_D E[D_pl]
-
beta_U E[C_u]
-
beta_T E[T]
].

Equivalent cost form:

J(pi)
=
lambda_D E[D_pl]
+
lambda_U E[C_u]
+
lambda_T E[T]
+
lambda_R E[R(b_T)].

This is the correct general information-vs-damage structure.

"Touch-and-stop" is an ideal limiting policy when:
- yield onset is the informative event;
- detection has negligible delay/noise;
- continuous control is available;
- the cost favors zero overshoot.

It is NOT a general theorem of the continuous problem.

---

# 12. ACTIVE INFERENCE — SIGN / INTERPRETATION CORRECTION

Expected Free Energy can be decomposed in equivalent forms involving:
- epistemic value / expected information gain;
- pragmatic value through prior preferences;
or:
- risk relative to preferred outcomes;
- ambiguity.

Schematic useful form:

G(pi)
approximately
=
- EpistemicValue(pi)
+
PreferenceRisk(pi)
+
Ambiguity(pi).

Therefore:

MORE information gain
tends to LOWER G.

MORE predicted damage,
if encoded as strongly dispreferred outcomes,
tends to RAISE G.

Thus the flowchart labels:

"max epistemic gain -> high EFE"

and:

"deep plastic damage -> reduced EFE"

have the optimization direction reversed.

Correct qualitative direction:

high epistemic value:
good / decreases G.

high preference violation / damage:
bad / increases G.

---

# 13. DAMAGE IS NOT AUTOMATICALLY A KL TERM

A term such as:

KL(q(o|pi) || P*(o))

is a risk/divergence between predicted and preferred outcomes.

It becomes a plastic-damage penalty only if:

P*(o)

is explicitly defined so that high-damage outcomes have low prior preference.

For example:

P*(o)
proportional to
exp[-lambda_D D_pl(o)].

Then the preference structure encodes the cost of damage.

Without this modeling step:

KL
!=
PLASTIC DISSIPATION.

---

# 14. PSR / CAUSAL-STATE CONNECTION — VALID BUT NEEDS MINIMALITY PROOF

The working statement:

INTERNAL STATE
=
COMPRESSED PREDICTIVELY RELEVANT HISTORY

is strongly aligned with:
- sufficient predictive states;
- Predictive State Representations;
- causal states in computational mechanics.

But calling p the MINIMAL sufficient statistic requires proof.

For a controlled system, a natural equivalence relation over histories is:

h1 ~ h2

iff:

P(Y_future | h1, pi)
=
P(Y_future | h2, pi)

for every admissible future policy pi.

If (q,p) preserves all such future response distributions,
it is predictively sufficient.

To claim MINIMALITY,
one must additionally prove no coarser state representation preserves them all.

Thus:

PREDICTIVELY SUFFICIENT
!= automatically
MINIMAL CAUSAL STATE.

---

# 15. THE TRUE CROSS-DOMAIN BRIDGE

Do not claim:

BLACKWELL ORDER
=
PID
=
PLASTICITY
=
ACTIVE INFERENCE.

The real bridge is structural:

## Stage A — observational quotient

Different underlying possibilities can appear equivalent under the current observer.

## Stage B — no universal ordering / selection

The available possibilities may be:
- incomparable;
- non-identifiable;
- non-canonically fuseable.

## Stage C — external criterion

A task/loss/preference chooses which distinctions matter.

## Stage D — active refinement

A controlled probe creates observations that split the current equivalence class.

## Stage E — cost-constrained refinement

The probe itself has:
- damage;
- effort;
- time;
- irreversibility.

Thus the scientific kernel is:

UNCERTAINTY / INCOMPARABILITY
+
TASK OR PREFERENCE
+
ACTIVE PROBE
+
COST
->
OBJECTIVE-RELATIVE REFINEMENT.

---

# H185 — CANONICAL STRUCTURE ENDS WHERE THE TASK BEGINS

If the mathematical order supplies no unique least fusion,
or the passive observation supplies no unique hidden state,
an external objective can select a useful continuation.

But that continuation is:
criterion-relative,
not a newly discovered universal order.

---

# H186 — ACTIVE EXPERIMENTS ARE PHYSICAL REFINEMENT OPERATORS

A passive observation induces a quotient over hidden states.

An active probe can split that quotient.

The quality of the probe is evaluated relative to:
- which distinction matters;
- measurement noise;
- physical cost;
- damage;
- available actions.

Thus active experimental design is not merely "more sensing".

It is deliberate refinement of an equivalence class.

---

# H187 — INFORMATION FUSION AND MATERIAL IDENTIFICATION SHARE A FORM, NOT YET AN ISOMORPHISM

Blackwell fusion and hidden-state material probing both involve:
- partial distinguishability;
- task-relative value;
- nontrivial observer classes.

This supports a common research language.

It does NOT yet establish a theorem mapping one problem exactly onto the other.

The next rigorous step should search for such a mapping or prove its limits.

---

# NEXT EXACT KNOT

Use the frozen continuous material model:

p0 ~ Uniform[-1,1]
q in [-1,1]
K=F_y=1
yield-onset-only sensor
finite step delta_q
damage penalty beta.

Derive:

1. posterior update under positive/negative no-yield and yield events;
2. expected information gain of each candidate action;
3. expected plastic damage;
4. optimal first action;
5. adaptive sequential policy;
6. Pareto frontier:
   estimation precision vs travel vs damage.

After solving this,
compare the induced experiment ordering to Blackwell dominance.

Question:

DOES THE SAFE-PROBE POLICY FAMILY ITSELF FORM A PARTIAL ORDER OF EXPERIMENTS,
AND WHEN ARE TWO PROBES BLACKWELL-COMPARABLE?

This is the first candidate for a genuine formal bridge between the Blackwell thread and the plasticity thread.

No broader analogy until this is solved.
