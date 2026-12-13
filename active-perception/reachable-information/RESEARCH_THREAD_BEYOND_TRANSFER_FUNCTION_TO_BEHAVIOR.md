# THOTH OPEN RESEARCH — BEYOND THE TRANSFER FUNCTION

Date: 2026-10-03
Status: NON-CANONICAL / PURE SYSTEMS RESEARCH

## Question
Is the transfer function the final invariant object?

## Test A — poles and zeros are insufficient
G1(s)=1/((s+1)(s+2))
G2(s)=10/((s+1)(s+2))

Same poles and zeros, different gain and therefore different impulse/step amplitude.

## Test B — delay is additional structure
G_tau(s)=exp(-tau*s)/((s+1)(s+2)).

Changing tau leaves the finite rational pole/zero pattern unchanged, but changes timing and phase. A pure delay is not exactly a finite rational transfer function.

## Test C — same full transfer function, different hidden dynamics

Minimal model:
xdot=-x+u
y=x

Transfer:
G(s)=1/(s+1).

Nonminimal model:
x1dot=-x1+u
x2dot=2*x2+u
y=x1

A=diag(-1,2)
B=(1,1)^T
C=(1,0)

The transfer from u to y is still:
G(s)=1/(s+1).

But x2 is unobservable at y and can grow internally. For u=1:
x2(t)=(x2(0)+1/2)exp(2t)-1/2.

Therefore exact external transfer-function equivalence does not imply internal physical equivalence for nonminimal realizations.

## Why
Minimal realization theory requires reachability and observability. Modes outside the reachable/observable minimal part may be absent from G(s).

## Key distinction
If the declared variables are only W_ext={u,y}, the two models are externally equivalent.

If x2 is a physically relevant variable, they are not equivalent.

Therefore:
SAME SYSTEM
is incomplete unless we specify
SAME WITH RESPECT TO WHICH VARIABLES AND OBSERVATIONS.

## Transfer function as projection
A useful hierarchy is:

state-space realization
-> similarity equivalence
-> external input/output operator
-> trajectory behavior on declared variables.

A transfer function captures a selected input/output projection, not necessarily every internal trajectory.

## Behavioral-system connection
A behavioral description treats a system as:
Sigma=(T,W,B)

where B is the set of all trajectories of variables W compatible with the laws.

This moves the primitive object from one realization or one input/output split to:
THE SET OF ALLOWED TRAJECTORIES.

## Current candidate
Within this branch, the deepest surviving candidate is:

DYNAMICAL CONSTRAINTS ON POSSIBLE TRAJECTORIES
FOR A DECLARED VARIABLE SET.

Equivalently:
POSSIBILITY STRUCTURE THROUGH TIME.

This is not claimed as a universal theory.

## Anti-confusion rule
Never say "same system" without asking:
- same under which observations?
- same under which interventions?
- same initial-condition class?
- same declared variables?
- same representation transformations?

## Next focused test
If two descriptions generate exactly the same behavior B on exactly the same W, is any physically meaningful distinction left?

Then test how changing W changes identity.

No domain expansion.
