# THOTH OPEN RESEARCH — DECISION THEORY, PID, AND LATTICE BOUNDARIES

Date: 2026-10-04
Owner: THOTH
Status: NON-CANONICAL / PURE MATHEMATICAL-SYSTEMS RESEARCH

## Fixed noisy pair

Target/state:
theta in {1,2,3}, with uniform prior.

E1:
P(A|theta)=(0.9,0.1,0.1).

E2:
P(C|theta)=(0.1,0.9,0.1).

Two previously constructed minimal common upper bounds:

U0:
AD=(0.9,0.1,0.1)
BC=(0.1,0.9,0.1)
BD=(0,0,0.8)

U1:
AC=(0.1,0.1,0.1)
AD=(0.8,0,0)
BC=(0,0.8,0)
BD=(0.1,0.1,0.9)

Previously proved:
- E1 and E2 are Blackwell-incomparable.
- U0 and U1 are incomparable minimal common upper bounds.
- therefore E1,E2 have no least Blackwell upper bound.

---

# 1. DECISION-THEORETIC WITNESSES

Blackwell incomparability predicts that there must be decision problems preferring each direction.

We construct explicit binary 0-1 loss problems.

## Task D1 — "is theta=1?"

Actions:
YES1 / NOT1.

Loss:
0 if correct,
1 if wrong.

Under uniform prior:

Bayes risk using U0:
R_D1(U0)=1/10=0.1.

Bayes risk using U1:
R_D1(U1)=1/15≈0.0666667.

Therefore:

U1 is strictly better for D1.

By symmetry, U1 is also better for:
"is theta=2?"

## Task D3 — "is theta=3?"

Actions:
YES3 / NOT3.

Same 0-1 loss.

Bayes risk using U0:
R_D3(U0)=1/15≈0.0666667.

Bayes risk using U1:
R_D3(U1)=1/10=0.1.

Therefore:

U0 is strictly better for D3.

This gives an explicit decision-theoretic witness of incomparability:

U1 wins one legitimate loss function;
U0 wins another.

No single task-independent scalar "better" ranking exists.

---

# 2. WHY THE DECISION DIFFERENCE EXISTS

U0 contains a pure theta=3 signal:

BD=(0,0,0.8).

U1 instead contains pure theta=1 and theta=2 signals:

AD=(0.8,0,0)
BC=(0,0.8,0).

Thus the couplings allocate discriminative power differently.

Same source marginals:
E1,E2.

Different joint coupling:
different decision advantages.

---

# 3. BROJA PID FOR THE SAME PAIR

Let:
T=theta,
Y1=E1 output,
Y2=E2 output.

Pairwise mutual informations are identical:

I(T;Y1)=I(T;Y2)
≈0.4790826500 bits.

BROJA fixes the pair marginals:
P(T,Y1), P(T,Y2)

and optimizes over all compatible joint couplings.

For this channel pair, parameterize:

t_i=P(A,C|theta=i),
0<=t_i<=0.1.

Numerical convex optimization gives:

t*≈
(0.06234639,
 0.06234639,
 0.00149208).

At this optimizer:

I_union
=
min_Q I_Q(T;Y1,Y2)
≈0.8657478384 bits.

This is the BROJA/union-information optimizer for the fixed pair marginals.

---

# 4. BROJA PID VALUES

Because the pair marginals are identical for U0 and U1,
BROJA redundancy and unique information are identical in both.

Unique information:

UI1
=
I_union - I(T;Y2)
≈0.3866651884 bits.

UI2
=
I_union - I(T;Y1)
≈0.3866651884 bits.

BROJA redundancy:

R
=
I(T;Y1)-UI1
≈0.0924174616 bits.

Equivalently:

R
=
I(T;Y1)+I(T;Y2)-I_union.

## U0

Joint mutual information:

I_U0(T;Y1,Y2)
≈0.9500009813 bits.

Synergy:

S_U0
=
I_U0 - I_union
≈0.0842531429 bits.

PID:

R    ≈0.0924174616
UI1  ≈0.3866651884
UI2  ≈0.3866651884
S    ≈0.0842531429

Sum:
≈0.9500009813 bits.

## U1

Joint mutual information:

I_U1(T;Y1,Y2)
≈1.1089854909 bits.

Synergy:

S_U1
=
I_U1 - I_union
≈0.2432376525 bits.

PID:

R    ≈0.0924174616
UI1  ≈0.3866651884
UI2  ≈0.3866651884
S    ≈0.2432376525

Sum:
≈1.1089854909 bits.

## Conditional-independence coupling, for comparison

t_ind=(0.09,0.09,0.01).

I_ind
≈0.8860423278 bits.

S_ind
≈0.0202944894 bits.

Thus:

same pairwise channels
->
same BROJA redundancy and unique information,

but:

different coupling
->
different synergy.

This is a direct numerical realization of:

MARGINAL INFORMATION != JOINT INFORMATION.

---

# 5. CONNECTION BETWEEN NO LUB AND PID

Blackwell order asks whether one channel dominates another for EVERY decision problem.

A lattice join would be a canonical least channel dominating both sources.

Our pair has no such join.

Therefore:

there is no canonical CHANNEL-VALUED union generated purely by the Blackwell order.

However BROJA / union-information optimization can still produce a SCALAR union-information value:

I_union
=
min over common-upper-bound-compatible couplings of mutual information.

Important distinction:

ORDER-THEORETIC JOIN
!=
SCALAR OPTIMIZER.

The minimizing channel/coupling need not be a least Blackwell upper bound.

For the present pair:

U* at t*
has the smallest mutual information found over the fixed-marginal coupling family,

but it is not a Blackwell LUB,
because no LUB exists.

Thus optimization adds a selection criterion:
MINIMIZE MUTUAL INFORMATION UNDER A FIXED PRIOR.

That criterion can choose an optimizer even when the partial order itself supplies no canonical join.

---

# 6. BLACKWELL REDUNDANCY VS BROJA REDUNDANCY

There is another order-based redundancy notion:

maximize I(T;Q)
over channels Q such that:

Q <=_Blackwell E1
and
Q <=_Blackwell E2.

For this specific pair, any common garbling Q is uninformative.

Reason:

For each output z of any garbling of E1:

P(z|theta)
lies in span{1,p}

where:

p=(0.9,0.1,0.1).

For any garbling of E2 it must also lie in:

span{1,q}

where:

q=(0.1,0.9,0.1).

But:

det[1,p,q]=0.64 !=0.

Therefore:

span{1,p} intersect span{1,q}
=
span{1}.

So every common-garbling output vector is constant across theta.

Hence:

I_cap^Blackwell=0.

This differs from BROJA redundancy:

R_BROJA≈0.0924174616 bits.

This is not an arithmetic error.

They are different redundancy constructions.

---

# 7. WHY FORCING ONE SET-ALGEBRA PID CAN FAIL

If one forced:

R=0

from Blackwell common-garbling redundancy

while also demanding the standard bivariate inclusion-exclusion four-atom identity,

then for U0:

co-information
=
I(T;Y1)+I(T;Y2)-I(T;Y1,Y2)
≈0.0081643188 bits.

Since:

co-information = R - S,

R=0 would imply:

S≈-0.0081643188 bits.

Negative synergy violates local positivity.

This is a concrete example of why:
- redundancy,
- union information,
- synergy

need not behave like literal set intersection/union under one universal inclusion-exclusion rule.

---

# 8. LATTICE CONDITIONS

## A — Binary TARGET / hidden state

If:

|Theta|=2,

the Blackwell orders coincide with the relevant zonotope/decision orders and,
modulo Blackwell equivalence,
form a lattice.

Thus binary target state spaces are a special globally lattice-like case.

Critical distinction:

BINARY OUTPUT IS NOT ENOUGH.

Our E1 and E2 each have binary outputs,
but:

|Theta|=3,

and no LUB exists.

## B — Deterministic experiments

A deterministic experiment corresponds to a partition of the target state space.

Ordered by refinement,
partitions form a lattice.

The join/common refinement is obtained by intersecting partition cells.

This is why the earlier deterministic 3-state example had a clean canonical refinement.

## C — Comparable pairs

If:

E1 >=_Blackwell E2,

then the LUB of the pair is simply E1
and the GLB is E2.

So even outside a globally lattice-like environment,
specific comparable pairs have joins/meets.

## D — Restricted subfamilies

A restricted family of channels may form a sublattice if it is closed under its relevant join/meet operations.

But this must be proved for the chosen family;
it cannot be assumed from the full Blackwell order.

---

# 9. PID INTERPRETATION OF THE COUPLINGS

The fixed channels E1,E2 determine:
- what each source knows individually;
- which decision tasks each can solve alone.

The coupling determines:
- how their errors align;
- what becomes available only jointly.

Therefore synergy is naturally coupling-sensitive.

In this example:

U1 creates substantially more BROJA synergy than U0:

0.24324 bits
vs
0.08425 bits.

Yet each wins a different decision problem.

Therefore:

MORE SYNERGY
DOES NOT MEAN
BLACKWELL-BETTER FOR ALL TASKS.

This is a major distinction.

Synergy is a decomposition quantity;
Blackwell dominance is a universal decision-order statement.

---

# H157 — NO LUB DOES NOT MEAN NO UNION VALUE

A partial order can fail to provide a canonical least common upper-bound channel,
while a scalar optimization still has a minimum.

The optimization criterion supplies information that the order does not.

---

# H158 — SYNERGY LIVES IN COUPLING, UNIQUE INFORMATION LIVES IN MARGINAL CHANNEL ASYMMETRY

For BROJA:
pairwise target-source marginals fix unique/redundant terms.

Changing only source-source conditional coupling changes synergy.

The current pair demonstrates this exactly.

---

# H159 — DECISION SUPERIORITY AND SYNERGY ARE DIFFERENT AXES

U1 has more BROJA synergy than U0,
but U0 is superior for the theta=3 detection loss.

Therefore no scalar synergy score can replace the Blackwell decision order.

---

# H160 — LATTICE FAILURE IS A TARGET-DIMENSION PHENOMENON, NOT AN OUTPUT-COUNT PHENOMENON

Binary target:
lattice.

Three-state target:
non-lattice can already appear,
even with binary source outputs.

Our pair is an explicit witness.

---

# REFERENCES / EXTERNAL GROUNDING

- Bertschinger & Rauh, "The Blackwell relation defines no lattice", arXiv:1401.3146.
- Bertschinger et al., "Quantifying Unique Information", Entropy 2014.
- Kolchinsky, "A Novel Approach to the Partial Information Decomposition", Entropy 2022 / arXiv:1908.08642.

---

# NEXT KNOT

Stay on this exact pair.

Compare candidate fusion selectors:

1. minimum mutual information / BROJA union;
2. conditional independence;
3. maximum entropy;
4. minimum decision regret over a chosen task family;
5. physical coupling.

Question:

Do these selectors choose different joint couplings?

If yes:

"best fusion"

is itself criterion-relative.

No domain expansion.
