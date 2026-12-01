# THOTH OPEN RESEARCH — CONTINUOUS HIDDEN STATE, SAFE ACTIVE PROBING, AND ACTIVE INFERENCE

Date: 2026-10-04
Owner: THOTH
Status: NON-CANONICAL / PURE MATHEMATICAL-PHYSICAL RESEARCH

## Trigger

Human Authority proposed extending the hidden plastic-offset state from:

p in {-1,0,+1}

to:

p in [-1,1],

and asked for:
- minimal active-probe design;
- optimal-control formulation minimizing plastic damage while maximizing estimation accuracy;
- connection to Predictive State Representations / causal states;
- Active Inference / Expected Free Energy.

This note preserves the valuable direction while correcting several model-level ambiguities.

---

# 0. FIRST CRITICAL CORRECTION — THE PROBLEM DEPENDS ON THE OBSERVATION MODEL

Model:

F = K(q-p)

inside the elastic domain, with:

|F| <= F_y.

Let:

q_y = F_y/K.

If ABSOLUTE FORCE F is observable at the current configuration q=0, then:

F(0) = -Kp

for every p inside the elastic domain.

Therefore:

p = -F(0)/K.

In the noiseless case:
NO ACTIVE PROBE IS NEEDED.

This is fundamental.

The hidden-state problem becomes nontrivial only if the observer does NOT have direct access to absolute residual force.

Possible nontrivial observation models:

A. geometry-only observation until a probe is applied;
B. only force CHANGE Delta F is measurable, not baseline residual force;
C. only yield/no-yield or yield-onset event is measured;
D. force measurement is noisy / biased / K unknown;
E. p is embedded in a larger model with additional unknown parameters.

Thus:

ACTIVE PROBE DESIGN
IS OBSERVATION-MODEL DEPENDENT.

---

# 1. SECOND CORRECTION — VARIABLE MEANING

In the established THOTH model:

q = displacement / strain-like controlled coordinate.

F = force / stress-like response.

Calling q itself "stress" creates a mechanics inconsistency.

We retain:

q = generalized displacement / strain coordinate.

F = conjugate force / stress coordinate.

---

# 2. THIRD CORRECTION — p IS PLASTIC OFFSET, NOT KINEMATIC HARDENING

For ideal 1D elastic-perfectly-plastic material:

F = K(q-p)

with:

|F| <= F_y.

Here p is a plastic strain / plastic offset / shifted elastic reference configuration.

The yield surface in FORCE/STRESS space remains:

[-F_y,+F_y].

That is NOT kinematic hardening.

Kinematic hardening would require an additional back-stress variable alpha and a translated criterion such as:

|F-alpha| <= F_y.

So:

PLASTIC OFFSET
!=
YIELD-SURFACE TRANSLATION.

---

# 3. CONTINUOUS ELASTIC-PERFECTLY-PLASTIC MODEL

Use:

state:
x_t = (q_t,p_t)

control:
u_t = qdot_t.

Elastic energy:

psi(q,p)
=
(1/2) K(q-p)^2.

Force:

F
=
partial psi / partial q
=
K(q-p).

Yield function:

f(F)
=
|F|-F_y
<=0.

Associative 1D plastic flow:

pdot
=
lambda_dot sign(F),

with:

lambda_dot >=0,
f(F)<=0,
lambda_dot f(F)=0,

plus the standard loading/consistency condition during active yielding.

Plastic dissipation:

D_pl
=
integral F_y |pdot| dt.

For normalized:

K=1,
F_y=1,

we have:

q_y=1.

---

# 4. CONTINUOUS p CHANGES CLASSIFICATION INTO ESTIMATION

Discrete case:

p in {-1,0,+1}

can be posed as finite classification.

Continuous case:

p0 in [-1,1]

requires estimation to a specified resolution.

Therefore "perfect identification" needs a definition.

Examples:

posterior variance:
Var[p0 | Y] <= delta^2.

credible interval:
P(|p0-p_hat|<=delta | Y) >= 1-alpha.

entropy:
H[p0|Y] <= H_target.

Without a resolution/noise criterion,
"minimal probe" is not well posed.

---

# 5. YIELD-ONSET OBSERVATION MODEL

Assume:
- absolute residual force is NOT observable;
- we can detect the onset of yield;
- pre-yield loading is effectively nondestructive.

For an unchanged initial hidden state p0:

positive-yield threshold:

q_plus(p0)
=
p0 + q_y.

negative-yield threshold:

q_minus(p0)
=
p0 - q_y.

With normalized q_y=1:

q_plus=p0+1
q_minus=p0-1.

Thus exact observation of either reachable threshold identifies:

p0 = q_plus-1

or:

p0 = q_minus+1.

This is the continuous analogue of state discrimination.

---

# 6. IDEAL TOUCH-AND-STOP LIMIT

Suppose:
- q can be varied continuously;
- yield onset can be detected with zero delay and zero noise;
- the actuator can stop exactly at the boundary.

Then a monotone approach to yield can identify p0 with arbitrarily small plastic dissipation.

At the exact boundary:

D_pl = 0

in the ideal mathematical limit.

This supports the qualitative "touch-and-stop" idea.

But it is a singular idealization.

With:
- finite step size;
- sensor noise;
- detection delay;
- actuator inertia;

overshoot occurs,
so:

D_pl > 0.

Thus the real problem is a resolution-damage tradeoff.

---

# 7. BOUNDED q RANGE MATTERS

If:

p0 in [-1,1]
and
q_y=1,

then:

q_plus in [0,2]
q_minus in [-2,0].

If actuator range is only:

q in [-1,1],

a positive sweep can expose only states with:

p0<=0,

while a negative sweep can expose only states with:

p0>=0.

Thus a two-sided adaptive policy may be required.

Example noiseless logic:

1. sweep positive from 0 toward +1;
2. if yield occurs at q_plus<1:
   p0=q_plus-1 <=0;
3. if no yield by +1:
   infer p0>=0;
4. reverse and approach negative yield:
   p0=q_minus+1.

The optimal FIRST direction depends on:
- prior over p0;
- actuation/path cost;
- damage risk.

There is no universally optimal symmetric probe.

---

# 8. FULL FORCE OBSERVATION PRODUCES A DIFFERENT ANSWER

If:

y = F + noise

and K is known, then in the elastic regime:

y
=
K(q-p0)
+
noise.

Sensitivity:

partial E[y] / partial p0
=
-K.

For Gaussian noise variance sigma^2,
single-sample Fisher information is:

J_p
=
K^2/sigma^2,

independent of q
as long as the probe remains elastic.

Therefore:
moving toward yield gives no extra local information about p0 in this simple model.

It only adds damage risk.

Under this observation model,
the safest information-optimal action is:

DO NOT PROBE TOWARD YIELD.

Measure residual force accurately instead.

This demonstrates:

THE OPTIMAL ACTIVE PROBE IS SENSOR-DEPENDENT.

---

# 9. DIFFERENTIAL-FORCE / YIELD-ONLY OBSERVATION

If only:

Delta F

relative to the initial baseline is observable,
then inside the elastic domain:

Delta F
=
K Delta q,

which contains no p0 information.

The hidden state appears only when:
- yield occurs;
- a nonlinear boundary is crossed;
- or another history-dependent feature is activated.

This observation model recovers the intended active-probing problem.

It also explains why threshold probing is informative:
the threshold LOCATION depends on p0.

---

# 10. OPTIMAL CONTROL FORMULATION

Target:
estimate INITIAL memory state p0.

This distinction is crucial because plastic probing may CHANGE the current state p_t.

Let policy pi determine u(t)=qdot(t).

Observations:

Y^pi = {y_t}_{0:T}.

Posterior:

b_T(p0)
=
P(p0 | Y^pi, pi).

A direct Bayesian experimental-design objective is:

pi*
=
argmin_pi
E[
lambda_D D_pl(pi)
+
lambda_U integral_0^T u(t)^2 dt
+
lambda_T T
+
lambda_R R(b_T)
].

Possible terminal uncertainty R:

R(b_T)
=
Var[p0 | Y]

or:

H[p0 | Y].

Equivalent information-gain form:

pi*
=
argmax_pi
{
I(p0 ; Y^pi)
-
beta_D E[D_pl]
-
beta_U E[integral u^2 dt]
-
beta_T E[T]
}.

This is the clean minimal-probe problem.

---

# 11. SAFE-CONSTRAINT VERSION

Instead of assigning a finite cost to damage,
we can impose a hard/chance constraint:

P(
D_pl <= D_max
)
>=
1-alpha.

Then:

maximize:
I(p0;Y^pi)

subject to:
expected actuation budget,
time budget,
plastic-damage chance constraint.

This is often better when measurement damage is unacceptable.

---

# H180 — CONTINUOUS HIDDEN STATE REQUIRES A RESOLUTION TARGET

Finite-state discrimination asks:
"Which state?"

Continuous-state inference asks:
"To what precision?"

Therefore a minimal continuous probe is undefined until:
- observation noise;
- target error/resolution;
- confidence;
- damage budget

are specified.

---

# H181 — DESTRUCTIVE PROBING CREATES A TWO-STATE BOOKKEEPING PROBLEM

If the probe causes plastic flow:

p_t != p0.

But the scientific target may be:
the PRE-PROBE memory p0.

Therefore the generative model must track both:

p0 = initial latent memory to infer.

p_t = current material state altered by probing.

Failing to separate them can make the estimator "learn" the state it just created.

This is a major design constraint.

---

# 12. CONNECTION TO PSR / CAUSAL STATES

The phrase:

INTERNAL STATE
=
COMPRESSED PREDICTIVELY RELEVANT HISTORY

is conceptually aligned with:
- sufficient state descriptions;
- predictive-state representations;
- causal-state ideas in computational mechanics.

But the exact identification requires care.

For a passive stochastic process,
causal states are equivalence classes of past histories that induce the same conditional distribution over futures.

For a CONTROLLED system,
a natural action-conditioned equivalence is:

h1 ~ h2

iff

P(Y_future | h1, pi)
=
P(Y_future | h2, pi)

for every admissible future policy pi.

If (q,p) determines all future response distributions under every admissible probe,
then (q,p) is predictively sufficient.

Whether p is MINIMAL requires proving that no coarser statistic preserves all such future predictions.

Thus:

PREDICTIVE SUFFICIENCY
does not automatically imply
MINIMAL CAUSAL STATE.

---

# H182 — ACTIVE CAUSAL STATE MUST PRESERVE COUNTERFACTUAL RESPONSES TO ACTIONS

In controlled physics,
two histories should count as predictively equivalent only if they agree on future behavior under all relevant interventions.

This is stronger than agreement under one passive future.

Therefore active probing naturally connects hidden material state to controlled predictive representations.

---

# 13. ACTIVE INFERENCE FORMULATION

Let the generative model contain:

hidden state:
s_t=(p0,p_t,...)

known/control state:
q_t

action/policy:
pi={u_t}

observation:
y_t ~ P(y_t | q_t,p_t)

transition:
p_{t+1} ~ P(p_{t+1}|p_t,q_t,u_t)

with plasticity dynamics.

Encode preferred outcomes to penalize:
- plastic dissipation;
- excessive actuator effort;
- long experiment duration;
- unsafe states.

One convenient preference model is:

P*(o_{1:T},pi)
proportional to
exp[
-lambda_D D_pl
-lambda_U C_u
-lambda_T T
].

Then Expected Free Energy can be read schematically as:

G(pi)
≈
- I_Q(p0 ; Y_future | pi)
+
E_Q[
lambda_D D_pl
+
lambda_U C_u
+
lambda_T T
]
+
ambiguity / model terms.

So minimizing G favors policies that:
1. reduce uncertainty about hidden state;
2. avoid preferred-outcome violations such as plastic damage.

Important:

PLASTIC DISSIPATION IS NOT AUTOMATICALLY A KL TERM.

It becomes part of pragmatic/risk value only after prior preferences are defined to make high-damage outcomes unlikely.

Thus the supplied expression:

D_KL(q(o|a) || P(o))

cannot simply be labeled "plastic dissipation penalty"
without defining P(o) from a damage-based preference model.

---

# H183 — EXPECTED FREE ENERGY DOES NOT REMOVE THE DESIGN CHOICE

Active Inference unifies:
- epistemic value;
- pragmatic preferences.

But the experimenter still chooses:
- generative model;
- hidden state;
- observation model;
- prior preferences;
- precision.

Therefore it does not magically determine the correct probe.

A badly specified observation model gives a badly specified EFE.

---

# 14. CORRECTIONS TO THE SUPPLIED PYTHON SKETCH

The supplied simulation is useful as a conceptual scaffold but is not yet a valid Active Inference implementation.

## Issue 1 — weighted variance bug

NumPy:

np.var(..., weights=...)

is not a valid standard call.

Weighted variance should be computed manually:

mean = sum(w*p)
var  = sum(w*(p-mean)^2).

## Issue 2 — epistemic value is heuristic

This expression:

prob_yield * p_var * 100

is not expected information gain.

True epistemic value should evaluate expected posterior change, e.g.:

I(p0;Y|a)
=
H[P(p0)]
-
E_Y[H[P(p0|Y,a)]].

## Issue 3 — the probe changes p

The environment updates true p after yield.

But the belief model predicts observations from a static candidate p without propagating the same plastic transition.

This makes the generative model inconsistent exactly where the interesting physics happens.

## Issue 4 — target state ambiguity

The code does not distinguish:
- estimating initial p0;
- estimating current p_t after the probe modified it.

These are different inference problems.

## Issue 5 — observation makes p almost directly visible

Because update_beliefs uses absolute:

F_pred = clip(q-p,...),

an accurate force observation already carries direct information about p in the elastic range.

This undermines the claimed need to seek yield.

To study threshold-active-probing,
the observation model should instead use:
- yield event;
- differential response;
- biased/unknown baseline;
or another restriction.

## Issue 6 — dissipation units

For normalized F_y=1:

sum |dp|

can numerically equal ideal plastic dissipation.

In general:

D_pl
=
integral F_y |dp|,

so the force scale must be included.

---

# 15. A BETTER COMPUTATIONAL EXPERIMENT

Do not simulate full Active Inference first.

Stage 1:
Define observation model explicitly.

Recommended first case:

YIELD-ONSET SENSOR ONLY.

Stage 2:
Prior:

p0 ~ Uniform[-1,1].

Stage 3:
Controls:
bounded q increments.

Stage 4:
Bayesian posterior over p0.

Stage 5:
At every candidate action compute:

expected information gain:

EIG(a)
=
H[b]
-
E_y H[b'|a,y].

Damage cost:

E[D_pl|a].

Choose:

a*
=
argmax_a
[
EIG(a)
-
beta E[D_pl|a]
-
rho C(a)
].

Stage 6:
Stop when:
posterior credible interval <= desired delta.

This is a clean bridge from earlier THOTH EIG research to material-memory probing.

Only after this is validated should it be rewritten in full Active Inference / EFE notation.

---

# 16. DEEPER RESULT

The continuous extension reveals a new principle:

HIDDENNESS IS NOT AN INTRINSIC PROPERTY OF p.

It is relational:

HIDDENNESS
=
PROPERTY OF
(
STATE,
OBSERVATION MAP,
PROBE CLASS,
NOISE,
MODEL
).

The same p can be:
- directly observable to a force sensor;
- hidden to a geometry-only observer;
- threshold-identifiable to a yield detector;
- weakly identifiable under noisy measurements.

Thus:

HIDDEN STATE
IS OBSERVER-INTERFACE RELATIVE.

This directly connects to earlier:
OBSERVER-CLASS GEOMETRY.

---

# H184 — SENSOR DESIGN PRECEDES PROBE DESIGN

Before asking:
"Which action best reveals the hidden state?"

ask:
"What does the sensor already reveal?"

Otherwise an active experiment may be designed to discover information already present passively.

---

# CURRENT CLOSED/OPEN STATUS

CLOSED:
- continuous p turns classification into estimation;
- minimal probe requires an observation model and target resolution;
- full force observation can eliminate the need for active yield probing;
- yield-onset observation creates a genuine safe-threshold-search problem;
- optimal-control and EFE formulations can express information-vs-damage tradeoff;
- supplied simulation needs generative-model corrections.

OPEN NEXT KNOT:
derive the exact optimal sequential policy for:

p0 ~ Uniform[-1,1],
q in [-1,1],
yield-onset-only sensor,
finite displacement resolution delta_q,
plastic damage penalty beta.

Question:
Should the first sweep go positive, negative, or use adaptive posterior splitting,
and what is the information/damage Pareto frontier?

ONE MODEL.
ONE SENSOR.
ONE COST.
