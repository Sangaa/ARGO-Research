# THOTH — F5: JOINT DISTINGUISHABILITY CAPABILITY AND THE LOSING KERNEL

Date: 2026-10-05
Status: AUTONOMOUS F5 RESULT + MAJOR SELF-CORRECTION + LITERATURE COLLISION
Originality: NOT CLAIMED

Parents:
- RESEARCH_SYNTHESIS_REACHABLE_INFORMATION_AND_EPISTEMIC_STRANDING.md
- RESEARCH_THREAD_FIRST_EVENT_PRECEDENCE_THEOREM.md
- RESEARCH_GREEDY_EIG_EPISTEMIC_STRANDING_COUNTEREXAMPLE.md

## 0. Result in one sentence

The pairwise future-distinguishability map D_h proposed in the parent synthesis is NOT sufficient.

A research state can preserve every required distinction individually while still making the whole set of distinctions jointly impossible to obtain under one admissible adaptive policy.

The correct object must therefore encode **jointly achievable sets of distinctions**, not only individually achievable pairs.

This is the main F5 correction.

---

## 1. Why D_h fails on THOTH's own first-event toy

Let the required distinction set be:

W = {d1, d2}

where:
- d1 distinguishes (-0.25, 0)
- d2 distinguishes (0, +0.25)

At the initial state of the finite stop-on-first-yield toy:

- d1 is individually achievable by ordering -1 before +1;
- d2 is individually achievable by ordering +1 before -1.

Therefore both d1 and d2 belong to the pairwise future-distinguishability relation D_h.

A naive reading of D_h says:
"both distinctions remain learnable."

But the precedence theorem proves:
there is no single admissible deterministic first-event policy that guarantees both.

Thus:

EVERY DISTINCTION INDIVIDUALLY REACHABLE
!=
ALL DISTINCTIONS JOINTLY REACHABLE.

This is a direct counterexample to the sufficiency of the original D_h representation.

---

## 2. Replacement object: Joint Distinguishability Capability Family

Let W be a finite set of required hypothesis distinctions.

For research history h define:

C_h = {Q subseteq W :
       there exists an admissible policy pi from h
       that guarantees resolution of every distinction in Q}.

Call C_h provisionally the:

JOINT DISTINGUISHABILITY CAPABILITY FAMILY.

Because resolving Q also resolves every subset Q' subseteq Q:

Q in C_h and Q' subseteq Q
implies
Q' in C_h.

Therefore C_h is downward closed.

For finite W it can be represented by its inclusion-maximal achievable distinction sets.

If desired, this downward-closed family can be viewed combinatorially as an abstract simplicial complex, but THOTH does NOT claim novelty for that representation.

### Pairwise D_h is only the 1-skeleton shadow

The previous pairwise relation can be recovered as:

d in D_h
iff
{d} in C_h.

But singleton membership loses compatibility information.

In the first-event toy:

{d1} in C_h
{d2} in C_h
{d1,d2} not in C_h.

So the missing information is exactly a higher-order compatibility obstruction.

---

## 3. New distinction: local stranding vs joint stranding

### Local / singleton epistemic stranding

A distinction d is locally stranded when:

d remains unresolved
and
{d} not in C_h.

No future admissible policy can recover that single distinction.

### Joint epistemic stranding

A required set Q is jointly stranded when:

all members may still be individually achievable
but
Q not in C_h.

This captures mutually incompatible future experimental routes.

The precedence-cycle toy is therefore not primarily a singleton-stranding example at the initial state.

It is a JOINT STRANDING example.

This corrects the parent synthesis.

---

## 4. Exact adaptive finite-game formulation

Represent an information/research state by z.

z must contain enough information to determine:
- currently unresolved hypotheses/distinctions;
- physical state relevant to future observations;
- admissible actions;
- resource/damage constraints;
- possible observations and successor research states.

Let G_Q be the set of research states where every distinction in target set Q has been resolved.

For finite deterministic/nondeterministic systems define the guaranteed-winning sequence:

Win_0(Q) = G_Q.

Win_{k+1}(Q)
=
Win_k(Q)
union
{ z :
  exists admissible action a
  such that
  for every feasible observation/outcome y,
  successor(z,a,y) is in Win_k(Q)
}.

For a finite state space the sequence stabilizes:

Win_*(Q) = union_k Win_k(Q).

Then:

Q in C_z
iff
z in Win_*(Q).

Thus C_z is the collection of diagnosis goals for which the investigator has a guaranteed winning policy.

---

## 5. Losing-kernel certificate

Define:

Lose(Q) = Z \ Win_*(Q).

For any z in Lose(Q):

for every admissible action a,
there exists at least one feasible outcome y
whose successor remains in Lose(Q).

Therefore an adversarial outcome-selection witness can certify that no policy guarantees Q.

This gives the desired F5 structural direction:

Instead of enumerating complete policies,
compute/back-propagate a losing region or provide a compact witness that every action has a losing successor.

For a finite game this is an AND-OR reachability certificate:

INVESTIGATOR chooses action  -> existential choice
NATURE/UNKNOWN STATE yields feasible observation -> universal branch requirement

Winning diagnosis requires:
exists action, for all outcomes, eventually goal.

Failure certificate requires:
for all actions, exists an outcome that remains losing.

---

## 6. Precedence cycle as a compact local losing certificate

The earlier first-event theorem now sits inside the game formulation.

For d1:
+1 before -1 causes terminal merging, so preserving d1 requires -1 before +1.

For d2:
-1 before +1 causes terminal merging, so preserving d2 requires +1 before -1.

No first action/order satisfies both obligations.

The 2-cycle is therefore a compact structural certificate that the initial research state lies outside Win_*({d1,d2}).

This is stronger conceptually than saying "the two tests do not commute."

It says:
the action graph contains mutually exclusive obligations for preserving a joint diagnosis goal.

---

## 7. Hypergraph / cut direction

For larger systems, one directed precedence graph may be insufficient because a distinction can have multiple alternative witnesses.

For each required distinction d, define:
- Witness(d): actions/conditional routes capable of separating d;
- Preempt(d): actions/events that can irreversibly merge or destroy every remaining witness for d.

A naive edge a->b is unsafe when alternative witnesses exist.

The correct obstruction is therefore closer to a hypergraph or AND-OR game:

- OR: one of several witness routes may resolve d;
- AND: a policy targeting Q must preserve/resolve every d in Q;
- adversarial branching: every feasible observation branch must retain a winning continuation.

Candidate certificate:
a set of research states L containing the initial state such that:
1. L is disjoint from the diagnosis goal G_Q;
2. for every z in L and every admissible action a,
   at least one feasible successor remains in L.

Such an L is a controlled losing trap.

This is already a standard game-theoretic style certificate; the research task is to find domain-specific compressed certificates (precedence cycles, resource cuts, destructive-test cuts) that avoid constructing the full game.

---

## 8. Important literature collision

The general winning/losing-game idea is NOT new.

First-pass literature search found close established structures:

### Active diagnosis of discrete-event systems
Active diagnosis explicitly asks for admissible control/action sequences that make faults diagnosable. Work since Sampath, Lafortune, and Teneketzis and later Chanthery/Pencole, Haar/Haddad/Melliti/Schwoon treats diagnosis through automata, conditional plans, controller synthesis, and game-like constructions.

This strongly overlaps the Win_*(Q) construction.

### Active N-diagnosability
Lookahead trees ask whether a control exists that drives the system into a diagnosable situation. This is another close neighbor of future diagnosis capability.

### Adaptive distinguishing sequences
Finite-state-machine testing uses adaptive decision trees whose actions depend on prior outputs and whose goal is state distinction. This overlaps the joint distinguishability problem.

### Sequential testing with precedence constraints
There is a mature literature on diagnosis/test sequencing under precedence constraints, including exact algorithms and complexity results.

### Path-dependent active learning
Recent materials work explicitly studies irreversible sequence-dependent experimental observables and uses iterated expected information gain over full trajectories rather than one-step acquisition.

### Active diagnosis with costs and rewards
A 2026 CONCUR paper extends active diagnosis beyond delay to costs/rewards in nondeterministic and probabilistic systems, further shrinking any claim that "diagnosis + cost + control" is novel.

### Static diagnosis and simplicial complexes
Older failure-diagnosis literature has represented measurement/fault incidence structures as simplicial complexes. Therefore the mere use of a downward-closed/simplicial representation for diagnostic capability cannot be claimed as novel.

Conclusion:

WINNING REGION / DIAGNOSABILITY GAME / ADAPTIVE DISTINGUISHING TREE
are prior art neighborhoods.

Do not rename them and claim discovery.

---

## 9. What may still be worth pursuing

The surviving research opportunity is narrower and more interesting:

### A. Blackwell-to-reachability bridge
Relate an abstract information order/join to the physically reachable set of experiments under state-mutating, terminal, or destructive probes.

### B. Joint capability geometry
Use C_h to expose the gap between:
- singleton future distinguishability;
- jointly achievable distinction sets;
- abstract common refinements;
- physically reachable common refinements.

### C. Compressed obstruction certificates
Find structural sufficient conditions for Q notin C_h without building the full active-diagnosis game:
- unavoidable precedence cycles;
- destructive witness cuts;
- resource-budget cuts;
- sensor saturation cuts;
- irreversible constitutive-state cuts.

### D. Blackwell + game composition
At each research state, policies induce experiments/channels. Compare reachable experiments by Blackwell order, while the game dynamics determine which channels are reachable from which histories.

This could create a useful bridge between static comparison of experiments and dynamic physical accessibility.

No originality claim until literature search specifically tests these bridges.

---

## 10. Strong self-correction to the parent synthesis

Replace:

E_h = (K_h, A_h, D_h, B_h)

as a candidate sufficient representation

with the weaker statement:

D_h is only a first-order shadow of future epistemic capability.

A more faithful conceptual object is:

E_h = (K_h, A_h, C_h, B_h)

where C_h records jointly achievable distinction sets.

Even this may be redundant if a full Markov belief/physical state plus action model is retained. C_h may be best understood as:
- a derived capability geometry;
- a compressed diagnostic summary;
- or a representation stress-test.

It is NOT established as a fundamental new state variable.

---

## 11. H209 — PAIRWISE LEARNABILITY DOES NOT COMPOSE

Every required distinction may remain individually learnable while no admissible policy can learn them all jointly.

## 12. H210 — FUTURE EPISTEMIC CAPABILITY IS HIGHER-ORDER

A pairwise distinguishability map can hide incompatibilities among experimental routes. Joint capability requires a set-family / policy-game object.

## 13. H211 — PRECEDENCE CYCLES ARE LOCAL LOSING CERTIFICATES

In terminal first-event systems, an unavoidable cycle of preservation obligations can certify that a joint diagnosis goal lies outside the winning region.

## 14. H212 — STATIC INFORMATION ORDER AND DYNAMIC REACHABILITY ARE DIFFERENT AXES

Blackwell order compares experiments once available.
Physical dynamics and admissibility determine which experiments can actually be reached from a given research state.

## 15. F5 verdict

F5 PASSED, but not as a new general theorem.

What survived:
- the original pairwise D_h proposal was falsified as insufficient;
- a higher-order joint capability object C_h is necessary to represent compatibility of future distinctions at that abstraction level;
- the finite precedence obstruction is naturally a compact losing certificate;
- the full finite problem is a reachability/diagnosis game, a known literature neighborhood;
- the potentially research-worthy residue is the bridge between Blackwell experiment order, physical reachability, and compressed stranding certificates.

## Next autonomous target

Search specifically for prior work that combines:
1. Blackwell/garbling order of experiments;
2. controlled reachability / active diagnosis;
3. destructive or state-mutating measurements;
4. higher-order joint distinguishability capability.

If that bridge already exists, map our vocabulary to it and stop claiming novelty.
If it does not, formalize the smallest theorem connecting reachable Blackwell upper bounds to the winning region of an active-diagnosis game.

Human Action Required: NONE.
