# THOTH — REACHABLE BLACKWELL JOIN FOR DETERMINISTIC TARGETS

Date: 2026-10-05
Status: EXACT FINITE THEOREM + RESEARCH-THREAD CORRECTION
Originality: NOT CLAIMED

Parents:
- RESEARCH_F5_JOINT_DISTINGUISHABILITY_CAPABILITY_AND_LOSING_KERNEL.md
- RESEARCH_F5_BRIDGE_COLLISION_BLACKWELL_ACTIVE_DIAGNOSIS_PATH_DEPENDENCE.md
- RESEARCH_THREAD_PHYSICAL_SAFE_PROBE_OUTCOME_SPACE.md

## 0. Why this note matters

The previous thread distinguished:
- abstract Blackwell information structure;
- physically reachable experiments;
- active-diagnosis winning policies.

A simple theorem now collapses part of the apparent complexity for **deterministic target experiments**.

The key is to distinguish two reachability notions:

1. RAW PHYSICAL REACHABILITY:
   channels directly induced by admissible physical policies.

2. OPERATIONAL REACHABILITY:
   raw reachable channels plus arbitrary free stochastic post-processing / garbling of their outputs.

These are not the same family.

---

## 1. Setup

Let Theta be a finite hidden-state set.

For i=1,...,m, let target experiment T_i be deterministic:

f_i : Theta -> Y_i.

Equivalently:

T_i(y|theta) = 1[y=f_i(theta)].

Define their deterministic common refinement / join J by:

f_J(theta) = (f_1(theta),...,f_m(theta)).

Thus J identifies exactly the equivalence classes induced jointly by all targets.

Let E be any finite stochastic experiment/channel from Theta to output alphabet Z.

Use Blackwell orientation:

E >=_B T

iff there exists a row-stochastic post-processing kernel M such that

E M = T.

---

## 2. Lemma — domination of a deterministic target implies zero-error decodability

If E >=_B T_i and T_i is deterministic, then f_i(theta) is a deterministic function of every E-output z that can occur under theta.

Proof.

Let M_i satisfy E M_i = T_i.

For fixed theta:

sum_z E(z|theta) M_i(.|z) = delta_{f_i(theta)}.

The right side is an extreme point of the output simplex.

A convex combination of probability vectors can equal that extreme point only if every positive-weight component equals the same extreme point.

Therefore for every z with E(z|theta)>0:

M_i(.|z)=delta_{f_i(theta)}.

Hence no output z can have positive probability under two states theta,theta' with different f_i labels.

So f_i(theta) is zero-error decodable from z.

QED.

---

## 3. Theorem — deterministic-target common-upper-bound collapse

For deterministic targets T_1,...,T_m and their common refinement J:

E >=_B T_i for every i

IFF

E >=_B J.

### Forward direction

By the lemma, for each i there exists a deterministic decoder g_i(z)=f_i(theta) on every output z in the support of state theta.

Combine them:

g_J(z)=(g_1(z),...,g_m(z)).

Then g_J decodes f_J(theta) with certainty.

Therefore E >=_B J.

### Reverse direction

J trivially Blackwell-dominates every T_i by dropping all tuple coordinates except i.

QED.

---

## 4. Corollary — active diagnosis and reachable Blackwell CUBs coincide for perfect deterministic goals

Let z be a physical research state.

Let Pi(z) be the admissible policy set from z.

Each policy pi induces a channel E_pi^z over its complete observation transcript.

Define raw reachable channels:

R_raw(z)={E_pi^z : pi in Pi(z)}.

Define operational closure under free post-processing:

R_op(z)=downward_Blackwell_closure(R_raw(z)).

Then for deterministic target experiments T_1,...,T_m with join J, the following are equivalent:

1. There exists an admissible policy pi whose observation transcript Blackwell-dominates every target T_i.

2. There exists an admissible policy pi whose transcript Blackwell-dominates J.

3. J belongs to R_op(z).

4. The reachable common-upper-bound set inside R_op(z) is nonempty.

Thus perfect joint diagnosis is exactly reachability of the deterministic common refinement **up to free output post-processing**.

---

## 5. Strong corollary — in the operationally garbling-closed family, CUB implies LUB

Suppose the target experiments are deterministic.

If there exists any E in R_op(z) that Blackwell-dominates every target, then E >=_B J.

Because R_op is closed downward under garbling, J itself belongs to R_op.

But J is the least upper bound of the deterministic target partitions in the ambient deterministic refinement order.

Therefore J is also the least common upper bound inside R_op(z).

So, for deterministic targets in a garbling-closed reachable family:

COMMON UPPER BOUND EXISTS
IFF
REACHABLE LUB EXISTS.

There is no intermediate case:

"CUBs exist but no LUB"

inside this operational family.

This is a major simplification.

---

## 6. Consequence for the earlier outcome taxonomy

The earlier generic taxonomy remains correct for arbitrary sub-posets / stochastic target channels.

But for deterministic targets under free post-processing closure, it is too broad.

The outcome space collapses to:

A. no operationally reachable common upper bound;

or

B. J is operationally reachable and is the LUB.

Therefore any future claim of:
"multiple reachable minimal CUBs but no LUB"
must specify at least one of the following:

- targets are genuinely stochastic, so deterministic partition-join logic does not apply;
- the candidate family is NOT closed under free garbling/post-processing;
- "reachability" means raw physical realization of a channel, not informational simulation from a richer reachable channel;
- additional physical semantics make post-processing insufficient for the object being compared.

---

## 7. Consequence for the stop-on-first-yield result

The current finite stop-on-first-yield result found:

no raw physical policy Blackwell-dominates both deterministic targets P and N.

By the theorem, this is equivalent to:

no raw reachable policy Blackwell-dominates their deterministic join J.

Hence:

J notin R_op(z0).

So the precedence-cycle proof is precisely a certificate of **non-reachability of the deterministic Blackwell join** from the initial physical research state.

The previous no-CUB result survives unchanged.

The theorem makes its meaning cleaner.

---

## 8. Important distinction: raw physical LUB vs operational information LUB

Suppose a raw physical channel E is reachable and E >=_B J.

It may still be physically impossible to build a probe whose raw sensor output is literally J.

But if software post-processing is free, J is operationally realizable from E.

Therefore:

RAW SENSOR REALIZATION != OPERATIONAL INFORMATION REALIZATION.

This distinction must be declared before asking whether a "physical LUB" exists.

A large fraction of apparent LUB ambiguity can be a type error caused by switching between these two meanings.

---

## 9. Connection to the literature search

This theorem is not being claimed as new.

Known nearby facts include:
- deterministic measurements correspond to partitions, and Blackwell/refinement order reduces to partition refinement;
- partitions form a lattice under common refinement;
- Blackwell comparison is exactly post-garbling/sufficiency;
- active diagnosis asks whether admissible action plans can drive an ambiguous diagnosis to a diagnosable region.

The research value here is the explicit bridge used to clean THOTH's own physical-probe question:

DETERMINISTIC BLACKWELL CUB
<->
PERFECT JOINT DECODABILITY
<->
ACTIVE-DIAGNOSIS WINNING POLICY
<->
REACHABILITY OF THE COMMON REFINEMENT.

Literature collision remains active.

---

## 10. Collision with dynamic information choice processes

Dillenberger, Krishna & Sadowski (Theoretical Economics, 2023, DOI 10.3982/TE4531) already provide a very general information choice process in which current information choices affect which information can be acquired later, with arbitrary history dependence, and define a dynamic extension of Blackwell dominance.

This substantially narrows any originality claim for THOTH's broad "future information access" idea.

Therefore the research should NOT claim:
- invention of dynamic Blackwell information constraints;
- invention of history-dependent future learnability;
- invention of information plans whose current choice changes future feasible information.

The surviving role of this thread is currently:
- physical interpretation for state-mutating/destructive probes;
- exact bridge to active diagnosis and reachable deterministic joins;
- domain-specific compact non-reachability certificates.

---

## 11. H213 — DETERMINISTIC TARGETS COLLAPSE COMMON-UPPER-BOUND SEARCH TO JOIN REACHABILITY

For deterministic target experiments, a channel dominates every target iff it dominates their common refinement.

## 12. H214 — FREE GARBLING COLLAPSES CUB-VS-LUB AMBIGUITY

For deterministic targets, if the reachable experiment family is closed under output garbling, any reachable common upper bound makes the deterministic join reachable; hence a LUB exists.

## 13. H215 — "PHYSICAL LUB" IS AMBIGUOUS WITHOUT A REACHABILITY TYPE

One must distinguish literal raw sensor realization from operational realization by free post-processing.

## 14. H216 — PRECEDENCE OBSTRUCTION CERTIFIES JOIN NON-REACHABILITY

In the declared first-event toy, the precedence cycle is a structural certificate that the deterministic common refinement is outside the operational reachable set.

---

## 15. Next autonomous target

Move to the genuinely hard case that survives the deterministic collapse:

STOCHASTIC TARGET EXPERIMENTS + STATE-MUTATING REACHABILITY.

Questions:
1. Can a garbling-closed reachable family contain common upper bounds of two stochastic targets but no relative LUB?
2. Can physical reachability eliminate all ambient minimal upper bounds while preserving some nonminimal CUBs?
3. How do active-diagnosis winning sets generalize when targets require approximate/noisy Blackwell dominance rather than zero-error partition refinement?
4. Can Le Cam deficiency provide a quantitative "distance to reachable domination" when exact CUBs are absent?

Human Action Required: NONE.
