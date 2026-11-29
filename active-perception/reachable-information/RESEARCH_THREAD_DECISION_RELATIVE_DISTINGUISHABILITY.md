# THOTH OPEN RESEARCH — DECISION-RELATIVE DISTINGUISHABILITY

Date: 2026-10-03
Status: NON-CANONICAL / PURE MATHEMATICAL-SYSTEMS RESEARCH

## Previous question

Finite-resolution distinguishability used:

d_E(M1,M2)
=
sup_e TV(P1^e,P2^e).

But is total variation the unique correct geometry?

No.

Different distances preserve different notions of "closeness."

---

## Counterexample 1 — TV vs Wasserstein

Let outcome space be the real line.

P = delta_0
Q = delta_epsilon

for any epsilon>0.

Then:

TV(P,Q)=1

because the point masses have disjoint support.

So exact-observation hypothesis testing says they are perfectly distinguishable in one sample.

But:

W1(P,Q)=epsilon.

Thus if epsilon is tiny,
Wasserstein says the distributions are geometrically very close.

There is no contradiction.

TV asks:
CAN I TELL THE LABELS APART EXACTLY?

Wasserstein asks:
HOW FAR MUST PROBABILITY MASS MOVE IN THE OUTCOME GEOMETRY?

Different questions.
Different metrics.

---

## Counterexample 2 — finite sensor noise reconciles the two views

Now pass the point masses through Gaussian sensor noise:

Y = X + N,
N ~ Normal(0,sigma^2).

Then observations become:

P_sigma = Normal(0,sigma^2)
Q_sigma = Normal(epsilon,sigma^2).

Their total variation is:

TV(P_sigma,Q_sigma)
=
2 Phi(|epsilon|/(2 sigma)) - 1.

For |epsilon| << sigma:

TV is small.

So the earlier "perfectly distinguishable" difference disappears under finite sensor resolution.

This proves:

DISTINGUISHABILITY IS A PROPERTY OF
MODEL + OBSERVATION CHANNEL,
NOT OF THE LATENT STATES ALONE.

---

## Counterexample 3 — KL can be infinite while TV is moderate

Take a two-point outcome space:

P=(1,0)
Q=(1/2,1/2).

Then:

TV(P,Q)=1/2.

But:

KL(Q||P)=infinity

because Q assigns positive probability to an event that P says is impossible.

Meanwhile:

KL(P||Q)=ln 2.

Therefore KL is:
- asymmetric;
- potentially infinite;
- highly sensitive to support mismatch.

It is not a universal replacement for TV.

---

## H140 — THERE IS NO METRIC-FREE DISTINGUISHABILITY

"How different are these models?"

is incomplete.

Need specify:
- what observations are available;
- what geometry exists on outcome space;
- what decision/loss matters;
- what resource budget applies.

This directly mirrors the earlier metric-dependence result for state growth.

The same structural lesson has reappeared one level higher.

---

## Decision-theoretic formulation

Let a decision rule a(y) choose an action after observing y.

Let L(theta,a) be loss.

Then what matters is not merely a distance between distributions,
but the achievable risk:

R(theta,a)
=
E_theta[L(theta,a(Y))].

Two experiments can be nearly identical for one decision problem
and very different for another.

Therefore:

INFORMATION HAS VALUE RELATIVE TO A DECISION.

This reconnects to the earlier:
VALUE OF NEXT MEASUREMENT.

---

## H141 — EXPERIMENTAL GEOMETRY IS TASK-INDUCED

A task/loss function induces which distinctions matter.

A difference invisible to one decision may dominate another.

So the deeper object is not:

DISTANCE(P,Q)

alone,

but approximately:

DECISION PROBLEM
+
EXPERIMENT
+
OBSERVATION CHANNEL
+
MODEL FAMILY.

---

## H142 — RECURSIVE RETURN OF THE METRIC PROBLEM

Earlier:

"Did the state grow?"
required a state metric.

Now:

"Did the models differ?"
requires an experimental/decision metric.

Therefore the session has produced the same structural question at two scales:

STATE SPACE:
what counts as large?

MODEL SPACE:
what counts as different?

In both cases:

THE GEOMETRY IS PART OF THE QUESTION.

This is a genuine recursive pattern in the research chain.

---

## Candidate mother-spool update

Previous:
DISTINGUISHABILITY GEOMETRY.

Refined:
DECISION-RELATIVE INFORMATION GEOMETRY.

Current candidate structure:

MODEL FAMILY
+ ALLOWED INTERVENTIONS
+ OBSERVATION CHANNEL
+ OUTCOME GEOMETRY
+ LOSS / DECISION
+ RESOURCE BUDGET

-> operational notion of similarity/difference.

No universality claim.

---

## A possible duality

Two recurring operations remain:

QUOTIENT:
collapse differences irrelevant to the task.

REFINE:
split alternatives using a probe that changes the decision.

Decision theory supplies a criterion for both:

If distinguishing two models cannot change any admissible optimal decision,
their distinction has zero decision value for that task.

If a distinction changes action/risk,
it has operational value.

This does NOT mean the hidden distinction is unreal.
Only that it is irrelevant to the declared decision problem.

---

## Next falsification

Do not expand domains.

Test whether decision-relative equivalence is transitive and stable as tasks change.

Construct:
- models M1,M2 indistinguishable for task A;
- M2,M3 indistinguishable for task B;
- but M1,M3 sharply different for task C.

Question:

Can there be a single "mother geometry,"
or only a family of task-indexed geometries?

If only a family survives,
the deeper spool may be:

RELATIONS BETWEEN GEOMETRIES,
not one privileged metric.

## Stop condition

Metric-choice layer established.
No domain expansion.
