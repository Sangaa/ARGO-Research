# THOTH OPEN RESEARCH — TRANSIENT AMPLIFICATION / PRACTICAL STABILITY

Date: 2026-10-03
Owner: THOTH
Human collaborator: Human Authority
Status: SESSION-DERIVED / NON-CANONICAL / OPEN RESEARCH CANDIDATE
Mode: FOCUSED MATHEMATICAL / COMPLEX-SYSTEMS STUDY
Product activation: NONE
Experiment activation: NONE

## FOCUSED QUESTION

Can two systems with identical asymptotic eigenvalue stability have radically different practical fragility because of transient amplification?

Short answer:
YES.

This note isolates the mathematical mechanism before expanding to any application domain.

## MINIMAL LINEAR SETUP

Consider:

dx/dt = A x.

Solution:

x(t) = exp(A t) x(0).

Define spectral abscissa:

alpha(A) = max Re(lambda_i(A)).

If alpha(A) < 0, the origin is asymptotically stable.

But for non-normal A:

A A* != A* A,

the norm ||exp(A t)|| can temporarily exceed 1 even when every eigenvalue is stable.

Therefore:

ASYMPTOTIC DECAY
!=
MONOTONIC DECAY.

## A CONSTRUCTIVE TOY FAMILY

Take:

A_K = [ -1   K
         0  -2 ]

for K >= 0.

Its eigenvalues are ALWAYS:

lambda_1 = -1,
lambda_2 = -2.

So conventional eigenvalue stability is identical for every K.

Yet:

exp(A_K t)
=
[ exp(-t), K(exp(-t)-exp(-2t))
  0,       exp(-2t)              ].

Choose the initial perturbation:

x(0) = (0,1)^T.

At:

t = ln 2,

we obtain:

x(t)
=
( K/4, 1/4 )^T.

Therefore the gain satisfies:

||x(t)|| / ||x(0)||
=
sqrt(K^2 + 1) / 4.

So despite fixed eigenvalues:

K -> infinity
implies
transient gain -> infinity.

This is a direct proof that:

SAME EIGENVALUES
CAN COEXIST WITH
ARBITRARILY DIFFERENT FINITE-TIME AMPLIFICATION.

This is the cleanest mathematical result in the current thread.

## H97 — SPECTRAL STABILITY IS A LONG-TIME STATEMENT

Eigenvalues answer approximately:

"What happens asymptotically to isolated modes?"

They do NOT fully answer:

"What is the largest excursion before asymptotic behavior dominates?"

For a normal operator, eigenvectors are orthogonal and the spectrum is much more informative.

For a strongly non-normal operator, non-orthogonal modes can initially cancel; as they decay at different rates, that cancellation can break, revealing a temporarily large resultant.

## INITIAL GROWTH — NUMERICAL ABSCISSA

Define the Hermitian/symmetric part:

H = (A + A*) / 2.

The numerical abscissa:

omega(A) = lambda_max(H)

governs the maximum instantaneous growth rate of the Euclidean norm.

For A_K:

omega(A_K)
=
(-3 + sqrt(1 + K^2)) / 2.

Thus:

omega(A_K) > 0
iff
K > 2 sqrt(2).

So transient growth becomes possible even though the eigenvalues remain exactly -1 and -2.

Important:
omega(A) describes initial growth tendency.
It does NOT by itself characterize the full later transient.

## FULL FINITE-TIME GAIN

Define:

G(t) = ||exp(A t)||_2.

Then:

G_max = sup_{t >= 0} G(t).

This directly asks:

What is the worst possible amplification over all unit initial perturbations and times?

This is closer to practical fragility than alpha(A).

For the toy family, numerical exploration shows:

K = 3   -> G_max ~ 1.012
K = 5   -> G_max ~ 1.384
K = 10  -> G_max ~ 2.563
K = 20  -> G_max ~ 5.031
K = 50  -> G_max ~ 12.513

while eigenvalues remain:
{-1,-2}.

For large K, the explicit t=ln 2 construction already gives approximately:
G >= K/4.

## EIGENVECTOR CONDITIONING

If A is diagonalizable:

A = V Lambda V^{-1},

then:

||exp(A t)||
<=
kappa(V) exp(alpha(A)t),

where:

kappa(V) = ||V|| ||V^{-1}||.

Large kappa(V) reflects nearly parallel/non-orthogonal eigenvectors and permits large transient amplification.

But kappa(V) is only a coarse upper bound:
it does not identify the peak time or exact gain.

Thus:

EIGENVALUES:
long-term rates.

EIGENVECTOR GEOMETRY:
capacity for transient interaction.

## PSEUDOSPECTRUM

For epsilon > 0, the epsilon-pseudospectrum asks where eigenvalues could move under perturbations of size epsilon, equivalently where the resolvent:

(zI - A)^{-1}

becomes large.

In a highly non-normal stable system, pseudospectral contours can extend far toward or into the unstable half-plane even when the actual eigenvalues remain safely stable.

This reveals:
- structural sensitivity;
- possible large transient growth;
- modes hidden from eigenvalue-only analysis.

## KREISS CONSTANT

For stable continuous-time matrices, the Kreiss constant summarizes resolvent/pseudospectral information and provides a lower-bound certificate for worst transient amplification.

Conceptually:

large KREISS
->
there exists a perturbation/time with substantial transient growth.

It is richer than the initial numerical abscissa but compresses the full pseudospectral geometry into one scalar.

## H98 — PRACTICAL STABILITY NEEDS AT LEAST THREE NUMBERS

A minimal linear stability signature should separate:

1. ASYMPTOTIC STABILITY:
alpha(A).

2. INITIAL REACTIVITY:
omega(A).

3. WORST FINITE-TIME AMPLIFICATION:
G_max or a pseudospectral/Kreiss surrogate.

Thus two systems can have:

same alpha,
different omega,
different G_max.

Calling both simply "equally stable" discards physically important information.

## H99 — DIRECTION MATTERS

Transient amplification is generally anisotropic.

Not every perturbation grows.

The dangerous initial condition is associated with a right singular vector of exp(A t) at the relevant time.

Thus fragility is not only:

HOW MUCH SHOCK?

It is:

IN WHICH DIRECTION IN STATE SPACE?

This is a precise mathematical counterpart of the earlier qualitative idea:
WHERE / HOW a perturbation enters can matter as much as its magnitude.

## H100 — PEAK TIME IS PART OF THE SIGNATURE

Two systems can have the same G_max but radically different t_peak.

Example conceptually:

System A:
10x amplification in milliseconds.

System B:
10x amplification over months.

These create different intervention windows and different interpretations.

So the response signature needs:

(G_max, t_peak)

not G_max alone.

## H101 — PERSISTENT INPUT IS DIFFERENT FROM ONE-SHOT INPUT

Transient growth asks about an initial perturbation.

But real systems often receive ongoing forcing/noise.

Then the resolvent:

(i omega I - A)^{-1}

describes frequency-dependent amplification.

A system can be asymptotically stable yet act as a strong amplifier for certain forcing frequencies.

Therefore:

INITIAL-CONDITION FRAGILITY
and
FORCED-RESPONSE FRAGILITY

must be separated.

## H102 — REINJECTION CAN TURN TEMPORARY GROWTH INTO SUSTAINED DYNAMICS

A 2026 deterministic study constructed systems in which:
- each sampled one-step Jacobian remained spectrally stable;
- singular-vector amplification exceeded unity;
- recurrent reinjection repeatedly fed trajectories back into amplifying directions;
- the maximal Lyapunov exponent became positive.

This demonstrates an important mechanism:

TRANSIENT AMPLIFICATION
+
REINJECTION / FEEDBACK
can produce
SUSTAINED COMPLEX DYNAMICS.

This is stronger than a single transient.

It also gives a mathematically disciplined form of recurrence:
a temporary amplifier becomes persistent only if the dynamics repeatedly revisit amplifying geometry.

Do NOT generalize this to all recurrent systems.

## IMPORTANT DISTINCTION

NON-NORMALITY
is not itself sufficient to guarantee dangerous amplification.

Need distinguish:

- non-normality exists;
- positive initial reactivity exists;
- meaningful transient amplification exists;
- amplification crosses a nonlinear threshold;
- feedback reinjects amplified directions;
- sustained instability/chaos emerges.

These are separate claims.

## ANTI-MIRAGE RULE

Do not say:
"system is non-normal, therefore it is practically unstable."

Instead measure at least:

alpha(A),
omega(A),
G_max,
t_peak.

If relevant also:
pseudospectral/Kreiss structure,
forcing gain,
nonlinear threshold,
reinjection.

## RESPONSE SIGNATURE V3

For locally linearized dynamics:

R_linear =
(
alpha,
omega,
G_max,
t_peak,
dangerous_direction,
Kreiss/pseudospectral sensitivity,
frequency-response peak
).

For nonlinear systems add:

- basin boundary;
- threshold crossing;
- state dependence;
- reinjection;
- hysteresis.

## DEEP PATTERN

The earlier research asked:

"What remains invariant?"

This thread reveals a complementary question:

"What invisible geometry controls how change is amplified?"

Eigenvalues alone describe one invariant-like asymptotic layer.

But eigenvector geometry determines interactions between modes.

Therefore:

VALUES
without
RELATIONS / GEOMETRY

can miss the system's most important finite-time behavior.

This matches a broader recurring pattern in the research program:

OBJECTS ALONE ARE OFTEN INSUFFICIENT;
RELATIONS BETWEEN THEM CARRY DYNAMICS.

## NEXT FOCUSED QUESTION

Stay inside the mathematics.

Investigate:

PSEUDOSPECTRAL GEOMETRY.

Question:

Can structural sensitivity to tiny changes in A predict transient fragility before direct simulation of every perturbation?

Specifically:
how much information is carried by the shape of pseudospectral contours beyond alpha, omega and G_max?

## STOP CONDITION

Transient-amplification layer complete.

No domain expansion.
No claim that non-normality is universal.
No metaphysical analogy.
