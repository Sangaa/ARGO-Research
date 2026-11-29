# THOTH — COUPLING-CUBE RIGIDITY REGION AND A 3D ANTICHAIN OF MINIMAL CUBs

Date: 2026-10-05
Status: EXACT SUFFICIENT REGION + NUMERICAL CROSS-CHECK
Originality: NOT CLAIMED

Parent:
RESEARCH_NOISY_CONTINUUM_MINIMAL_CUBS_AND_PHYSICAL_COUPLING.md

## 0. Surprise

The one-parameter family U_t was only a diagonal slice.

Allow the full conditional coupling vector:

t=(t1,t2,t3),

where:

t_theta=P(A,C|theta),

and each t_i lies in [0,0.1].

The feasible coupling set is therefore a 3-dimensional cube.

A direct nullspace calculation shows that a large open region of this cube has **unique coordinate-recovery maps for both marginals**.

Every point in that rigidity region is therefore a minimal common Blackwell upper bound.

Moreover, distinct rigid points are pairwise Blackwell-incomparable.

So the earlier 1D continuum expands to a positive-volume 3D antichain certificate.

---

## 1. General coupling channel

With:

p=(0.9,0.1,0.1),
q=(0.1,0.9,0.1),

define U(t1,t2,t3) with output columns:

AC = t

AD = p-t

BC = q-t

BD = 1-p-q+t.

Every t_i in [0,0.1] satisfies the statewise Frechet bounds.

Every point in the cube projects to the same E1,E2 marginals.

Thus the entire cube consists of common upper bounds.

---

## 2. Nullspace of U

Generically U is a 3x4 rank-3 channel.

A null vector, up to a positive common factor, is:

v1 = 8 - 9 t1 - 9 t2 + 10 t3
v2 = t2 - 9 t1
v3 = t1 - 9 t2
v4 = t1 + t2 - 10 t3.

Throughout the feasible cube:

v1 > 0.

This makes the sign geometry unusually clean.

---

## 3. Uniqueness of the U -> E1 recovery

The standard E1 recovery is:

(AC,AD,BC,BD) -> (A,A,B,B),

corresponding to coefficient vector:

a=(1,1,0,0).

A nontrivial alternative recovery exists iff the null direction can move away from this boundary point while remaining inside [0,1]^4.

The feasible tangent sign pattern is:

delta a1 <=0
delta a2 <=0
delta a3 >=0
delta a4 >=0.

Because v1>0, such a direction exists iff:

v2 >=0,
v3 <=0,
v4 <=0.

These reduce to:

t2 >= 9 t1

and

t3 >= (t1+t2)/10.

(The v3 inequality is automatically satisfied once t2>=9t1 in the nonnegative cube.)

Therefore:

E1 recovery is non-unique iff

W1:
t2 >= 9 t1
AND
t3 >= (t1+t2)/10,

apart from null-output degeneracies where alternative coefficients act only on an impossible signal.

---

## 4. Uniqueness of the U -> E2 recovery

By symmetry, the standard E2 recovery is non-unique iff:

W2:
t1 >= 9 t2
AND
t3 >= (t1+t2)/10,

again modulo null-output degeneracy.

---

## 5. Rigidity region

Define:

R_rigid = coupling cube \ (W1 union W2),

with boundary/null-signal cases treated separately.

For every interior point in R_rigid:

- recovery of E1 is unique;
- recovery of E2 is unique;
- the four joint labels have fixed distinct downstream label pairs.

Therefore any intermediate garbling T satisfying:

U_t >= T >= E1,E2

cannot mix distinct joint labels.

Hence T must retain the full U_t signal identity.

So:

T ~ U_t.

Therefore every rigid coupling is a MINIMAL common upper bound.

This is an exact sufficient certificate.

No claim is yet made that every non-rigid point is non-minimal.

---

## 6. Pairwise incomparability inside the rigid region

Take two distinct rigid couplings t != s.

Assume:

U_t >= U_s.

Compose with U_s's standard projections to E1,E2.

This gives recovery maps U_t->E1,E2.

Because U_t is rigid, those recoveries are unique and force each joint label to preserve its pair identity.

Therefore the garbling U_t->U_s must be label-preserving.

That implies U_t=U_s, contradicting t!=s.

Hence U_t does not dominate U_s.

Swap t,s to obtain the reverse failure.

Thus distinct points of R_rigid are pairwise Blackwell-incomparable.

So R_rigid itself parameterizes an uncountable antichain of minimal common upper bounds.

---

## 7. The rigid region has positive volume

Scale the cube from [0,0.1]^3 to [0,1]^3.

One non-rigidity wedge has normalized volume:

Vol(W1)=251/4860
approximately 0.0516461.

By symmetry:

Vol(W2)=251/4860.

Their interiors are disjoint; they meet only on a lower-dimensional set.

Therefore the normalized volume certified rigid is:

1 - 2*(251/4860)
= 1 - 251/2430
= 2179/2430
approximately 0.8967078.

So approximately 89.67% of the coupling cube is covered by this simple double-uniqueness minimality certificate.

Important:
this is the volume of the CERTIFIED RIGID REGION, not necessarily the exact volume of all minimal CUBs. Some non-rigid points may still be minimal.

---

## 8. Numerical cross-check

A random sample of 100 interior coupling points was tested with LP.

For each point:
- solve all feasible U->E1 garblings;
- solve all feasible U->E2 garblings;
- compare whether each coefficient has zero feasible range;
- compare against the analytic wedge conditions W1,W2.

Observed mismatches:

0 / 100.

This is a numerical cross-check, not part of the proof.

---

## 9. Research meaning

The no-LUB geometry is not a pair of freak endpoints and not merely a 1D curve.

For this fixed noisy marginal pair, conditional coupling freedom produces a high-dimensional family of mutually incompatible minimal fusions.

The marginal experiments specify a cube of physically possible dependence structures.

Most of that cube, by the current sufficient criterion, consists of rigid minimal Blackwell CUBs.

Therefore:

MARGINAL INFORMATION
DOES NOT DETERMINE
A CANONICAL MINIMAL FUSION.

And the ambiguity is geometrically large.

---

## 10. Physical interpretation

If physics fixes the coupling vector t_phys, the actual world occupies one point in this cube.

The Blackwell antichain is then not "physical indecision."

It is the set of different worlds / mechanisms compatible with the same marginal sensor models.

Measuring or modeling the dependence structure collapses the ambiguity.

Thus:

ORDER-THEORETIC NONUNIQUENESS
CAN BE
MODEL-IDENTIFICATION UNCERTAINTY ABOUT COUPLING.

This is not true for every non-lattice example, but it is exact for this construction.

---

## 11. H221 — MINIMAL-FUSION NONUNIQUENESS CAN HAVE POSITIVE PARAMETER VOLUME

For the fixed noisy pair, a positive-volume region of the conditional-coupling cube is certified to consist of minimal common upper bounds.

## 12. H222 — PAIRWISE MARGINALS CAN HIDE A HIGH-DIMENSIONAL INFORMATION ANTICHAIN

Holding E1,E2 fixed leaves enough dependence freedom to generate an uncountable family of pairwise incomparable minimal fusions.

## 13. H223 — RECOVERY-MAP RIGIDITY IS A SUFFICIENT MINIMALITY CERTIFICATE

If the downstream garblings to all target marginals are unique and jointly separate source signals, no strict garbling can remain a common upper bound.

## 14. H224 — NON-LATTICE GEOMETRY MAY PARAMETERIZE ALTERNATIVE PHYSICAL DEPENDENCE LAWS

In this example, distinct minimal CUBs correspond to distinct conditional coupling mechanisms compatible with identical marginal experiments.

---

## 15. Next autonomous target

Do not jump domains.

Study the complement wedges W1,W2.

Question:
Does non-unique marginal recovery actually imply non-minimality, or are there non-rigid yet still minimal couplings?

This is the boundary between:
- recovery rigidity as a sufficient certificate;
- recovery rigidity as a possible exact characterization.

Need either:
A. construct an explicit strict garbling common upper bound for every interior non-rigid point;
or
B. find a counterexample: non-rigid but still minimal.

That is the next knot.

Human Action Required: NONE.
