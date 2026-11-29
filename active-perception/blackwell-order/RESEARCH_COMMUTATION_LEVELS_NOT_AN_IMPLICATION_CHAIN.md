# THOTH — COMMUTATION LEVELS ARE NOT AN IMPLICATION CHAIN

Date: 2026-10-06
Status: EXACT TOY COUNTEREXAMPLE / TERMINOLOGY HARDENING
Originality: NONE CLAIMED
Parent: RESEARCH_POST_REOPEN_EQUILIBRIUM_AUDIT.md

## 0. Purpose

Harden the phrase "non-commutative state-altering diagnostics" before it turns into a slogan.

Three different notions must be separated:

1. material-state commutation;
2. observation-law equality/equivalence;
3. Blackwell equivalence/order of the resulting experiments.

They are not automatically an implication chain.

---

## 1. State commutation

Let a scalar hidden material coordinate be x.

Define two affine probe-induced state maps:

K_a(x)=r x+c

K_b(x)=r x-c.

Then:

K_b(K_a(x))
=
r^2 x + r c - c

while:

K_a(K_b(x))
=
r^2 x - r c + c.

Their difference is:

K_b K_a(x)-K_a K_b(x)
=
2 c (r-1).

Therefore the material transitions do not commute whenever:

c != 0
and
r != 1.

This is an exact classical path-order effect.

No quantum claim.

Also avoid automatically calling every history-dependent constitutive law "non-holonomic"; nonholonomic has a more specific mechanics meaning involving nonintegrable constraints. "Path-dependent" or "noncommuting state transitions" is safer unless nonholonomy is actually proved.

---

## 2. Observation-law difference does not imply information-order difference

Suppose the experiment is about the INITIAL hidden x.

First observation:

Y1=x+N1.

After the first probe, observe the evolved coordinate with equal independent additive noise.

For order a then b:

Y2^(ab)=r x+c+N2.

For order b then a:

Y2^(ba)=r x-c+N2.

The raw observation laws differ because the second measurement is shifted by 2c.

But the shift is known and invertible:

Y2^(ba)
=
Y2^(ab)-2c

in distribution conditional on x.

Therefore the two experiments are Blackwell-equivalent by deterministic output relabeling.

So:

STATE NONCOMMUTATION
can coexist with
DIFFERENT RAW OBSERVATION LAWS
and still
NO DIFFERENCE IN INFORMATION ABOUT THE INITIAL STATE.

This kills any simple downward implication diagram.

---

## 3. Three separate questions

For two protocols pi=ab and rho=ba ask independently:

### A. State equivalence

Do they produce the same final material-state law?

P(X_final | x0,ab)
?=
P(X_final | x0,ba).

### B. Observation equivalence

Do they produce the same raw observation law, perhaps after a known invertible sensor-coordinate transformation?

P(Y | x0,ab)
?=
P(Y | x0,ba).

### C. Information equivalence/order

Are the experiments Blackwell-equivalent?

E_ab ~_B E_ba

or does one dominate the other, or are they incomparable?

These are distinct equivalence relations.

---

## 4. Terminology correction: "not Blackwell-equivalent" is not "not garblable"

If:

E_ab not ~_B E_ba,

three possibilities remain:

1. E_ab >_B E_ba;
2. E_ba >_B E_ab;
3. E_ab and E_ba are Blackwell-incomparable.

Blackwell equivalence means mutual garbling, not merely existence of one garbling direction.

Therefore future notes must distinguish:

NON-EQUIVALENT
from
INCOMPARABLE.

---

## 5. Observability correction

Finite noisy observability does NOT universally require finite plastic excursion.

A sufficiently sensitive elastic precursor, acoustic signature, full-field measurement, or other nondestructive observable could carry information about proximity to yield without crossing into plastic flow.

The safe statement is:

FINITE OBSERVABILITY MAY REQUIRE STATE-ALTERING EXCURSION
FOR A SPECIFIED SENSOR + DETECTION RULE + CONFIDENCE TARGET.

Any positive disturbance floor must be derived from that observation interface.

---

## 6. Multi-specimen correction

Multiple specimens do not create a strict either/or law:

single specimen = identity but disturbance;
multiple specimens = no disturbance but heterogeneity.

Replication, specimen matching, covariates, hierarchical inference and destructive allocation can reduce uncertainty.

The exact statement is:

switching specimens replaces exact within-specimen counterfactual identity by an exchangeability / population-model assumption.

That assumption has a quantifiable uncertainty cost; it is not necessarily fatal.

---

## 7. H278 — COMMUTATION IS LEVEL-RELATIVE

State, observation and information commutation are distinct.

## 8. H279 — STATE NONCOMMUTATION DOES NOT IMPLY BLACKWELL NON-EQUIVALENCE

The affine counterexample proves this exactly.

## 9. H280 — BLACKWELL NON-EQUIVALENCE HAS THREE CASES

One-way dominance in either direction or incomparability.

## 10. H281 — DISTURBANCE FLOORS ARE INTERFACE-CONDITIONAL

No positive yield-detection damage floor should be claimed without a sensor/noise/detection model.

## 11. H282 — REPLICATION TRADES EXACT IDENTITY FOR A POPULATION ASSUMPTION

The resulting uncertainty belongs in a hierarchical model.

---

## Next

Construct the smallest model where order changes not only final state but the Blackwell relation itself.

Goal:
find explicit a,b and observation interface for which:
- ab and ba have different state evolution;
- their experiments about x0 are either strictly ordered or incomparable;
- the cause can be traced to path-dependent sensor informativeness rather than mere output relabeling.

Human Action Required: NONE.
