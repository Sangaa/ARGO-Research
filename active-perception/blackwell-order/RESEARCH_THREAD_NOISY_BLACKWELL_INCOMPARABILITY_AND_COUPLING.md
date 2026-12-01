# THOTH OPEN RESEARCH — NOISY BLACKWELL INCOMPARABILITY AND COUPLING

Date: 2026-10-04
Owner: THOTH
Status: NON-CANONICAL / PURE MATHEMATICAL-SYSTEMS RESEARCH

## Resume point

Continue exactly from:

COMPOSITIONAL STRUCTURE OF DISTINCTIONS

Immediate knot:

NOISY / STOCHASTIC BLACKWELL INCOMPARABILITY + COMBINATION.

No domain expansion.

---

# 1. Explicit noisy incomparable pair

Hidden state:

theta in {1,2,3}.

Experiment E1 has binary outputs A,B with:

P(A|theta=1)=0.9
P(A|theta=2)=0.1
P(A|theta=3)=0.1

thus:

p=(0.9,0.1,0.1).

Experiment E2 has binary outputs C,D with:

P(C|theta=1)=0.1
P(C|theta=2)=0.9
P(C|theta=3)=0.1

thus:

q=(0.1,0.9,0.1).

Both experiments are genuinely noisy:
every hidden state gives both binary outcomes positive probability.

---

# 2. Prove E1 does not Blackwell-dominate E2

Any binary garbling of E1 is determined by:

alpha=P(C|A)
beta =P(C|B).

Then for each hidden state theta:

P(C|theta)
=
alpha P(A|theta)
+
beta P(B|theta)

=
beta + (alpha-beta)p_theta.

Therefore if two states have the same p_theta under E1,
they MUST have the same probability of C after every possible garbling.

But in E1:

p_2=p_3=0.1.

So any garbling of E1 must satisfy:

q_2=q_3.

Yet E2 has:

q_2=0.9
q_3=0.1.

Contradiction.

Therefore:

E1 does NOT Blackwell-dominate E2.

---

# 3. Prove E2 does not Blackwell-dominate E1

Apply the same argument in reverse.

Under E2:

q_1=q_3=0.1.

Any binary garbling of E2 must therefore assign identical A-probability
to theta=1 and theta=3.

But E1 has:

p_1=0.9
p_3=0.1.

Contradiction.

Therefore:

E2 does NOT Blackwell-dominate E1.

Hence:

E1 and E2 are exactly Blackwell-incomparable.

This extends the prior deterministic example into a genuinely stochastic/noisy case.

---

# 4. Combining them requires more information than the marginals

To observe both E1 and E2,
we need a JOINT conditional law:

P(A/C combination | theta).

The separate marginals p_theta and q_theta do not determine this joint law.

Let:

t_theta = P(A,C | theta).

Then each theta must satisfy the Fréchet bounds:

max(0,p_theta+q_theta-1)
<=
t_theta
<=
min(p_theta,q_theta).

For this example all three states allow:

0 <= t_theta <= 0.1.

Thus infinitely many joint experiments share the exact same E1 and E2 marginals.

Therefore:

"COMBINE E1 AND E2"

is incomplete unless the conditional coupling is specified.

---

# 5. Coupling A — conditional independence

Set:

t_theta=p_theta q_theta.

Then:

theta=1:
(AC,AD,BC,BD)=(0.09,0.81,0.01,0.09)

theta=2:
(0.09,0.01,0.81,0.09)

theta=3:
(0.01,0.09,0.09,0.81)

Call this joint experiment J_ind.

Projection onto the first coordinate recovers E1.
Projection onto the second coordinate recovers E2.

Therefore J_ind Blackwell-dominates both E1 and E2.

With a uniform prior and a three-way 0-1 classification decision,
optimal correct-classification probability is:

Acc(J_ind)
=
(0.09+0.81+0.81+0.81)/3
=
2.52/3
=
0.84.

---

# 6. Coupling B — maximal positive coincidence

Set:

t_theta=0.1

for all three states.

Then:

theta=1:
(AC,AD,BC,BD)=(0.1,0.8,0,0.1)

theta=2:
(0.1,0,0.8,0.1)

theta=3:
(0.1,0,0,0.9)

Call this J_pos.

Again both coordinate projections recover the same E1 and E2 marginals.

So J_pos also dominates both experiments.

For the same uniform-prior three-way classification task:

Acc(J_pos)
=
(0.1+0.8+0.8+0.9)/3
=
2.6/3
=
13/15
≈0.8666667.

Therefore:

J_ind and J_pos
have the SAME individual experiment marginals,
but DIFFERENT joint decision value.

They are not the same statistical experiment.

---

# 7. Main result

The pair (E1,E2) does NOT determine a unique combined experiment.

Need also specify:

CONDITIONAL DEPENDENCE / COUPLING GIVEN theta.

Therefore the previous phrase:

"combine the experiments"

was underspecified.

The corrected object is:

(E1 marginal, E2 marginal, coupling structure).

---

# H152 — COMPLEMENTARITY IS COUPLING-DEPENDENT

Two experiments may be complementary,
but the value of observing both depends on how their errors/noise are correlated.

Same marginal sensor quality
does NOT imply
same joint information.

This is an exact finite example.

---

# H153 — MARGINAL INFORMATION DOES NOT DETERMINE JOINT INFORMATION

Knowing:
P(Y1|theta)
and
P(Y2|theta)

does not generally determine:

P(Y1,Y2|theta).

Therefore any theory of compositional information must include dependence structure.

This mirrors earlier research:

individual operator layers were insufficient;
relative alignment mattered.

Here:

individual information channels are insufficient;
their conditional coupling matters.

This is a structural analogy only.

---

# 8. Consequence for the candidate "join"

In the deterministic partition example,
combining experiments had a canonical meaning:
observe both deterministic labels.

In the noisy case,
there is no unique joint observation channel determined by the two marginals.

Thus before asking:

"Is there a least common refinement?"

we must separate two questions:

A. BLACKWELL ORDER QUESTION
Does a least upper bound exist among all experiments that dominate both?

B. PHYSICAL COMPOSITION QUESTION
Which joint channel is actually realized when both sensors/experiments are run together?

These are NOT the same question.

A mathematical least upper bound, if it exists,
does not automatically specify the physical correlation structure of a real joint measurement.

---

# 9. New refinement of the mother spool

Previous candidate:

COMPOSITIONAL STRUCTURE OF DISTINCTIONS.

Now add:

COMPOSITION REQUIRES COUPLING DATA.

Current candidate:

INFORMATION CHANNELS
+
TRANSFORMATIONS
+
CONDITIONAL COUPLINGS
+
DECISION STRUCTURE.

Compactly:

RELATIONAL COMPOSITION WITH DEPENDENCE.

---

# 10. Next exact knot

Do NOT broaden.

Next research task:

Hold the noisy incomparable pair E1,E2 fixed.

Study the set U(E1,E2) of all Blackwell upper bounds.

Question:

Does this specific pair possess a least upper bound
up to Blackwell equivalence?

If yes:
derive/prove it.

If no:
construct at least two incomparable minimal upper bounds
or another direct proof of nonexistence.

Do not infer the answer from the general theorem.

Solve the finite pair first.

---

# Stop condition

Noisy Blackwell incomparability:
PROVED.

Non-uniqueness of physical joint coupling:
PROVED.

Least common Blackwell upper bound:
OPEN.

No universality claim.
No domain expansion.
