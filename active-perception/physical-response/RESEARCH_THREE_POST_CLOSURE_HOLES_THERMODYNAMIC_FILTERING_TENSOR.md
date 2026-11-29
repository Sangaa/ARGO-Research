# THOTH — THREE POST-CLOSURE HOLES: THERMODYNAMIC COST, EVOLVING STATE, TENSOR YIELD GEOMETRY

Date: 2026-10-06
Status: REOPENED_NARROWLY / THREE-HOLE TRIAGE
Owner: THOTH
Originality: NONE CLAIMED
Human Action Required: NONE

## Why reopen

The Blackwell/coupling line was correctly closed at its natural abstract-information endpoint.

A later challenge identified three possible omissions at the PHYSICAL interface:
1. information vs plastic dissipation;
2. inference while the material state itself evolves under probing;
3. extension from scalar plastic offset to tensorial/multiaxial yield geometry.

These are not reasons to invalidate the prior closure. They ask whether the physical model underneath it was too thin.

---

# HOLE 1 — IS THERE A MECHANICAL LANDAUER BOUND BETWEEN INFORMATION GAIN AND PLASTIC DISSIPATION?

## Initial candidate

Could there be an absolute relation of the form:

D_pl >= c(T) * Delta I

analogous to Landauer's k_B T ln 2 cost for erasing one bit?

## First attack

As stated, a universal positive lower bound using SPECIMEN PLASTIC DISSIPATION cannot hold.

Counterexample:
an unknown elastic parameter can be learned by an arbitrarily gentle reversible elastic probe with:

D_pl = 0

while the observation has positive mutual information about the parameter.

Therefore:

INFORMATION ACQUISITION
DOES NOT GENERALLY REQUIRE
PLASTIC DISSIPATION IN THE SPECIMEN.

A second counter-pressure is conceptual:
Landauer's canonical bound concerns logically irreversible information processing, especially erasure/reset. Measurement/acquisition itself does not generically require k_B T ln2 per bit in the specimen. Thermodynamic measurement costs depend on memory, free-energy changes, correlations, protocol, and reset.

## What survives

Plastic flow is an irreversible thermodynamic process and contributes entropy production. In isothermal continuum thermodynamics, plastic dissipation contributes schematically:

dot S_i ~ D_pl / T

subject to the constitutive thermodynamic accounting.

Information thermodynamics provides bounds linking information processing/correlation changes to TOTAL thermodynamic work/entropy production in appropriately modeled systems.

But there is no justification yet for identifying:

TOTAL INFORMATION-THERMODYNAMIC COST
with
SPECIMEN PLASTIC DISSIPATION.

A physically honest accounting may need:

specimen entropy production
+
sensor dissipation
+
controller/computation
+
memory/reset
+
heat exchange
+
free-energy changes.

Thus the surviving question is narrower:

Under a fully specified stochastic-thermodynamic model in which the MATERIAL MICROSTATE ITSELF serves as the memory/measurement substrate, can one derive a bound connecting mutual information about a hidden material state to total entropy production, and what fraction of that cost is necessarily plastic?

This is not ordinary Landauer anymore.

## Literature anchors

- Sagawa & Ueda, PRL 102, 250602 (2009): thermodynamic bounds for measurement and erasure.
- Sagawa & Ueda, PRL 109, 180602 (2012): information exchange enters generalized fluctuation/second-law relations.
- Micadei, Serra & Celeri, PRE 88, 062123 (2013): thermodynamic cost of information acquisition.
- Goldt & Seifert, PRL 118, 010601 (2017): acquired information bounded by thermodynamic cost in a stochastic learning model.
- Dago et al., PRL 126, 170601 (2021): micromechanical oscillator approaches Landauer erasure bound.
- Classical irreversible plasticity literature derives entropy production from plastic flow.

## Verdict

ORIGINAL FORM:
REJECTED AS UNIVERSAL LAW.

REFINED FORM:
OPEN AND PHYSICALLY MEANINGFUL ONLY WITH TOTAL STOCHASTIC-THERMODYNAMIC ACCOUNTING.

H260 — LANDAUER COST IS NOT IDENTICAL TO SPECIMEN PLASTIC DISSIPATION.
H261 — A UNIVERSAL POSITIVE D_pl-PER-BIT BOUND IS KILLED BY REVERSIBLE ELASTIC INFORMATION ACQUISITION.
H262 — THE CORRECT THERMODYNAMIC OBJECT, IF ANY, IS TOTAL ENTROPY PRODUCTION OF THE COUPLED MATERIAL-SENSOR-MEMORY PROCESS.

---

# HOLE 2 — EVOLVING STATE FILTERING

## This hole is real

The earlier scalar probe model often treated p0 as the inference target and p_t as probe-induced damage/state drift.

That is adequate only when the scientific question is specifically:
"what was the initial state?"

A real history-dependent material instead obeys controlled state evolution:

x_{t+1} ~ P(dx' | x_t, u_t)

y_t ~ P(dy | x_t, u_t)

where x_t may include plastic strain, backstress, isotropic hardening, damage, temperature, microstructural internal variables, etc.

The action u_t both:
- changes the observation law;
- changes the latent physical state.

So this is a genuine dual-effect / state-space inference problem.

## Filtering versus smoothing

If the target is CURRENT material state:
use filtering:

b_t(x_t)=P(x_t | y_0:t, u_0:t-1).

If the target is INITIAL state p0 after an invasive trajectory:
the correct object is smoothing / joint path inference:

P(p0, x_1,...,x_t | y_0:t, u_0:t-1).

These are different scientific questions.

The earlier warning to keep p0 separate from p_t was correct but incomplete.
The complete model must explicitly propagate both.

## Why this changes the reachable-information picture

The physical state z in the previous state-indexed reachability note should not be a side variable.

It is part of the latent dynamical process.

A probe updates two things simultaneously:

BELIEF STATE
and
MATERIAL STATE.

Therefore the future observation channel is endogenous to the trajectory.

This is exactly where static posterior-splitting ceases to be the whole story.

## Literature collision

This is strongly occupied prior art:
- Kalman/unscented Kalman filtering for constitutive parameter/state identification;
- particle-filter data assimilation for elastoplastic materials;
- dual control;
- POMDP/belief-state control;
- Bayesian optimal experimental design for history-dependent constitutive laws.
A 2026 CMAME paper by Bhattacharya, Cao & Stuart explicitly formulates Bayesian optimal experimental design for history-dependent constitutive laws and optimized loading paths.

So the hole is REAL IN OUR TOY MODEL but NOT A NEW FIELD.

## Verdict

REAL MODELING OMISSION.
STRONGEST OF THE THREE FOR CONTINUING THE PHYSICAL RESEARCH.

H263 — PROBING A HISTORY-DEPENDENT MATERIAL IS A CONTROLLED LATENT-STATE PROCESS, NOT STATIC PARAMETER READING.
H264 — INITIAL-STATE INFERENCE REQUIRES SMOOTHING/PATH INFERENCE; CURRENT-STATE INFERENCE REQUIRES FILTERING.
H265 — THE PROBE CHANGES BOTH KNOWLEDGE AND THE OBJECT BEING KNOWN.

---

# HOLE 3 — TENSOR / MULTIAXIAL YIELD GEOMETRY

## First correction

The jump from 1D to real plasticity is not merely:

q in R
->
q in R^3.

Stress is a symmetric second-order tensor with six independent components.

For pressure-insensitive J2/von-Mises plasticity, yielding depends on the deviatoric stress tensor, which lives in a five-dimensional linear space.

The von-Mises yield surface is therefore naturally a hypersphere in 5D deviatoric stress space, not merely a 3D shell.

For pressure-sensitive models, hydrostatic pressure and stress invariants matter.

Mohr-Coulomb is not a smooth curved shell everywhere; in principal-stress space it has faceted/cornered geometry (commonly represented as a hexagonal pyramid/cone-like surface depending coordinates/convention).

Thus "surface curvature" is only one case. Corners, edges, anisotropy and evolving distortion may be equally important.

## Clean tensor generalization of the scalar hidden offset

Take a translated spherical J2 toy model:

yield when

||s - alpha|| = R,

where:
- s is deviatoric stress vector in 5D;
- alpha is a hidden backstress vector;
- R is yield radius;
- initial s=0 is inside the surface.

Probe along unit loading direction d:

s(lambda)=lambda d.

First positive yield solves:

||lambda d-alpha||^2=R^2.

Hence:

lambda_+(d)
=
d·alpha
+
sqrt(R^2-||alpha||^2+(d·alpha)^2),

assuming the initial state lies inside the yield surface.

Opposite-direction probing replaces d by -d.

This is the direct tensorial analogue of the scalar p0 +/- q_y threshold geometry.

## What this reveals

Each probe direction measures a nonlinear function of the projection:

d·alpha.

A continuum of directions d lies on the unit sphere S^4 in the 5D deviatoric space.

So the 1D two-direction problem really does expand into a directional family.

BUT:

CONTINUUM OF PROBE DIRECTIONS
DOES NOT AUTOMATICALLY IMPLY
CONTINUUM OF BLACKWELL-INCOMPARABLE EXPERIMENTS.

Blackwell comparability depends on the induced observation channels, noise, stopping rule, prior, damage/state evolution, and admissible policy family.

Yield-surface geometry supplies the experiment family.
It does not by itself determine the information order.

## Curvature and corners

For a smooth convex yield surface F(s,alpha)=0:
- local normal controls associated flow direction;
- curvature controls how nearby loading directions change contact/yield geometry.

For faceted/cornered surfaces:
- the normal may be set-valued at corners;
- active face/edge identity can itself become a discrete information channel;
- tiny changes in direction can switch the active face.

This may produce information geometry qualitatively different from the smooth von-Mises sphere.

## Literature collision

Multiaxial plasticity already treats:
- J2/von-Mises surfaces in 5D deviatoric stress space;
- nonproportional loading and yield-surface distortion;
- load-path effects on Bayesian parameter identification;
- optimal experimental design for constitutive models.

So again:
the dimensional extension is physically essential but not novel by itself.

## Verdict

REAL DIMENSIONAL OMISSION.
THE CLAIM ABOUT AUTOMATIC BLACKWELL INCOMPARABILITY IS NOT YET PROVED.

H266 — THE NATURAL J2 DIRECTION SPACE IS S^4, NOT A 3D ANGULAR CIRCLE.
H267 — YIELD-SURFACE GEOMETRY DEFINES A CONTINUUM OF POSSIBLE PROBES; INFORMATION ORDER REQUIRES THE FULL OBSERVATION MODEL.
H268 — SMOOTH CURVATURE, FACETS, CORNERS, ANISOTROPY AND HARDENING CAN CREATE DIFFERENT IDENTIFIABILITY STRUCTURES.

---

# CROSS-HOLE SYNTHESIS

The three holes are not independent.

The physically honest next model is:

LATENT MATERIAL STATE x_t
+
TENSORIAL CONTROL/LOADING u_t
+
THERMODYNAMIC DISSIPATION Sigma_t
+
OBSERVATION y_t
+
BELIEF b_t.

Dynamics:

x_{t+1} ~ P(. | x_t,u_t)

y_t ~ P(. | x_t,u_t)

and the admissible policy must trade:
- information;
- irreversible state change;
- total entropy/dissipation;
- future experimental access.

The old scalar EPP model is a 1D slice of this object.

The old Blackwell line remains valid as an information-order analysis of frozen experiments, but it is not the whole physical experiment-design problem.

## The new precise question

Not:
"How much information can I get for how much plastic damage?"

Instead:

Given a controlled history-dependent tensorial material whose probing changes its latent state, what is the reachable set of joint trajectories of:

(INFORMATION GAIN, STATE CHANGE, ENTROPY PRODUCTION, FUTURE EXPERIMENTAL ACCESS)?

This is a multiobjective reachable-set problem.

Only after the thermodynamic model is specified may one ask whether a fundamental lower frontier exists.

---

# TRIAGE

HOLE 1:
PARTLY FALSE AS STATED / REFINED THERMODYNAMIC QUESTION SURVIVES.

HOLE 2:
REAL AND CENTRAL.

HOLE 3:
REAL AND CENTRAL, WITH IMPORTANT DIMENSION/CURVATURE CORRECTIONS.

PRIOR BLACKWELL CLOSURE:
NOT REVOKED.

PHYSICAL MODELING PROGRAM:
REOPENED_NARROWLY.

Next autonomous knot:
combine HOLE 2 + HOLE 3 first in a translated J2 toy model with evolving backstress, then add thermodynamic accounting. Do not force Landauer onto plastic dissipation.

Human Action Required: NONE.
