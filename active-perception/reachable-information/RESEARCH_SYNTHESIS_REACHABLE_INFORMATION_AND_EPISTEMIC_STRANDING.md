# THOTH — REACHABLE INFORMATION, FUTURE DISTINGUISHABILITY, AND EPISTEMIC STRANDING

Date: 2026-10-05
Status: AUTONOMOUS SYNTHESIS CANDIDATE — NOT AN ORIGINALITY CLAIM

## Why this synthesis exists

This note deliberately mixes several previously separate THOTH threads:

- observer-relative / experiment-relative equivalence;
- quotient -> probe -> refine;
- predictive state and action-conditioned future tests;
- physical embodiment and constitutive hidden state;
- perturbation / response signatures;
- Blackwell comparison and non-lattice behavior;
- finite stop-on-first-event precedence obstruction;
- safe active probing, damage, and experiment cost;
- greedy information gain failure;
- the distinction between an abstract information object and a physically realizable experiment.

The target is not a grand theory. The target is one reusable object that explains why these threads keep meeting.

## Core proposal

A physical investigator does not merely move upward through a static lattice of information.

A probe can simultaneously:

1. reveal information now;
2. alter the physical state;
3. consume a resource or damage budget;
4. destroy or create future experiments;
5. change which hypotheses can still be distinguished later.

Therefore the epistemic object should contain not only **what is known now**, but also **what remains distinguishishable in the future under admissible action**.

### Research state

Represent a research state schematically as:

E_h = (K_h, A_h, D_h, B_h)

where:

- K_h = current observational equivalence / unresolved hypothesis classes after history h;
- A_h = admissible future probe/policy set;
- D_h = future distinguishability relation induced by A_h;
- B_h = remaining physical/resource/safety budget.

For two unresolved hypotheses theta_i, theta_j:

(theta_i, theta_j) in D_h

iff there exists at least one admissible future policy pi in A_h whose future observation law differs under theta_i and theta_j.

Thus two hypotheses can be unresolved **now** yet still be distinguishable **later**.

## Epistemic stranding

After an action a and observation y, history becomes h'=(h,a,y).

A pair is **epistemically stranded** at h' if:

1. the pair is still unresolved by the observations accumulated so far; and
2. no remaining admissible future policy can distinguish it.

Define the stranded set:

S(h') = U(h') \ D(h')

where U(h') is the set of hypothesis pairs still observationally unresolved and D(h') is the future-distinguishability set.

This separates three outcomes that ordinary immediate information gain can blur:

- RESOLVED: the action actually distinguished the pair;
- UNRESOLVED BUT RECOVERABLE: future admissible probes can still distinguish it;
- UNRESOLVED AND STRANDED: the action/history destroyed the remaining route to distinction.

This is the central candidate concept of this note.

## Why immediate information gain is insufficient

Two actions can produce the same immediate entropy reduction while leaving radically different futures.

Action a may reveal one distinction and preserve all remaining diagnostic options.
Action b may reveal the same amount now but make a second critical distinction physically impossible.

Therefore a probe score should not depend only on immediate information:

V(a|h) != EIG(a|h) alone.

A schematic objective is:

V(a|h)
 = immediate epistemic gain
 + future distinguishability / option value
 - expected epistemic stranding
 - physical damage
 - resource cost
 - time cost.

No claim is made that these terms belong in one universal scalar objective. This is a decomposition of decision-relevant axes.

## Reachable information versus abstract information

Let J_abs be an abstract common refinement / information join of two experiments when such an object exists in the ambient mathematical comparison space.

A **physically reachable join** requires more:

there must exist an admissible policy from the same relevant initial physical/research state whose induced experiment Blackwell-dominates both targets while respecting the declared dynamics, observation interface, termination rules, and budgets.

Therefore:

ABSTRACT INFORMATION JOIN != PHYSICALLY REACHABLE JOIN.

The difference is a realizability/accessibility problem, not a contradiction in Blackwell theory.

This recovers the finite stop-on-first-yield result naturally:
the abstract common refinement exists as a partition, while the declared terminal probe family has no policy that reaches it because each ordering strands a distinction required by the other target.

## Order sensitivity

For two physical probes a,b, compare the experiments induced by sequences ab and ba.

If their induced information structures differ, then information acquisition is order-sensitive:

E_ab != E_ba.

A possible order-defect measure is:

Omega_h(a,b) = d_Info(E_ab, E_ba)

where d_Info could be chosen as:
- a Blackwell/Le Cam deficiency-like comparison;
- a distance between induced observation laws;
- for deterministic finite partitions, a distance between distinguished-pair sets.

Omega=0 means order is informationally commuting under the chosen interface/metric.
Omega>0 means classical path-dependent information acquisition.

This is NOT a quantum claim.

## Connection to the precedence theorem

In the finite first-event toy, an early common hit can terminally merge a pair before a later probe gets the chance to separate it.

The precedence cycle can now be read as an **epistemic stranding cycle**:

- one ordering strands distinction d1;
- the reverse ordering strands distinction d2;
- no admissible deterministic ordering avoids both.

The randomization result also becomes transparent:
randomly choosing which distinction to strand on each run cannot produce a perfect experiment that preserves both deterministic distinctions.

## A candidate obstruction statement

For a deterministic target experiment T requiring a set W of perfect pairwise distinctions:

If every admissible policy has at least one reachable branch on which some pair in W remains unresolved and becomes future-indistinguishable, then no admissible policy Blackwell-dominates T.

This is almost definitional at this level. Its value is as a bridge:
future work should seek structural sufficient conditions (precedence cycles, resource cuts, irreversible state transitions, sensor saturation, destructive tests) that certify unavoidable stranding without enumerating every policy.

## Connection to response signatures and hidden fragility

The earlier response-signature work says a system is often identified better by how it responds to perturbation than by passive state snapshots.

This synthesis adds a warning:

A high-discrimination perturbation can be a bad scientific action if it destroys the future response modes needed to distinguish the remaining hypotheses.

Thus:

HIGH CURRENT DISCRIMINATION != HIGH TOTAL RESEARCH VALUE.

This links transient amplification, structured fragility, constitutive memory, and active probing:
the same intervention can both expose hidden dynamics and rewrite the state from which later evidence must be collected.

## Connection to predictive state

Predictive State Representations model controlled systems using predictions of future action-observation tests.

The present synthesis is compatible with that viewpoint but asks a different planning question:

Which future tests remain physically admissible and discriminating after the probes already performed?

So the relevant research state is not only a predictive state of the plant. It also includes the investigator's shrinking/expanding experiment menu and budget.

## Connection to quotient-refinement

Previous kernel:

MODEL SPACE -> QUOTIENT -> PROBE -> REFINE -> INVARIANT -> UPDATE.

Refined kernel:

MODEL SPACE
 -> CURRENT QUOTIENT
 -> FUTURE DISTINGUISHABILITY MAP
 -> CHOOSE PROBE
 -> OBSERVE + PHYSICALLY TRANSFORM
 -> RESOLVE SOME PAIRS
 -> STRAND / PRESERVE / CREATE FUTURE DISTINCTIONS
 -> NEW QUOTIENT + NEW ADMISSIBLE PROBE SET
 -> CONTINUE OR STOP.

The quotient itself is therefore dynamic because the observation/action interface is dynamic.

## Literature collision check — first pass

This synthesis is NOT currently claimed as original.

Nearby established areas include:

1. Predictive State Representations: controlled state represented by predictions of future action-observation tests.
2. Testing equivalence and bisimulation: systems/states identified by what observable experiments can distinguish.
3. Active acquisition of information in discrete-event systems: reachable information states and control/observation constraints.
4. Dual control and controlled sensing: actions can simultaneously regulate and probe for information.
5. Constrained / plant-friendly experiment design: excitation is balanced against physical operating constraints.
6. Active fault diagnosis / mode discernibility: auxiliary control can be designed specifically to make hidden modes distinguishable.
7. Sequential information choice and dynamic Blackwell-style comparisons.
8. Recent capability-gated scientific planning: actions can change the downstream action graph, so immediate information gain can miss the value of acquiring future capabilities.

The candidate contribution, if any survives deeper literature search, would have to be narrower:
a common formalism that explicitly tracks **current quotient + future distinguishability + physical reachability + irreversible epistemic stranding**, and relates static Blackwell joins to reachable joins under state-mutating/terminal probes.

That originality question is OPEN.

## Falsification / challenge program

Do not promote this framework merely because it unifies our notes.

Try to kill it with five tests:

### F1 — Redundancy test
Find an existing formalism that already contains the same state object and stranding concept under another name. If found, reclassify this as rediscovery/synthesis.

### F2 — Necessity test
Construct problems where ordinary belief state + action set already captures everything and the extra D_h object adds no computational or explanatory value.

### F3 — Separation test
Construct two research histories with the same current posterior/belief but different future distinguishability because prior interventions changed the physical experiment menu. If impossible under the declared model, the new object is redundant.

### F4 — Greedy counterexample
Construct two actions with equal immediate information gain but different expected stranding, then show a myopic EIG policy chooses a path with worse final identifiability.

### F5 — Structural certificate
Generalize the first-event precedence cycle into a certificate of unavoidable stranding that avoids exhaustive policy enumeration.

Only F3/F4/F5 would make the synthesis technically interesting beyond terminology.

## Immediate prediction

If this framework is useful, there should exist matched histories h1,h2 such that:

posterior(theta|h1) = posterior(theta|h2)

but

D_h1 != D_h2

because the physical system / available probes / damage budget differ.

A belief-only planner that omits experiment accessibility would treat the histories as equivalent even though their scientific futures differ.

This is the cleanest next theoretical test.

## H202 — KNOWLEDGE STATE != RESEARCH-ACCESS STATE

Two investigators can hold the same present belief yet have different future epistemic power because their remaining instruments, physical state, admissible interventions, and damage budgets differ.

## H203 — INFORMATION GAIN CAN CONSUME INFORMATION OPTIONS

A probe may increase current knowledge while reducing the set of distinctions that can still be learned later.

## H204 — ABSTRACT REFINEMENT != REACHABLE REFINEMENT

An information structure can exist mathematically without being physically implementable from the current research state.

## H205 — TERMINAL PROBES CAN STRAND UNCERTAINTY

Failure to resolve a hypothesis pair is qualitatively different when future admissible experiments still separate it versus when the measurement path has made it permanently indistinguishable.

## Research disposition

CONTINUE AUTONOMOUSLY.

Next target:
construct the smallest matched-posterior / different-future-distinguishability counterexample, then search specifically for prior formalisms that already represent this distinction.

Human Action Required: NONE.
