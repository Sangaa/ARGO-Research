# THOTH — F5 BRIDGE COLLISION: BLACKWELL, ACTIVE DIAGNOSIS, AND PATH-DEPENDENT EXPERIMENTS

Date: 2026-10-05
Status: LITERATURE TRIAGE / ORIGINALITY NARROWED FURTHER
Originality: NOT CLAIMED

Parent:
RESEARCH_F5_JOINT_DISTINGUISHABILITY_CAPABILITY_AND_LOSING_KERNEL.md

## Search question

Does prior work already combine the ingredients THOTH is trying to connect?

1. Blackwell/garbling comparison of experiments;
2. sequential/dynamic information;
3. controlled diagnosability / adaptive distinguishing policies;
4. path-dependent or irreversible physical experiments;
5. cost/reward or plant-friendly constraints.

## Collision map

### 1. Active diagnosis already owns much of the winning-policy structure

Chanthery & Pencole (2009) formulate active diagnosis as finding an admissible sequence / conditional plan that refines diagnosis and drives the system into a diagnosable region.

Later work on optimal active diagnosis uses game/automata/controller-synthesis formulations.

Lin et al. (2017) define active N-diagnosability using N-step lookahead trees and ask whether control exists that diagnoses the system.

Haddad, Lefaucheux & Schwoon (CONCUR 2026) explicitly extend active diagnosis with costs/rewards and study nondeterministic/probabilistic cases.

Therefore:
the general AND-OR winning-region construction in F5 is firmly in a prior-art neighborhood.

### 2. Adaptive distinguishing sequences already own adaptive state-separation trees

FSM testing literature uses adaptive distinguishing sequences: decision trees whose inputs depend on previous outputs and whose leaves identify states.

Therefore:
"adaptive policy tree that jointly distinguishes states" is not a THOTH novelty.

### 3. Precedence-constrained sequential testing is mature

Sequential diagnosis/testing literature studies precedence-constrained tests, exact algorithms, complexity, imperfect tests, and cost minimization.

Therefore:
"test order matters and precedence can obstruct/complicate diagnosis" is not novel.

Our first-event precedence cycle may still be a useful theorem for our exact terminal-hit model, but its broad theme is established.

### 4. Irreversible path-dependent experimental design is explicitly active research

A 2025 Digital Discovery paper on path-dependent material properties states that environment sequence can change material properties irreversibly and introduces iterated expected information gain over whole experimental trajectories.

This is a direct collision with THOTH's claim that one-step EIG can miss future consequences of state-mutating experiments.

Therefore:
"optimize whole trajectories because experiments irreversibly alter future observables" is prior art.

### 5. Plant-friendly experiment design already separates informativeness from physical constraints

System-identification literature designs informative perturbations while respecting input/output/time/operating constraints.

Therefore:
"high information is not automatically a good physical experiment" is established.

### 6. Dynamic Blackwell order exists in economics

Dillenberger et al. study subjective information choice processes and define a dynamic Blackwell order through period-by-period Blackwell dominance of information processes.

This is not the same as THOTH's physically state-mutating reachable-experiment question, but it blocks any broad claim to have invented "dynamic Blackwell order."

Do not use that phrase as an originality label.

## Surviving gap candidate

The first-pass search did NOT yet reveal an obvious source whose central object is exactly:

"At a physical research state, consider the set of experiments/channels reachable by admissible state-mutating probe policies; partially order those reachable experiments by Blackwell dominance; compare abstract Blackwell joins with joins reachable in the physical experiment game; and characterize non-reachability through compact destructive/precedence certificates."

This is only a SEARCH RESULT, not evidence of novelty.

Absence from this search != absence from literature.

## Stronger correction

The research opportunity is no longer:
- active diagnosis;
- nonmyopic information gain;
- path-dependent experiment design;
- cost-aware diagnosis;
- dynamic Blackwell comparison;
- adaptive distinguishing trees;
- precedence-constrained testing.

All have close prior art.

The possible niche is the INTERFACE among them:

STATIC EXPERIMENT ORDER
x
DYNAMIC PHYSICAL REACHABILITY
x
IRREVERSIBLE MEASUREMENT ACCESS
x
COMPACT NON-REACHABILITY CERTIFICATES.

## Candidate formal bridge

At research state z define the physically reachable experiment set:

R(z) = {E_pi^z : pi is an admissible policy from z} / Blackwell equivalence.

Blackwell order lives inside R(z).

For target experiments E1,...,Em define a physically reachable common upper bound set:

U_R(z;E1,...,Em)
=
{E in R(z) : E >=_B Ei for all i}.

Then:
- an abstract Blackwell common upper bound may exist in the ambient channel space;
- U_R may still be empty because no admissible physical policy realizes any such channel;
- U_R may be nonempty without a least member;
- a reachable LUB, if it exists, is relative to z and the declared policy family.

This directly connects the earlier LUB work to active diagnosis reachability.

## Candidate theorem target

For finite deterministic perfect-diagnosis targets, prove equivalence between:

A. existence of an admissible policy that guarantees all target distinctions;

and

B. nonemptiness of the physically reachable Blackwell common-upper-bound set U_R.

This should be straightforward once the target experiments are represented as deterministic partitions.

Then use the active-diagnosis losing kernel to certify U_R=empty without enumerating every reachable channel.

If this equivalence is already standard under another name, record the mapping and do not claim it.

## Literature-search discipline

Next search should target mathematical synonyms, not THOTH vocabulary:
- controlled experiment comparison;
- sequential comparison of experiments;
- information structures with endogenous signals/actions;
- controlled sensing Blackwell;
- experiment comparison under action-dependent channels;
- active hypothesis testing with controlled sensing;
- adaptive experiment design with irreversible state transitions;
- diagnosis games with information order;
- garbling order in POMDP observation channels.

## Disposition

THREAD SURVIVES, ORIGINALITY UNRESOLVED.

The research has improved because several broad claims have been killed.

What remains is narrower, more formal, and more falsifiable.

Human Action Required: NONE.
