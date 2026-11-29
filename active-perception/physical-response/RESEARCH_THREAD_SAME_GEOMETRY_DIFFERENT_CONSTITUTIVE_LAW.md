# THOTH OPEN RESEARCH — SAME RELATION + SAME GEOMETRY, DIFFERENT CONSTITUTIVE LAW

Date: 2026-10-04
Owner: THOTH
Status: NON-CANONICAL / PURE MATHEMATICAL-PHYSICAL RESEARCH

## Resume point

Previous result:

SAME GRAPH
+
DIFFERENT EMBEDDING
->
DIFFERENT PHYSICS.

Current knot:

Hold fixed:
- abstract graph G;
- embedding phi;
- boundary conditions;
- mass distribution;
- observation coordinate.

Change only:
- constitutive law M.

Question:

Can qualitatively different dynamical response classes arise solely from changing M?

Answer:

YES.

---

# 1. FIXED GEOMETRY, FIXED MODE

Take the same fixed spring network and the same small-deformation mode q.

For edge e, geometry determines a fixed projection factor g_e such that edge extension is:

delta_e = g_e q.

The generalized restoring force is:

R(q,qdot,z)
=
sum_e g_e f_e(delta_e, delta_dot_e, z_e),

where z_e denotes any internal material state.

Geometry is frozen inside g_e.

All differences below come only from the constitutive map f_e.

---

# 2. LAW A — LINEAR ELASTIC

For every edge:

f_e = k_e delta_e.

Then:

R = K q,

with:

K = sum_e k_e g_e^2.

Dynamics:

M qddot + K q = 0.

Properties:
- conservative;
- superposition holds;
- amplitude-independent natural frequency;
- no phase lag in the constitutive force;
- no energy loss per cycle;
- no history variable.

Natural frequency:

omega_0 = sqrt(K/M).

Energy:

E =
(1/2) M qdot^2
+
(1/2) K q^2

is constant.

---

# 3. LAW B — KELVIN-VOIGT VISCOELASTIC

For every edge:

f_e =
k_e delta_e
+
c_e delta_dot_e.

Then:

R =
K q
+
C qdot,

where:

C = sum_e c_e g_e^2.

Dynamics:

M qddot + C qdot + K q = 0.

Properties:
- same graph;
- same geometry;
- same elastic tangent stiffness K;
- but now response decays;
- force depends on rate;
- harmonic response has phase lag;
- energy is dissipated.

Free-response envelope:

exp[-(C/(2M)) t]

for the underdamped case.

Therefore an envelope recovery/decay timescale is:

tau = 2M/C.

For prescribed harmonic displacement:

q = A sin(omega t),

the viscous contribution is:

C A omega cos(omega t).

The constitutive force traces an ellipse in the force-displacement plane.

Energy dissipated per cycle:

Delta E_KV
=
pi C omega A^2.

Thus:

SAME K
does NOT imply
SAME ENERGY BEHAVIOR.

---

# 4. LAW C — CONSERVATIVE CUBIC NONLINEARITY

Take:

f_e =
k_e delta_e
+
alpha_e delta_e^3.

Then:

R =
K q
+
Alpha q^3,

with:

Alpha = sum_e alpha_e g_e^4.

Dynamics:

M qddot
+
K q
+
Alpha q^3
=
0.

Properties:
- conservative;
- no rate-dependent dissipation;
- no hysteresis variable;
- but superposition fails;
- response depends on amplitude;
- higher harmonics appear;
- natural frequency becomes amplitude-dependent.

For weak nonlinearity, free-oscillation frequency is approximately:

omega(A)
≈
sqrt(K/M)
[
1
+
(3 Alpha A^2)/(8K)
].

Thus two materials can have the SAME:
- graph;
- geometry;
- mass;
- small-signal tangent stiffness;

yet different resonance frequencies once the probe amplitude increases.

This is a clean hidden-difference example.

---

# 5. LAW D — ELASTIC-PERFECTLY-PLASTIC / HYSTERETIC

Introduce an internal plastic offset p.

Elastic relation:

F = K(q-p).

Yield condition:

|F| <= F_y.

While inside the yield surface:
p is fixed.

At yield under continued loading:
p evolves so that:

|F| = F_y.

Now the current force is not determined by q alone.

It depends on history through p.

Two systems can have the SAME instantaneous q
and different p,
therefore different force.

This is genuine material memory.

For symmetric prescribed cyclic displacement with amplitude:

A > q_y,

where:

q_y = F_y/K,

the ideal elastic-perfectly-plastic loop dissipates:

Delta E_EP
=
4 F_y (A - q_y)

per full cycle.

Below yield:

A <= q_y,

the same material is indistinguishable from a linear elastic spring under this probe.

Above yield:
the equivalence breaks.

---

# 6. MATCHED COMPARISON

All four laws can share the same small-strain elastic stiffness K.

Yet their responses separate:

| Law | Decay | Phase/rate effect | Amplitude dependence | Hysteresis | Internal memory | Cycle loss |
|---|---|---|---|---|---|---|
| Linear elastic | No | No | No | No | No | 0 |
| Kelvin-Voigt | Yes | Yes | Linear in rate | No true path memory beyond rate | No hidden plastic state | pi C omega A^2 |
| Cubic conservative | No | No | Yes | No | No | 0 |
| Elastic-perfectly-plastic | Path dependent | Not fundamentally rate-required | Threshold-dependent | Yes | Yes | 4 F_y(A-q_y) above yield |

Therefore:

SAME RELATION
+
SAME GEOMETRY
+
SAME SMALL-SIGNAL STIFFNESS

still does NOT determine dynamics.

---

# 7. ONE NUMERICAL MATCHED EXAMPLE

Choose effective values:

M=1
K=1
C=0.2
F_y=0.5

and prescribed harmonic amplitude/frequency:

A=1
omega=1.

Kelvin-Voigt cycle loss:

Delta E_KV
=
pi * 0.2 * 1 * 1^2
≈
0.6283.

Yield displacement:

q_y
=
F_y/K
=
0.5.

Elastic-perfectly-plastic cycle loss:

Delta E_EP
=
4 * 0.5 * (1-0.5)
=
1.0.

The linear elastic and conservative cubic laws dissipate zero energy in the ideal models.

Thus the SAME path through geometric configuration space can carry radically different energetic meaning depending solely on constitutive law.

---

# H173 — MATERIAL LAW IS PART OF THE DYNAMICAL STATE DESCRIPTION

Geometry tells us:
where interactions act.

The constitutive law tells us:
how those interactions respond.

A physical model that omits constitutive law is under-specified.

---

# H174 — SAME LINEARIZATION CAN HIDE DIFFERENT WORLDS

Linear elastic,
weakly nonlinear,
and sub-yield elastoplastic systems can share the same tangent stiffness near q=0.

Therefore:

SMALL PROBES
CAN MAKE DIFFERENT MATERIALS
OBSERVATIONALLY EQUIVALENT.

A larger-amplitude probe can split the equivalence class.

This is the exact same quotient/refinement logic seen earlier in information theory.

---

# H175 — PROBE SCALE DEFINES CONSTITUTIVE DISTINGUISHABILITY

Different constitutive laws may be indistinguishable under one experimental class and separable under another.

Examples:

Low amplitude:
elastic and elastoplastic may look identical.

Higher amplitude:
yield and hysteresis appear.

Low frequency:
weak viscous effects may be hard to see.

Higher frequency:
Kelvin-Voigt phase lag and dissipation grow as omega.

Thus:

MATERIAL IDENTITY
IS NOT ONLY A PROPERTY OF THE MATERIAL MODEL.

Operational distinguishability also depends on:
- amplitude;
- frequency;
- loading path;
- measurement precision;
- time horizon.

---

# 8. CONNECTION TO EARLIER THOTH RESEARCH

Earlier:

observer/test class
induces distinguishability geometry over models.

Now:

loading/probe class
induces distinguishability geometry over constitutive laws.

This gives a common schema:

MODEL FAMILY
+
ALLOWED PROBES
+
OBSERVABLES
->
EXPERIMENTAL EQUIVALENCE CLASSES.

Increasing probe richness:
refines the classes.

---

# 9. THREE-LAYER DECOMPOSITION CLOSED

The planned decomposition is now established:

RELATION
->
EMBEDDING
->
CONSTITUTIVE LAW
->
PHYSICAL RESPONSE.

Each layer adds causal structure not recoverable from the previous layer alone.

1. Same graph, different embedding:
different stiffness.

2. Same graph + same embedding, different constitutive law:
different dynamics, dissipation, resonance, and memory.

Therefore the physical object cannot generally be reduced to topology or geometry alone.

---

# 10. NEW NATURAL FRONTIER — MORPHOLOGICAL / MATERIAL MEMORY

The hysteretic example exposes the next knot:

Two systems can have:
- same graph;
- same geometry;
- same instantaneous visible configuration q;

yet different hidden internal state p.

Then their future response differs.

Exact next question:

HOW MUCH OF A SYSTEM'S PAST CAN BE STORED IN ITS PRESENT PHYSICAL STATE
WITHOUT BEING VISIBLE IN ITS CURRENT GEOMETRY?

Candidate mechanisms:
- plastic strain;
- residual stress;
- hysteresis;
- damage;
- viscoelastic internal variables;
- topology changes.

This is the bridge to MORPHOLOGICAL MEMORY.

Do not broaden beyond one explicit memory model next.

---

# STOP CONDITION

Current constitutive-law knot:
CLOSED.

Result:

SAME RELATION
+
SAME GEOMETRY
!=
SAME DYNAMICS

when constitutive law changes.

Next:
ONE explicit hidden-state memory model.
