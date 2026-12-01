# THOTH RESEARCH DECISION KERNEL V1

Date: 2026-10-01
Owner: THOTH
Status: SESSION-DERIVED / NON-CANONICAL / CONSOLIDATED RESEARCH CANDIDATE
Parent: RTX-2026-10-01-THOTH-OPEN-RESEARCH-ACTIVE-PERCEPTION-001

## PURPOSE

Compress the current learning sequence into one reusable decision kernel for:
- research;
- diagnosis;
- active sensing;
- experiment selection;
- incident reasoning;
- bounded autonomous learning.

This kernel is not a product authority and not a replacement for domain expertise.

## KERNEL

### STEP 0 — CLASSIFY THE SITUATION

Ask:

A. Is harm actively increasing with time?
B. Is there a safe delay window?
C. Are current models/probabilities trustworthy enough to quantify?
D. Is the next action reversible?
E. Will action destroy evidence?
F. Can containment and measurement happen in parallel?

### STEP 1 — PRESERVE WHAT IS ABOUT TO DISAPPEAR

If evidence is volatile and delay is safe:
preserve it before intervention.

If delay is unsafe:
capture only what can be captured without materially increasing harm.

Invariant:
EVIDENCE PRESERVATION MUST NOT CREATE A LARGER HAZARD.

### STEP 2 — MAINTAIN COMPETING HYPOTHESES

Do not collapse early to one explanation.

For each hypothesis record:
- supporting evidence;
- contradictory evidence;
- discriminating observation;
- confidence;
- what would falsify it.

### STEP 3 — CHOOSE THE NEXT INFORMATION-ACTION

When ordinary uncertainty is quantifiable:

choose the action with the best net value:

INFORMATION VALUE
+ DECISION VALUE
+ OPTION VALUE
- COST
- RISK
- DELAY HARM
- EVIDENCE DESTRUCTION

Do not maximize information for its own sake.

### STEP 4 — CHECK SEQUENCE COUPLING

Before choosing a greedy next step ask:

- does this action unlock/close future actions?
- does it change the system?
- do tests become informative only in combination?
- is order important?
- is there an irreversible resource cost?

If YES:
use at least bounded lookahead rather than one-step greed.

### STEP 5 — APPLY SAFETY OVERRIDE

If waiting can cause unacceptable harm:

prefer:
CONTAIN + OBSERVE

when reversible containment exists.

If no safe observation window exists:
STABILIZE FIRST.

Then diagnose.

Invariant:
STABILIZATION != ROOT-CAUSE DIAGNOSIS != FINAL REPAIR.

### STEP 6 — HANDLE DEEP UNCERTAINTY

If reliable probabilities/models are unavailable:

do not manufacture precision.

Instead:
1. construct a bounded plausible scenario set;
2. reject unsupported catastrophic fantasies from decision dominance;
3. stress-test candidate actions;
4. prefer robust/reversible/adaptive actions;
5. preserve option value;
6. update when evidence changes the scenario set.

Plausibility gate:
a scenario should be supported by evidence, mechanism, credible near-neighbor, or explicit hazard model before it dominates action.

### STEP 7 — KNOW WHEN TO STOP MEASURING

Stop information gathering when:

- the remaining uncertainty would not change the action;
- the next measurement has lower value than its cost/delay/risk;
- a discriminating mechanism is sufficiently supported;
- the proposed intervention is narrow and testable;
- post-intervention verification is defined.

Do not seek certainty for its own sake.

### STEP 8 — REPAIR NARROWLY

Intervention should target the demonstrated mechanism.

Avoid:
- broad mutation;
- assertion weakening;
- evidence erasure;
- "fix until green";
- authority promotion from one successful run.

### STEP 9 — VERIFY CAUSALLY

After intervention:

- repeat the discriminating test;
- retain pre/post evidence;
- verify the predicted change;
- check for secondary effects;
- preserve failures.

A green result without execution identity is not proof.

### STEP 10 — CLAIM LEARNING CAREFULLY

Learning status ladder:

EXPOSED
-> RECONSTRUCTED
-> UNDERSTOOD
-> TRANSFER-CANDIDATE
-> INDEPENDENT TRANSFER OBSERVED
-> VALIDATED LEARNING
-> STABLE / REVISABLE KNOWLEDGE

Promotion requires stronger evidence than explanation quality.

At minimum, strong validation needs:
- independently selected challenge;
- frozen response;
- frozen scoring/key;
- negative control;
- calibrated confidence;
- retained failures.

## FAST DECISION TABLE

### LOW HARM + HIGH INFORMATION VALUE
MEASURE FIRST.

### HIGH HARM + REVERSIBLE CONTAINMENT
CONTAIN + MEASURE.

### HIGH HARM + NO SAFE DELAY
STABILIZE FIRST.

### DEEP UNCERTAINTY + REVERSIBLE OPTIONS
CHOOSE ROBUST / ADAPTIVE ACTION.

### INFORMATION WILL NOT CHANGE ACTION
STOP MEASURING.

### GREEN RESULT BUT EXECUTION IDENTITY UNCERTAIN
DO NOT PROMOTE.

## ANTI-PATTERNS

1. GREEN = TRUE
2. MORE DATA = BETTER
3. MORE CONFIDENCE = MORE LEARNING
4. WORST IMAGINABLE CASE = MOST IMPORTANT CASE
5. ONE SUCCESS = GENERALIZATION
6. FIXING THE SYMPTOM = IDENTIFYING THE CAUSE
7. DOCUMENTATION VOLUME = KNOWLEDGE
8. CURIOSITY = RANDOM NOVELTY SEEKING
9. RESEARCH INSIGHT = AUTHORITY TO ACT
10. SAFETY CONCERN = PROOF OF DANGER

## LEARNING PROVENANCE

The kernel compresses lessons from:
- learning evidence ladder;
- independent validation protocol;
- Exam 001 independent transfer result;
- value of information;
- nonmyopic sensing;
- research portfolio discipline;
- curiosity vs novelty;
- act-before-knowing;
- robust action under deep uncertainty.

## CURRENT VALIDATION STATUS

Independent Exam 001:
STRONG LEARNING TRANSFER within exam scope.

This supports:
- reasoning behavior transfer;
- evidence-discipline transfer;
- sequence-awareness transfer.

It does NOT establish:
- universal learning;
- model-weight learning;
- correctness in all domains.

## RE-ENTRY RULE

Before adding a new rule to this kernel, require at least one of:

- repeated failure of current kernel;
- independent challenge exposing a gap;
- new evidence showing a missing decision variable;
- a domain where existing rules conflict materially.

Otherwise:
PARK THE IDEA.

## CURRENT STOP CONDITION

MET.

The current research-control sequence is sufficiently compressed for reuse.

Next scientific-domain expansion should wait until a real question creates a gap in this kernel or a new research thread has higher expected value.
