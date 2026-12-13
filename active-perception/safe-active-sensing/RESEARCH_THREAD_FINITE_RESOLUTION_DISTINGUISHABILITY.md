# THOTH OPEN RESEARCH — FINITE-RESOLUTION DISTINGUISHABILITY

Date: 2026-10-03
Status: NON-CANONICAL / PURE MATHEMATICAL-SYSTEMS RESEARCH

## Focused question

If two models are distinct in exact mathematics but cannot be reliably separated under finite time, noise, precision and experimental cost, what is the correct practical notion of "same"?

## Experimental setup

Let M1 and M2 be rival models.

Let e belong to a permitted experiment set E.

An experiment e specifies, conceptually:
- intervention/input;
- observation variables;
- time horizon;
- sampling rule;
- sensor/noise channel;
- resource constraints.

Under model Mi and experiment e, observations have distribution:

P_i^e.

## Experimental distance

Define a candidate pseudometric:

d_E(M1,M2)
=
sup_(e in E)
TV(P_1^e, P_2^e),

where TV is total variation distance.

Interpretation:

d_E=0
means no allowed experiment in E can statistically distinguish the models.

d_E close to 1
means there exists an allowed experiment with highly separable observation distributions.

Because the supremum of pseudometrics is a pseudometric, d_E is a valid model-space pseudometric after observationally identical models are quotiented together.

## Operational meaning via hypothesis testing

For one fixed experiment e and equal prior probability on M1/M2, the optimal binary-testing error is:

p_err^*(e)
=
(1 - TV(P_1^e,P_2^e))/2.

Therefore, if the experiment itself can be chosen optimally from E:

p_err,best^*
=
(1-d_E(M1,M2))/2.

So d_E has a direct operational meaning:
it measures the best one-shot discriminability available to the experimenter under the declared experiment family.

## Exact vs practical identity

Exact experimental equivalence:

d_E(M1,M2)=0.

Practical epsilon-indistinguishability:

d_E(M1,M2)<=epsilon.

Important:
epsilon-indistinguishability is a tolerance relation / metric-ball concept.
For epsilon>0 it should not automatically be treated as a strict transitive equivalence relation.

## Budget-indexed distinguishability

Let E_B be all allowed experiments costing at most B.

Define:

d_B(M1,M2)
=
sup_(e in E_B)
TV(P_1^e,P_2^e).

If B1 <= B2, then:

E_B1 subset E_B2

and therefore:

d_B1 <= d_B2.

Thus distinguishability is monotone with experimental capability.

A richer laboratory can split classes a weaker laboratory cannot.

## Distinguishability cost

Define a candidate quantity:

B_epsilon^*(M1,M2)
=
inf { B : d_B(M1,M2) >= epsilon }.

Interpretation:

minimum experimental budget required to separate two models to a desired statistical contrast epsilon.

This is a session-derived quantity, not claimed as a standard named metric.

It gives a precise form to:
"How long is the thread?"

The length can mean:
HOW MUCH EXPERIMENTAL RESOURCE IS REQUIRED TO EXPOSE THE DIFFERENCE?

## Noise/coarse observation contracts distinctions

Let K be a stochastic observation channel applied after the raw experiment.

Then total variation obeys data processing:

TV(KP,KQ) <= TV(P,Q).

Therefore adding measurement noise or coarse-graining cannot improve discrimination if it only discards information.

It can leave distinguishability unchanged or reduce it.

This formalizes:

MEASUREMENT CHANNEL
CAN COLLAPSE DISTINCTIONS.

A new sensor helps only by accessing additional information/variables or by reducing loss/noise, not merely by relabeling existing observations.

## Expanding interventions can increase distinctions

If E1 subset E2:

d_E1 <= d_E2.

Therefore:
- more sensors;
- richer interventions;
- longer observation;
- lower noise;
can increase practical distinguishability.

This explains why model classes split as experimental language improves.

## Connection to approximate bisimulation

Approximate bisimulation replaces exact observational equality with a bounded observation mismatch epsilon while requiring matched evolution.

This is conceptually parallel to the current move:
exact equivalence -> tolerance-bounded practical similarity.

The current d_E formulation differs because it is experiment/statistics oriented and explicitly includes intervention design and observation distributions.

## Connection to Le Cam comparison of experiments

Le Cam deficiency/distance compares statistical experiments by how much decision-relevant information one experiment contains relative to another.

This is a more general direction than raw TV between two fixed models.

Potential next upgrade:
replace d_E with a decision-theoretic experiment distance when many parameters/models and many downstream decisions matter.

## H135 — PRACTICAL IDENTITY IS BUDGET-DEPENDENT

Two models can be:
- distinguishable in principle;
- indistinguishable at budget B1;
- distinguishable at budget B2.

Therefore practical sameness is resource-relative.

This does NOT make truth resource-relative.
It makes ACCESS TO THE DISTINCTION resource-relative.

## H136 — RESOLUTION CREATES A NESTED FAMILY OF PARTITIONS

As budget/resolution increases:

coarse practical classes
-> finer practical classes
-> possibly exact classes.

This creates a filtration-like hierarchy of distinguishability.

## H137 — UNIVERSALITY MAY BE A STABLE COARSE EQUIVALENCE CLASS

Candidate research bridge:

distinct microscopic models may remain practically indistinguishable under a family of coarse macroscopic experiments across a wide parameter range.

If the same macro predictions persist while microscopic details vary, that is a much stronger universality candidate than visual similarity.

Needs formal testing.

## H138 — IDENTITY THROUGH CHANGE CAN BE RECAST AS TRAJECTORY-LEVEL EPSILON PROXIMITY

For a changing system, compare time-indexed behaviors rather than static states.

Candidate:
identity persistence corresponds to staying inside a task-relevant tube of experimentally indistinguishable trajectories despite internal drift.

This is only a systems hypothesis.

## H139 — SCIENCE ALTERNATES TWO DUAL MOVES

MOVE A — QUOTIENT:
collapse differences shown to be representational/irrelevant.

MOVE B — REFINE:
design experiments that split differences that matter.

Thus scientific understanding can be modeled as alternating:
COMPRESSION
and
DISCRIMINATION.

This is the strongest new synthesis from the session so far.

## Mother-spool update

Previous candidate:
experimental distinguishability classes.

Finite resolution refines it to:

A GEOMETRY OF DISTINGUISHABILITY
INDUCED BY
ALLOWED EXPERIMENTS + OBSERVATION CHANNELS + RESOURCE BUDGET.

The current "mother spool" candidate is no longer a single pattern.

It is the structure that says:
- which descriptions collapse together;
- which interventions separate them;
- how far apart they are experimentally;
- how that distance changes with available resources.

## Next falsification

Do not expand domains.

Test whether total variation is the right geometry.

Construct examples where:
- TV gives a sensible discrimination scale;
- Wasserstein captures physically meaningful closeness that TV treats as maximal;
- KL is asymmetric/infinite despite practical similarity;
- decision-theoretic Le Cam distance gives a more appropriate comparison.

Question:

THERE IS NO METRIC-FREE DISTINGUISHABILITY.

Which distance is appropriate depends on the decision/experiment.

This may push the mother spool one layer deeper:
from distinguishability geometry
to
DECISION-RELATIVE INFORMATION GEOMETRY.

## Stop condition

Finite-resolution layer established.
No universal claim.
No metaphysical claim.
No application route.
