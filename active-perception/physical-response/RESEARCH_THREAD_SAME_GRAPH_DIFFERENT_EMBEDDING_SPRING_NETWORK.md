# THOTH OPEN RESEARCH — SAME GRAPH, DIFFERENT EMBEDDING: SPRING NETWORK TEST

Date: 2026-10-04
Owner: THOTH
Status: NON-CANONICAL / PURE MATHEMATICAL-PHYSICAL RESEARCH

## Question

Can the exact same abstract graph produce different physical response solely because its embedding geometry changes?

We test the smallest clean case.

---

# 1. Abstract graph

Three nodes:

1,2,3

with springs on all three edges:

(1,2), (2,3), (3,1).

So the graph is K3, a triangle.

Keep:
- same graph;
- same spring constants k;
- same masses;
- same boundary type.

Change only the node coordinates.

---

# 2. Embedding A — equilateral triangle

Coordinates:

r1=(0,0)
r2=(1,0)
r3=(1/2,sqrt(3)/2).

All edge lengths equal 1.

For a central-force spring network, the small-displacement stiffness contribution of edge ij is:

K_ij = k (n_ij n_ij^T)

placed into the standard block pattern:

[ +K_ij  -K_ij
  -K_ij  +K_ij ]

where n_ij is the unit vector along the edge.

Because the three edge directions are separated symmetrically,
the network has isotropic in-plane response after removing rigid modes.

---

# 3. Embedding B — flattened triangle

Coordinates:

r1=(0,0)
r2=(1,0)
r3=(1/2,epsilon)

with small epsilon>0.

The graph is STILL K3.

But the two diagonal edge directions are approximately horizontal:

n_13 ≈ (1, 2epsilon)
n_23 ≈ (-1, 2epsilon)

after normalization to first order.

Their vertical components shrink with epsilon.

Therefore vertical restoring stiffness becomes much smaller than horizontal stiffness.

In the limit:

epsilon -> 0,

the triangle approaches a collinear geometry.

The graph remains connected,
but the physical network approaches a mechanism / floppy configuration in the transverse direction.

Thus:

SAME GRAPH
+ DIFFERENT EMBEDDING
->
DIFFERENT STIFFNESS SPECTRUM.

---

# 4. Scaling of transverse stiffness

For the two slanted springs, vertical directional factor is approximately:

n_y ≈ 2epsilon

for small epsilon.

Spring-energy contribution for a vertical displacement delta y scales like:

k (n_y delta y)^2

so each diagonal spring contributes approximately:

4k epsilon^2 delta y^2.

With two diagonal springs:

E_vertical ~ 8k epsilon^2 delta y^2

up to geometry/boundary prefactors.

Hence the effective transverse stiffness scales as:

k_eff,vertical = O(epsilon^2).

As epsilon -> 0:

k_eff,vertical -> 0.

But connectivity has not changed at all.

---

# H170 — TOPOLOGY DOES NOT FIX METRIC STIFFNESS

Graph connectivity determines which nodes interact.

It does not determine:
- interaction direction;
- edge length;
- angle;
- mechanical leverage.

Therefore topology alone is insufficient for metric-dependent physics.

---

# H171 — GEOMETRIC DEGENERACY CAN CREATE NEAR-ZERO MODES WITHOUT EDGE REMOVAL

A network can approach a floppy/soft mode continuously by changing embedding,
without changing graph topology.

Thus:
STRUCTURAL FRAGILITY
can be geometric,
not only topological.

---

# 5. Transformation classes

Rigid rotation:
same stiffness eigenvalues.

Rigid translation:
same physics.

Reflection:
same spectrum in isotropic materials.

Uniform scaling:
if spring constants are ideal constants independent of length,
directional stiffness spectrum may preserve ratios;
in real materials, k can depend on length, so scaling changes physics.

Shape deformation:
generally changes stiffness matrix.

Therefore the meaningful invariance group depends on the constitutive law.

---

# 6. Connection to Rodin coil

Exact analogy:

Abstract winding-order graph:
which node follows which.

Embedding:
actual 3D wire coordinates.

Electromagnetic response:
depends on spatial tangent directions and distances.

Thus:
same symbolic route
can yield different field if embedded differently.

The spring-network example proves the abstract point with a simpler physical law.

---

# 7. Connection to spider webs

A web can preserve its connectivity pattern while anchor points shift.

Consequences can include:
- altered tension distribution;
- changed modal frequencies;
- anisotropic deformation;
- changed energy dissipation;
- changed prey-impact response.

Therefore a spider may preserve a generative/topological grammar while tuning mechanics through geometry.

This does NOT establish any specific natural invariant yet.

---

# 8. Current spool refinement

Previous:
ABSTRACT RULE VS PHYSICAL EMBODIMENT.

Now:

ABSTRACT RELATION
+
EMBEDDING GEOMETRY
+
CONSTITUTIVE LAW
->
PHYSICAL RESPONSE.

The graph defines possibility of coupling.

The embedding defines direction/metric.

The material law defines force/field response.

---

# H172 — PHYSICAL MEANING LIVES IN THE TRIPLE

A better primitive object is:

(G, phi, constitutive law)

not G alone.

Two systems can be:
graph-isomorphic
but physically non-equivalent.

---

# 9. Next exact knot

Hold graph and embedding fixed.

Change only constitutive law.

Question:

Can the same geometry support qualitatively different response classes
(elastic, viscoelastic, nonlinear, hysteretic)?

If yes,
then geometry is still not the final spool.

This will complete the three-layer decomposition:

RELATION
-> EMBEDDING
-> MATERIAL LAW.

No domain expansion.
