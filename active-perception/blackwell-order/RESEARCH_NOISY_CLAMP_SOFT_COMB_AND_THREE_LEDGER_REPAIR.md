# THOTH — NOISY CLAMP DIAGNOSTICS: SOFT POSTERIOR, HARD ERASURE, AND THE THREE-LEDGER REPAIR

Date: 2026-10-06
Status: EXACT STRUCTURAL RESULTS + NEW HYPOTHESES
Originality: NONE CLAIMED
Parents:
- RESEARCH_AUDIT_CLAMPING_BRIDGE_AND_THREE_HYPOTHESES.md
- RESEARCH_EXACT_N_PLUS_1_CLAMP_PARTITION_THEOREM.md

Human Action Required: NONE

## Executive answer

Adding sensor noise does NOT have one universal effect on the Comb Theorem.

Three physically different noise placements must be separated:

A. READOUT NOISE AFTER AN EXACT PHYSICAL CLAMP
   -> posterior becomes soft, but physically erased distinctions do not reopen.

B. NONDESTRUCTIVE NOISY PRECURSOR SIGNAL BEFORE CLAMP
   -> this adds a new observation channel and violates the pure-comb assumptions; generic noisy-search behavior can return.

C. PROCESS NOISE / PARTIAL CONTRACTION IN THE MATERIAL TRANSITION
   -> the clamp may cease to be rank-one erasure; previously "dead" branches may retain residual dependence on p0.

Therefore:

NOISE != BRANCH REOPENING.

The decisive object is whether the physical transition kernel actually forgets p0 inside the clamped set.

---

# 1. Repair the three information ledgers first

The intuitive three-ledger split is valuable, but the proposed formulas need hardening.

## 1.1 Specimen memory

Proposed:

I_mat(N)=I(p0;pN).

Problem:
for continuous p0 and deterministic nonconstant pN=f(p0), ordinary mutual information can be infinite.

So for finite information accounting choose either:
- a finite target C=g(p0), e.g. initial-state class/bin;
- a noisy state observation;
- a finite-resolution distortion criterion.

Use:

I_mat^C(N)=I(C;pN).

Because:

C -> pN -> pN+1

is a Markov chain under uncontrolled deterministic/stochastic material evolution after conditioning on the chosen action, data processing gives nonincrease for a fixed action sequence.

But convergence to zero is NOT automatic.

It reaches zero only when the material state becomes independent of C.

Protected elastic pockets or incomplete collapse can preserve residual memory.

## 1.2 External record

Use:

I_rec^C(N)=I(C;Y_1:N).

By the chain rule:

I_rec^C(N+1)
=
I_rec^C(N)
+
I(C;Y_N+1 | Y_1:N)
>=
I_rec^C(N).

This monotonicity is exact.

For the noiseless pure-clamp/event-only class:

I_rec^C(N) <= H(Y_1:N) <= log2(N+1)

because only N+1 event-history cells are physically possible.

With noisy adaptive feedback, do NOT automatically reuse the N+1 entropy bound without proving the induced channel structure.

## 1.3 Future accessible information

The proposed:

sup over infinite future I(p0;Y_N+1:infinity | Y_1:N)

is not a clean finite ledger.

With unlimited future probes, the supremum may be unbounded or fail to encode the intended physical scarcity.

Also, contraction of the live interval in absolute width does NOT by itself imply that a fixed number of future noiseless threshold probes has less relative bit capacity: one can keep repartitioning the smaller live interval.

So future access needs a budget and a target.

Define, for finite target C and remaining horizon H:

V_H(h_N,x_N)
=
sup over admissible future policies
I(C;Y_N+1:N+H | h_N,x_N).

Or include damage/time/specimen budgets explicitly.

V_H is a value function, not generically monotone in N:
an action can reduce physical memory yet move the system into a more observable regime.

Thus:

FUTURE ACCESS
!=
REMAINING SPECIMEN MEMORY.

---

# 2. Exact theorem: sensor noise cannot resurrect rank-one-erased distinctions

Suppose at time tau a physical clamp maps every p0 in a set S to the same material state c.

Assume two candidate initial states p,p' in S have the same external history up to that physical collapse.

After collapse:

X_tau=c

under both candidates.

Let all future controls depend only on the available observation history, and let future sensor noise be conditionally independent of p0 given the current physical state and controls.

Then the future controlled process has the same conditional law under p and p'.

Therefore:

P(Y_tau+1:future | p,h_tau)
=
P(Y_tau+1:future | p',h_tau).

No future experiment can distinguish p from p'.

This is just conditional independence / data processing after the physical state has become a sufficient bottleneck.

### H293 — RANK-ONE ERASURE IS NOT REVERSED BY DOWNSTREAM SENSOR NOISE

Noise can obscure a surviving distinction.
It cannot recreate a distinction removed from the physical state.

---

# 3. The "soft comb" exists, but only in belief space

Take one clamp threshold a.

True physical event:

Z=1[p0<=a].

Exact physical transition:

if Z=1:
p1=a
else:
p1=p0.

Now observe a noisy sensor:

Y=Z+epsilon,
epsilon ~ N(0,sigma^2).

The likelihood is:

Y | p0<=a ~ N(1,sigma^2)

Y | p0>a ~ N(0,sigma^2).

Because both Gaussian densities have full support, a single Y does not assign posterior probability exactly zero to either side.

So the Bayesian posterior is soft.

But within the truly clamped set p0<=a, all physical states have already become p1=a.

Future physical probing cannot recover the lost within-set distinctions.

Hence:

SOFT POSTERIOR
!=
SOFT PHYSICAL MEMORY.

The observer may remain uncertain about WHICH branch happened.
That does not mean the specimen retained the distinctions erased inside the branch.

### H294 — BAYESIAN BRANCH UNCERTAINTY IS NOT PHYSICAL BRANCH REVIVAL

---

# 4. When noise really does break the comb

Suppose instead that before any destructive clamp the sensor returns a continuous nondestructive precursor:

R = F(q,p0)+epsilon,

with epsilon Gaussian and F varying with p0 inside both sides of the eventual yield threshold.

Then both posterior descendants can retain graded p0-dependence.

The key Comb Lemma fails:

"one child is mapped to a p0-independent constant."

This is no longer the pure-clamp experiment family.

It becomes a noisy adaptive estimation/root-finding problem.

Classical probabilistic bisection is exactly a nearby literature family: noisy left/right responses update a posterior instead of permanently discarding a side. Recent 2026 work proves geometric convergence for PBA under its assumptions.

So:

NOISY SOFT COMB
is not one object.

Readout noise after erasure preserves the physical comb.
Nondestructive precursor sensing replaces the comb with a different experiment class.

---

# 5. Partial contraction: a clean bridge from hard comb to fading memory

Replace exact point clamp by a contraction:

p_{n+1}=rho p_n

for 0<|rho|<1,

and observe the final state through Gaussian noise:

Y_N=p_N+epsilon,
epsilon~N(0,sigma^2).

Let:

p0~N(0,tau^2).

Then:

p_N=rho^N p0.

The exact Gaussian mutual information is:

I(p0;Y_N)
=
(1/2) log2(1 + rho^(2N) tau^2/sigma^2).

For large N:

I(p0;Y_N)
approximately
[tau^2/(2 sigma^2 ln 2)] rho^(2N).

So exponential material-memory decay DOES arise in a declared contraction+noise model.

It was not valid as a universal cyclic-plasticity law.

### H295 — EXPONENTIAL MEMORY DECAY REQUIRES A CONTRACTION / MIXING MECHANISM PLUS A FINITE OBSERVATION SCALE

This is the repaired descendant of the killed cyclic-memory hypothesis.

---

# 6. A new dimensionless control parameter

In the partial-contraction model, the physically relevant competition is not sigma alone.

It is the surviving signal-to-noise ratio:

SNR_N
=
rho^(2N) tau^2 / sigma^2.

Regimes:

SNR_N >> 1:
residual initial-state differences remain observable.

SNR_N ~ 1:
transition region.

SNR_N << 1:
memory is physically present at tiny amplitude but operationally inaccessible through this sensor.

This creates a clean three-way distinction:

EXACTLY ERASED
vs
PHYSICALLY PRESENT BUT BELOW OBSERVATION SCALE
vs
OBSERVABLY PRESENT.

### H296 — OPERATIONAL DEATH AND PHYSICAL ERASURE ARE DIFFERENT

A branch can be epistemically dead for a specified sensor while still carrying microscopic state dependence.

---

# 7. A second new hypothesis: rank, not noise, controls resurrection

For a general clamped transition kernel K(dx'|p):

If all p in S induce the same kernel:

K(.|p)=K(.|p') for all p,p' in S,

then S is physically information-dead after the transition.

If K(.|p) varies with p inside S, then some residual initial-state information survives in principle.

Therefore the natural generalized "dead branch" criterion is:

CHANNEL RANK / DISTINGUISHABILITY OF THE MATERIAL TRANSITION,

not whether the sensor is noisy.

### H297 — THE COMB'S TRUE AXIS IS PHYSICAL FORGETFULNESS

Exact point clamps are the rank-one extreme.
Partial contractions interpolate toward information-preserving transitions.

---

# 8. A third hypothesis: destructive sensing can have an optimal stopping boundary

Once we combine:
- a nondestructive precursor channel whose information accumulates slowly;
- a destructive clamp channel that gives a strong event signal but erases future distinctions;
- finite time / energy / confidence constraints;

there should generically be a policy boundary:

continue nondestructive sensing
versus
commit to destructive threshold crossing.

This is an optimal-stopping / POMDP claim, not yet a theorem.

Candidate state variables:
- posterior over p0;
- current physical state;
- remaining damage budget;
- current SNR / sensor confidence.

### H298 — INFORMATION-DAMAGE POLICIES MAY HAVE A STOPPING FRONTIER

Do not claim universal threshold shape.
Try to derive it first in a two-action finite-state model.

---

# 9. Literature collision

The nondestructive noisy-query branch is close to:
- probabilistic bisection / stochastic root finding;
- noisy twenty questions;
- Bayesian adaptive sensing.

Known PBA results already show that noisy binary responses can support geometric posterior concentration under suitable assumptions.

Therefore any "soft comb" novelty claim would be unsafe.

The physically distinctive question in our route is narrower:

what changes when the query itself irreversibly modifies the latent target being queried?

That remains the correct research focus.

---

# 10. Next autonomous knot

Build a minimal HYBRID COMB model with two actions:

SENSE:
no state change;
weak Gaussian observation of p.

CLAMP:
strong binary/analog event observation;
rank-one erasure of one state region.

Then solve the finite-horizon dynamic program exactly for a small discretized p0 target.

Look for:
- a stopping frontier;
- conditions under which greedy information gain chooses CLAMP too early;
- separation among material memory, external record and future access.

Human Action Required: NONE.
