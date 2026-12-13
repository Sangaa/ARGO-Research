# THOTH — H298 HARDENING: HAZARD IS A TRANSITION, OPTION VALUE IS A BELLMAN GAP

Date: 2026-10-06
Status: H298 REFORMULATED / TWO USER-PROPOSED MONSTERS ACCEPTED WITH CORRECTIONS
Originality: NONE CLAIMED
Parent: RESEARCH_NOISY_CLAMP_SOFT_COMB_AND_THREE_LEDGER_REPAIR.md
Human Action Required: NONE

## Executive judgment

Both proposed additions are real:
1. an attempted SENSE action can carry a risk of unintended state alteration;
2. an irreversible CLAMP can destroy future experimental opportunities.

But two mathematical corrections are essential:

A. the proposed "hazard rate" is generally a posterior predictive crossing probability, not automatically a Poisson hazard rate;

B. option value must not be subtracted as an extra penalty if the Bellman continuation value is already present. The lost option value is the difference between continuation values and is endogenous to dynamic programming.

A third correction appears automatically:

C. the sufficient dynamic state is generally NOT b_t(p0) alone. It is a joint belief over the target and the current physical state, plus remaining resources/apparatus state.

---

# 1. Accidental clamp risk: correct object

For a static ideal threshold and a proposed point q, a quantity such as:

P(cross | q,b_t)
=
integral over latent states whose yield condition is crossed under the proposed loading path

is a posterior predictive event probability.

For the symmetric scalar toy with a direct move to q and frozen threshold geometry, this can reduce to:

P(cross | q,b_t)
=
∫ 1{|q-p0| >= q_y} b_t(p0) dp0.

But in a real path-dependent experiment the event depends on:
- current physical state x_t;
- entire proposed control path u_t(s), not only endpoint q;
- direction and loading rate;
- evolving threshold/internal variables;
- observation-triggered stopping.

So write:

P_haz(u | beta_t)
=
P(H=1 | beta_t,u),

where beta_t is the current joint belief over latent target and physical state.

Do not call this Poisson unless a continuous-time intensity model is explicitly introduced:

lambda_haz(t | history).

### H299 — ACCIDENTAL CLAMP RISK IS A BELIEF-DEPENDENT TRANSITION PROBABILITY

"Poisson hazard" is a special model, not the generic object.

---

# 2. SENSE and CLAMP are not clean action labels

An action u should have one joint transition-observation kernel:

P(x',y | x,u).

A nominal SENSE action may have outcomes:
- safe elastic observation;
- accidental yield/state change;
- ambiguous/no-detection outcome.

The hazard event itself can be informative.

Therefore manually splitting:

(1-P_haz)*(sense information)
+
P_haz*(damage branch)

can miss information carried by WHICH branch occurred.

The correct expected information reward is computed from the full joint observation distribution after marginalizing over transition outcomes.

### H300 — FAILURE EVENTS CAN THEMSELVES BE MEASUREMENTS

An accidental clamp is not only a cost; its occurrence/nonoccurrence can carry information about the hidden state.

---

# 3. Option value is not an extra penalty term

Suppose Bellman value already includes optimal future actions:

V_t(beta,z)
=
max_u {
  r(beta,z,u)
  +
  E[V_{t+1}(beta',z')]
}.

Then the option value of preserving future SENSE actions is already inside:

E[V_{t+1}].

If CLAMP destroys those options, its post-clamp successor state has a smaller continuation value.

Adding an explicit:

- OptionValue(Future SENSE Capacity)

on top of the continuation term generally double-counts the same loss.

A clean diagnostic definition is:

OV_t(beta,z; u)
=
E[V_{t+1}(successor if option preserved)]
-
E[V_{t+1}(successor under u)].

This is a derived Bellman gap, not necessarily a primitive stage cost.

### H301 — OPTION VALUE IS ENDOGENOUS TO THE CONTINUATION VALUE

Do not charge it twice.

---

# 4. Correct belief state

If actions alter the specimen, knowing only the posterior over initial p0 is generally insufficient.

Two histories can produce the same b_t(p0) but different current material states, and therefore different:
- hazard of future yield;
- sensor law;
- future accessible experiments;
- damage consequences.

A sufficient POMDP belief should cover at least:

beta_t(p0,x_t)

or whatever compressed joint state is sufficient.

Augment with resources:

z_t =
(damage budget, time, remaining specimens, apparatus/memory state, etc.).

The Bellman state is:

(beta_t,z_t),

not just b_t(p0).

### H302 — SAME BELIEF ABOUT THE PAST DOES NOT IMPLY SAME FUTURE ACCESS

Current physical state must enter the decision state.

---

# 5. Bellman equation with joint transition-observation physics

Let u be any admissible probing protocol.

Use:

P(x',y | x,p0,u)

and stage reward:

r(beta,z,u,y,x').

Then:

V_t(beta,z)
=
max_u
E[
  r(beta,z,u,Y,X')
  +
  V_{t+1}(BetaUpdate(beta,u,Y,X'), z')
].

Possible reward components may include:
- incremental information about a declared target C=g(p0);
- plastic dissipation penalty;
- actuator/energy/time penalties;
- specimen consumption;
- terminal decision utility.

If using information as stage reward, use conditional incremental information so that accumulation is not double-counted.

---

# 6. No guarantee of a single smooth "stopping frontier"

Sequential stopping literature supports continuation-vs-stop regions, but the boundary need not be a single smooth scalar threshold.

Value of information can be nonconcave.

Belief-dependent hazard, discrete specimen choices, multimodal posteriors and state-dependent sensing can create:
- disconnected continuation regions;
- multiple switching surfaces;
- nonmonotone policies.

So:

DYNAMIC BIFURCATION BOUNDARY

is suggestive language, not yet a theorem.

The safe claim is:

H298 candidate:
the optimal policy partitions the sufficient belief-resource state space into action regions.

Whether those regions form a simple threshold/frontier must be proved in the chosen toy model.

### H303 — ACTION REGIONS ARE GENERAL; A SINGLE FRONTIER IS SPECIAL

---

# 7. Dual-control interpretation

The proposed SENSE amplitude/path can indeed have a dual role:
- it changes the physical system;
- it changes future knowledge.

That is aligned with classical dual-control logic.

But in this diagnostic setting the exploration action can irreversibly damage the object being learned.

This makes the relevant object a risk-sensitive / constrained active-sensing POMDP with endogenous state alteration.

No originality claim.

---

# 8. The two monsters combine into a third

The deeper coupling is:

MORE AGGRESSIVE SENSE
can:
1. improve current signal quality;
2. increase accidental-clamp probability;
3. change the material state;
4. change future observation channels;
5. change the option value of all later actions.

Therefore the hazard is not merely a penalty attached to information gain.

It changes the future experiment family itself.

This is the dynamic version of ACCESS GEOMETRY.

### H304 — HAZARD CAN ALTER THE FUTURE EXPERIMENT SET, NOT JUST THE CURRENT PAYOFF

---

# 9. Smallest exact next model

Build a finite POMDP with:
- target C in {c1,c2,c3};
- physical state X in {intact, partially-clamped, erased};
- two nominal SENSE amplitudes {low, high};
- one intentional CLAMP action;
- low SENSE: weak observation, zero/low hazard;
- high SENSE: stronger observation, state-dependent accidental-clamp probability;
- CLAMP: strong event observation plus rank-one erasure on part of C;
- finite horizon H=2 or 3.

Compute exact dynamic programming and compare:
- greedy immediate information gain;
- information minus immediate damage;
- full Bellman policy.

Questions:
1. Can greedy information select high-SENSE/CLAMP too early?
2. Can a lower-immediate-information action win because it preserves future access?
3. Can accidental-clamp information make the risky SENSE optimal even when its direct sensor is weak?
4. Is the optimal action region monotone in posterior entropy or hazard probability?
5. Does a simple stopping frontier exist, or does it fracture?

Human Action Required: NONE.
