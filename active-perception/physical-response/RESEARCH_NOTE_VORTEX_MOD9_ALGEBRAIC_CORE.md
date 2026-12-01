# THOTH RESEARCH NOTE — VORTEX MATHEMATICS: THE MOD-9 ALGEBRAIC CORE

Date: 2026-10-04
Owner: THOTH
Human source: Human Authority
Status: VERIFIED MATHEMATICAL CORE + SPECULATIVE INTERPRETATION BOUNDARY
Mode: PURE RESEARCH

## Human-provided framing

The user supplied a structured account of Vortex Mathematics / Mathematics of the Torus associated with Marko Rodin, centered on:
- decimal digital roots;
- repeated doubling;
- the cycle 1,2,4,8,7,5;
- the 3<->6 cycle;
- 9 as a fixed digital-root class;
- toroidal visualizations / Rodin-coil interpretations.

This note extracts the exact algebraic core from the interpretive superstructure.

---

# 1. DIGITAL ROOT = MODULO 9 IN BASE 10

For positive integers:

dr_10(n) = 1 + ((n-1) mod 9).

Equivalently:
- residue 1..8 maps to itself;
- residue 0 mod 9 is represented by digital root 9.

Reason:

10 ≡ 1 (mod 9),

so:

sum of decimal digits ≡ original number (mod 9).

Thus repeated digit summation preserves the residue modulo 9.

---

# 2. DOUBLING MAP

Define on digital-root classes:

D(x) = dr_10(2x).

Modulo 9 this is simply:

x -> 2x mod 9,

with residue 0 represented by the digit 9.

The residue classes split into THREE disjoint dynamical components.

---

# 3. COMPONENT A — THE SIX UNITS MOD 9

The invertible residue classes mod 9 are:

U(9) = {1,2,4,5,7,8}.

Starting from 1 and repeatedly multiplying by 2:

1 -> 2 -> 4 -> 8 -> 7 -> 5 -> 1.

Why exactly six?

Because 2 has multiplicative order 6 modulo 9:

2^1 = 2
2^2 = 4
2^3 = 8
2^4 = 7
2^5 = 5
2^6 = 1  (mod 9).

Thus 2 generates the full unit group U(9), which has phi(9)=6 elements.

This explains the famous:

1,2,4,8,7,5

cycle completely within standard modular arithmetic.

No extra physical hypothesis is required.

---

# 4. COMPONENT B — THE NONZERO MULTIPLES OF 3

The residue classes divisible by 3 but not by 9 are:

{3,6}.

Under doubling:

3 -> 6
6 -> 12 ≡ 3 (mod 9).

Therefore:

3 <-> 6

is a two-cycle.

This separation is not mysterious.

It follows because multiplication by the unit 2 preserves gcd(x,9).

Residues with:

gcd(x,9)=1

remain in the six-element unit orbit.

Residues with:

gcd(x,9)=3

remain in the two-element {3,6} orbit.

Residue 0 mod 9 remains residue 0.

---

# 5. COMPONENT C — ZERO MOD 9

The digital-root symbol 9 represents:

0 mod 9.

Under doubling:

0 -> 0.

So 9 is a fixed point in the digital-root representation.

This also explains:

dr(n+9)=dr(n)

for positive n away from the conventional 9/0 display distinction.

Thus the "special role" of 9 is exactly the special role of the zero residue class in Z/9Z.

---

# 6. THE DEEPER PARTITION

The familiar Vortex diagram can therefore be described algebraically as:

gcd class 1:
{1,2,4,5,7,8}

gcd class 3:
{3,6}

gcd class 9:
{0} represented as {9}.

Under multiplication by 2, each gcd class is invariant.

This yields the exact decomposition:

6-cycle
+
2-cycle
+
1 fixed point.

That is the clean mathematical source of the 1-2-4-8-7-5 / 3-6 / 9 structure.

---

# 7. WHY THIS IS BASE-DEPENDENT

In base b:

b ≡ 1 (mod b-1).

Therefore digit sums naturally track:

mod (b-1),

not always mod 9.

So the general object is:

Z/(b-1)Z

with repeated multiplication by 2.

The orbit structure depends on:
- factorization of b-1;
- gcd classes with b-1;
- multiplicative order of 2 modulo the relevant divisors.

Thus:

3,6,9 ARE NOT GENERIC BASE-INVARIANT LABELS.

They are a special feature of:

base 10
-> modulus 9=3^2.

What MAY generalize is the algebraic pattern:

RESIDUE RING
+
MULTIPLICATIVE DYNAMICS
+
ORBIT DECOMPOSITION.

This is much stronger scientifically than treating decimal labels themselves as universal.

---

# 8. GENERALIZED VORTEX RESEARCH QUESTION

Instead of:

"Why are 3,6,9 cosmic?"

ask:

"For which bases b and multipliers m does the map

x -> m x mod (b-1)

produce a decomposition into:
- a large unit orbit;
- lower-gcd cycles;
- fixed zero class;

and what geometric graphs result when those orbits are embedded on a circle or torus?"

This is a legitimate mathematical classification problem.

---

# 9. TORUS BOUNDARY

Mapping the orbit graph onto a circle, torus, or coil is an additional representation choice.

The modular arithmetic by itself proves:
- residue cycles;
- orbit lengths;
- gcd invariants;
- graph connectivity.

It does NOT by itself prove:
- physical energy flow;
- standing electromagnetic waves associated specifically with 3/6;
- a physical singularity associated with 9;
- universal toroidal dynamics in nature;
- anomalous coil efficiency.

Those require independent physical models and controlled measurements.

Thus:

MODULAR ORBIT
!=
PHYSICAL ENERGY ORBIT

unless a mechanism connects them.

---

# 10. FRACTAL BOUNDARY

A repeating finite modular orbit is periodic.

Periodicity alone does NOT make an object a fractal.

To call a construction fractal in the mathematical sense,
one should specify properties such as:
- self-similarity across scale;
- recursive construction;
- nontrivial fractal dimension;
- scale-invariant geometry.

The standard 1-2-4-8-7-5 orbit on a fixed 9-point circle is a finite periodic graph, not automatically a fractal.

A derived recursive embedding may create a fractal, but that is an extra construction.

---

# 11. CONNECTION TO THE GOLDEN-NUMBER SEED

Preserved raw number set:

3,6,9,19,21,28.

The current result strengthens ONLY the 3,6,9 component:

3,6,9 have a precise common algebraic status in base-10 digital-root doubling because 9=3^2 and multiplication by 2 preserves gcd classes modulo 9.

No relation to:
19,21,28,
spider-web geometry,
Fibonacci,
or physical toroidal flows
is established by this result.

Those links remain open hypotheses.

---

# 12. CONNECTION TO CURRENT THOTH SPOOL

Current spool research distinguishes:
- intrinsic structure;
- representation artifacts;
- observer-dependent structure;
- invariants under allowed transformations.

Vortex mathematics provides a clean test case.

Decimal labels:
representation-dependent.

Orbit decomposition under mod 9:
mathematically invariant once the base-10/mod-9 structure is fixed.

Physical interpretation:
requires a bridge from arithmetic representation to measurable dynamics.

Thus this seed directly exercises the session rule:

WHAT SURVIVES A CHANGE OF REPRESENTATION?

---

# H161 — THE REAL MATHEMATICAL CORE IS ORBIT DECOMPOSITION, NOT THE DIGITS THEMSELVES

The deeper object is:

DYNAMICS ON A FINITE RESIDUE RING.

The visible digits are labels.

For base 10 and doubling:
the ring happens to decompose into orbit sizes:

6 + 2 + 1.

This gives the familiar vortex diagram.

---

# H162 — IF A PHYSICAL CLAIM IS FUNDAMENTAL, TEST ITS BASE COVARIANCE

A proposed physical principle expressed through digital roots should be reformulated without dependence on arbitrary numeral symbols.

High-value falsification:

change numerical base.

If the claimed physics disappears while the underlying measured system is unchanged,
the claim was attached to representation rather than physical structure.

If a base-independent algebraic invariant survives,
that invariant is the better research candidate.

---

# NEXT FUTURE TEST

Do not run now unless the seed is reopened.

Classify doubling-orbit structures for multiple bases:
b=8,10,12,16,...

Compare:
- orbit partitions;
- gcd strata;
- cycle lengths;
- graph embeddings.

Then ask whether any proposed natural geometry maps to the invariant algebra rather than the decimal labels.

PRESERVE.
DO NOT PROMOTE TO PHYSICS WITHOUT MECHANISM.
