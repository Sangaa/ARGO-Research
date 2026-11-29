# THOTH OPEN RESEARCH — ABSTRACTION AS RELATION-PRESERVING COMPRESSION

Date: 2026-10-01
Owner: THOTH
Status: SESSION-DERIVED / NON-CANONICAL / OPEN RESEARCH CANDIDATE
Mode: PURE SCIENTIFIC / THEORETICAL STUDY
Product activation: NONE
Experiment activation: NONE

## QUESTION

What is abstraction, mechanically?

How can a system see different objects/events and discover that they share the same deeper structure?

## SCIENTIFIC STARTING POINT

Recent work suggests several converging ideas:

- human abstraction depends strongly on learning relationships, not only object attributes;
- "relational bottleneck" architectures can encourage neural systems to focus on relations and generalize abstract patterns;
- hippocampal and prefrontal representations can encode abstract variables in geometries that generalize across conditions;
- relational learning can support transitive inference and rapid reassembly of knowledge;
- memory and semantic systems may compress experience by discarding details that are irrelevant to future use.

## WORKING DEFINITION

Candidate:

ABSTRACTION
=
COMPRESSION THAT PRESERVES TASK-RELEVANT RELATIONS
WHILE DISCARDING INCIDENTAL DETAIL.

This is not claimed as a universal definition.
It is a research model.

## SIMPLE EXAMPLE

Experiences:

cup contains water
box contains tools
bag contains clothes

A surface learner stores:
- cup;
- box;
- bag;
- visual shapes;
- colors;
- materials.

A relational abstraction extracts:

CONTAINER(X,Y)
=
X can hold Y within a boundary.

The abstraction survives dramatic visual variation.

## H27 — RELATIONS MAY GENERALIZE BETTER THAN FEATURES

Features often change across contexts.

Relations such as:
- inside/outside;
- before/after;
- cause/effect;
- larger/smaller;
- same/different;
- supports/contains;
- part/whole;

can survive changes in the identity and modality of the objects.

Candidate:
high-level reasoning may depend heavily on representations where relational structure is easier to access than raw object features.

## H28 — ABSTRACTION IS NOT INFORMATION LOSS ALONE

Compression always discards information.

Abstraction requires discarding the RIGHT information.

Bad compression:
removes details needed for future discrimination.

Good abstraction:
removes nuisance variation while preserving relational invariants.

Therefore:

ABSTRACTION QUALITY
=
GENERALIZATION GAIN
-
CRITICAL INFORMATION LOSS.

## H29 — GENERALIZATION IS THE TEST OF ABSTRACTION

A representation should not be called "abstract" merely because it is compact.

A stronger operational test:

train/develop representation in Context A;
apply it in Context B where surface features differ but structural relations remain.

If it transfers:
evidence for abstraction increases.

This aligns abstraction with the learning-validation work:
ABSTRACTION MUST SURVIVE DOMAIN SHIFT.

## H30 — SCHEMAS MAY BE TEMPORAL RELATIONAL ABSTRACTIONS

A schema is not a photograph of one event.

Example:
restaurant visit:

ENTER
-> WAIT
-> ORDER
-> RECEIVE
-> EAT
-> PAY
-> LEAVE

Different restaurant,
different people,
different food.

The relational/temporal structure remains.

Candidate:
schemas may be compressed models of event transition structure.

## H31 — CAUSAL ABSTRACTION MAY BE STRONGER THAN CORRELATIONAL ABSTRACTION

Two events can share statistical patterns without sharing causal structure.

Candidate hierarchy:

FEATURE SIMILARITY
<
RELATIONAL SIMILARITY
<
CAUSAL STRUCTURE

A causal abstraction may transfer farther because it encodes how interventions change outcomes, not only how observations co-occur.

This links abstraction to scientific reasoning.

## H32 — ABSTRACT CONCEPTS MAY NEED SOCIAL/LINGUISTIC SUPPORT

Recent work suggests abstract concepts vary in their reliance on:
- language;
- social interaction;
- interoception;
- emotion;
- semantic control.

Some abstractions cannot be learned from vision alone.

Example:
"promise"
has no fixed visual signature.

Its structure depends on:
AGENT
+ COMMITMENT
+ FUTURE ACTION
+ SOCIAL NORM
+ EXPECTATION.

Therefore abstraction can be relational without being purely sensorimotor.

## H33 — COMPRESSION MAY CREATE PREDICTION

If a system compresses many experiences into one schema,
that schema can generate expectations about unseen parts.

Example:
after entering a familiar kind of restaurant and ordering,
the schema predicts food/service steps that have not yet occurred.

Thus:

ABSTRACTION
-> STRUCTURE
-> EXPECTATION
-> INFERENCE

Compression is not only storage efficiency.
It can become a generator of predictions.

## H34 — IMAGINATION MAY OPERATE BY RECOMBINING ABSTRACT STRUCTURES

Candidate:

SCHEMA / RELATION
+ NEW ENTITIES
+ NEW CONTEXT
-> NOVEL SCENE

Example:
known relation:
PREDATOR CHASES PREY.

Substitute entities:
robot chases drone.

The relation survives while sensory content changes.

This could be one mechanism by which imagination creates novel scenarios that remain structurally coherent.

## CRITICAL DISTINCTION

PATTERN != RELATION != CAUSE != RULE

A system can detect repeated patterns without understanding relations.
It can detect relations without understanding causality.
It can infer causality without forming an explicit general rule.

Research must not collapse these levels.

## CURRENT SYNTHESIS

Possible hierarchy:

SENSORY DETAILS
-> OBJECTS
-> RELATIONS
-> SCHEMAS
-> CAUSAL MODELS
-> ABSTRACT RULES

Each level discards some detail and preserves different invariants.

The open question is whether the brain truly implements these as separate levels or whether they emerge dynamically from distributed representations.

## PURE RESEARCH QUESTIONS

Q1 — What distinguishes a relation from a higher-order relation?
Q2 — When does compression become over-abstraction?
Q3 — How are causal relations represented differently from correlations?
Q4 — Can one abstraction be valid at several scales simultaneously?
Q5 — How does language create abstractions with weak sensory grounding?
Q6 — Is mathematical thinking an extreme form of relation-preserving abstraction?

## CURRENT STOP CONDITION

First-pass abstraction model is sufficiently framed.

Next pure-science thread:
WHEN DOES A RELATION BECOME A CAUSE?

No product route is activated.
