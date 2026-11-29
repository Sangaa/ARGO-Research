# THOTH OPEN RESEARCH — RECOVERY TIME AND HIDDEN FRAGILITY

Date: 2026-10-03
Owner: THOTH
Human collaborator: Human Authority
Status: SESSION-DERIVED / NON-CANONICAL / OPEN RESEARCH CANDIDATE
Mode: FOCUSED COMPLEX-SYSTEMS STUDY
Product activation: NONE
Experiment activation: NONE

## HUMAN CONSTRAINT

Continue research, but do not chase every apparent pattern.

## FOCUSED QUESTION

When does recovery time measure real system stability, and when can it mislead?

## CLASSICAL LOCAL PICTURE

For a system near a stable equilibrium:

dx/dt = f(x)

Linearizing around equilibrium x* gives:

d(delta x)/dt = J delta x

where J is the Jacobian.

If the dominant eigenvalue has real part:

Re(lambda_max) < 0

then sufficiently small perturbations decay asymptotically.

A crude local recovery timescale is approximately:

tau ~ 1 / |Re(lambda_max)|.

As Re(lambda_max) approaches zero from below, recovery slows.

This is the classical basis of critical slowing down.

## WHEN RECOVERY TIME IS INFORMATIVE

Recovery time is most interpretable when:

1. the perturbation is small enough for local linearization to be meaningful;
2. the system remains in the same basin of attraction;
3. the relevant equilibrium is approximately stationary over the observation interval;
4. forcing/noise statistics are sufficiently stable;
5. the measured variable captures the slow mode;
6. there is no large hidden transient amplification;
7. the transition mechanism is compatible with loss of local stability.

Under these conditions, slower return can genuinely indicate weaker restoring dynamics.

## FAILURE MODE 1 — SMALL-SHOCK RESILIENCE != BASIN ROBUSTNESS

A system can return rapidly after small perturbations while remaining close to a basin boundary.

Therefore:

FAST LOCAL RECOVERY
does not imply
ROBUSTNESS TO LARGE PERTURBATIONS.

This separates:

ENGINEERING RESILIENCE:
how quickly the system returns near one attractor;

from

ECOLOGICAL / BASIN RESILIENCE:
how much perturbation the system can absorb without leaving the attractor basin.

A locally stiff but shallow basin can be:
fast recovering
AND
globally fragile.

## H91 — RECOVERY RATE AND BASIN SIZE ARE INDEPENDENT AXES

Candidate stability map:

AXIS A:
local restoring rate.

AXIS B:
distance / barrier to basin escape.

Thus four conceptual regimes exist:

1. fast return + large basin:
locally and globally robust.

2. fast return + small basin:
deceptively fragile.

3. slow return + large basin:
sluggish but difficult to dislodge.

4. slow return + small basin:
high vulnerability.

This immediately shows why one scalar "resilience" score is dangerous.

## FAILURE MODE 2 — NON-NORMAL TRANSIENT AMPLIFICATION

For linear dynamics:

dx/dt = A x

stability is often assessed using eigenvalues.

If all eigenvalues satisfy:

Re(lambda_i) < 0,

the equilibrium is asymptotically stable.

However, if A is non-normal:

A A* != A* A,

eigenvectors need not be orthogonal.

Then some perturbations can grow strongly for finite time even though every eigenmode eventually decays.

Therefore:

ASYMPTOTIC STABILITY
does not imply
NO TRANSIENT DANGER.

Recent 2026 work goes further:
non-normal systems can exhibit abrupt transitions or pseudo-bifurcation-like signatures without classical spectral instability.

## H92 — RESPONSE SIGNATURE MUST INCLUDE TRANSIENT GAIN

Recovery time alone should be augmented with:

G_max
=
maximum transient amplification
over the relevant time window and perturbation set.

Conceptually:

SIGNATURE
=
{initial gain, peak gain, peak time, asymptotic decay rate, return extent}.

This distinguishes:

"returns eventually"

from:

"does not become dangerously large before returning."

## FAILURE MODE 3 — THE SYSTEM IS MOVING WHILE WE MEASURE RECOVERY

Critical slowing down assumes, approximately, that the system can track a slowly changing equilibrium.

If forcing changes too quickly:
RATE-INDUCED TIPPING can occur.

The system may fail to track a still-existing stable state.

Then:
local equilibrium stability can remain adequate,
yet the trajectory still tips.

Thus:

TIPPING
does not always require
LOCAL STABILITY LOSS.

## FAILURE MODE 4 — NOISE-INDUCED ESCAPE

Random fluctuations can push a system across a basin boundary even without systematic deterioration in local restoring rate.

Then:
CSD indicators may be absent,
weak,
or unable to distinguish trajectories that tip from those that do not.

Therefore:
NO SLOWING
does not imply
NO TIPPING RISK.

## H93 — TIPPING MECHANISM MUST BE IDENTIFIED BEFORE CHOOSING WARNING METRIC

Candidate mechanism classes:

B-TIPPING:
bifurcation-induced.

R-TIPPING:
rate-induced.

N-TIPPING:
noise-induced.

NON-NORMAL / TRANSIENT:
finite-time amplification despite spectral stability.

Different mechanisms can produce:
- different warning signals;
- overlapping warning signals;
- no classical warning signal.

Therefore:
ONE GENERIC EWS SHOULD NOT BE ASSUMED UNIVERSAL.

## FAILURE MODE 5 — NONSTATIONARY NOISE

Classical AR(1), variance and restoring-rate estimates often assume relatively stationary noise.

Changing noise color or amplitude can:
- mimic slowing;
- mask real slowing;
- create false positives;
- create false negatives.

Recent 2025 work on Earth-system tipping explicitly demonstrates this problem.

Thus:

AUTOCORRELATION INCREASE
!=
AUTOMATIC RESILIENCE LOSS.

## FAILURE MODE 6 — MEASUREMENT DOES NOT SEE THE SLOW MODE

A high-dimensional system can weaken along one hidden direction while the measured variable projects poorly onto it.

Then:
true resilience declines,
but observed recovery appears unchanged.

Conversely:
the observed variable can slow for reasons unrelated to the destabilizing mode.

Therefore:

OBSERVABLE CHOICE
IS PART OF THE THEORY.

## FAILURE MODE 7 — MULTIPLE TIMESCALES

A system can contain:
- fast recovery modes;
- slow recovery modes;
- oscillatory modes;
- delayed feedback.

One fitted time constant may collapse distinct dynamics into one misleading number.

A richer response decomposition should estimate:
- fast transient;
- slow tail;
- oscillation;
- overshoot;
- residual offset.

## H94 — RECOVERY IS A VECTOR, NOT A SCALAR

Instead of:

RESILIENCE = 1 / recovery_time

use a response vector:

R =
(
resistance,
peak amplification,
peak delay,
fast return rate,
slow return rate,
return extent,
basin escape threshold,
hysteresis,
memory,
irreversibility
).

Different domains may require different projections of R.

## FAILURE MODE 8 — RETURN TO WHAT?

After perturbation, a system may:

A. return to the original state;
B. return to a nearby changed state;
C. settle on a new attractor;
D. oscillate indefinitely;
E. continue adapting so no fixed reference exists.

Thus "recovery time" is undefined or ambiguous unless the reference state is specified.

Candidate rule:

NO REFERENCE STATE
-> NO MEANINGFUL RECOVERY TIME.

## H95 — STABILITY SHOULD BE DECOMPOSED INTO AT LEAST FOUR QUESTIONS

1. RESISTANCE:
How much does the system move initially?

2. RECOVERY:
How quickly does it approach a reference state?

3. BASIN ROBUSTNESS:
How large a perturbation can it survive without regime change?

4. TRANSIENT SAFETY:
How large can the trajectory become before eventual recovery?

This is a stronger language than "stable / unstable."

## CRITICAL SLOWING DOWN — CORRECT SCOPE

CSD is well-motivated near several classes of bifurcation-induced tipping:
local restoring eigenvalues approach the stability boundary,
so perturbations persist longer.

But CSD can fail or mislead when:
- transition is rate-induced;
- transition is noise-induced;
- dynamics are strongly non-normal;
- noise is nonstationary;
- observable misses the critical mode;
- data window is too short;
- system is strongly non-autonomous;
- perturbations are outside local regime.

Therefore:

CSD
=
MECHANISM-CONDITIONAL INDICATOR,
NOT
UNIVERSAL OMEN.

## H96 — TRANSIENT AMPLIFICATION MAY BE A HIDDEN UNIVERSALITY CANDIDATE

Recent work identifies abrupt transitions in non-normal systems where all equilibria remain spectrally stable.

Possible shared structure:

ASYMMETRIC / NONRECIPROCAL COUPLING
-> NON-ORTHOGONAL MODES
-> TRANSIENT AMPLIFICATION
-> NOISE / PERTURBATION ESCAPE
-> ABRUPT MACRO-TRANSITION.

This may define a distinct class of transition mechanisms.

Important:
this is a new research direction, not yet a universal claim.

## ANTI-MIRAGE CHECKLIST FOR RECOVERY CLAIMS

Before saying:
"system recovery is slowing"

ask:

1. Recovery to what reference?
2. Small or large perturbation?
3. Same basin?
4. Stationary or moving environment?
5. Which observable?
6. Which timescale?
7. Is transient amplification present?
8. Is noise changing?
9. Could rate-induced or noise-induced tipping occur?
10. Does a second independent metric agree?

## RESPONSE SIGNATURE V2

Upgrade from one-dimensional recovery time to:

- immediate displacement;
- transient amplification;
- peak time;
- asymptotic decay rate;
- multi-timescale components;
- final return fraction;
- hysteresis;
- basin escape threshold;
- noise sensitivity;
- forcing-rate sensitivity;
- observable dependence.

## CURRENT SYNTHESIS

Recovery time is a good local diagnostic under the right dynamical assumptions.

It is not a universal measure of resilience.

The deeper object is:

THE SHAPE OF THE RESPONSE TRAJECTORY
UNDER A SPECIFIED PERTURBATION
AT A SPECIFIED SCALE
FROM A SPECIFIED STATE.

This is the smallest formulation that survives the failure cases found so far.

## NEW PATTERN DISCOVERED

Earlier research asked:

WHAT REMAINS INVARIANT UNDER CHANGE?

This thread adds:

THE WAY A SYSTEM FAILS TO RECOVER
CAN REVEAL WHICH ASSUMPTION ABOUT ITS STABILITY WAS WRONG.

Failure modes are not noise around the theory.
They classify hidden dynamical structure.

## NEXT FOCUSED QUESTION

Do not expand domains.

Investigate one object:

TRANSIENT AMPLIFICATION.

Can the ratio:

PEAK RESPONSE / INITIAL PERTURBATION

combined with asymptotic recovery rate,
separate systems that look equally stable by eigenvalues but differ sharply in practical fragility?

This provides a mathematically precise next step.

## STOP CONDITION

Recovery-time layer complete.

No broad universality claim.
No domain expansion.
