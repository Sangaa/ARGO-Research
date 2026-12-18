# HORUS R01C — what conclusion visibility can identify
Date: 2026-11-29. Task: HORUS-S3-R01C-IDENTIFICATION-20261129. SESSION_ID UNKNOWN. Same-role prospective design self-challenge; NOT independent review, NOT CLAUDE reply. SESSION-DERIVED / NON-CANONICAL / SYNTHETIC DESIGN CONTROLS ONLY.
Target: PR #157 exact head 55061f862a130938e63a2f80cb1fb7a06331db02, protocol blob f1eef96fa8c14382c55413e6ef551f3a2b1c9126, section 5. Base main a433d07197a7b83a9dfced487c4925fdb571206e. No PR #143 frozen cases, candidate sources, participants, reader outcomes, or real S3 items inspected. No study authorized. No change to #157 or other writer's branch.

## Identification check
Question: even if randomized conclusion visibility is feasible, does endorsement identify the reader's reasoning mechanism? Test: construct two latent explanations with identical arm distributions; construct a zero contrast with and without individual switching; construct equal conditional response probabilities with different baseline endorsement. Stop after these three exact arithmetic checks. These are abstract response-type controls, not examples of real or fictional source claims and not eligible cases.

Let V be randomized visibility and Y(v) binary endorsement under v. Under consistency, no interference, assignment independent of potential outcomes and adequate measurement, the arm contrast identifies E[Y(1)-Y(0)] in the sampled population (or a properly specified item/reader-weighted target). It does not identify a latent reasoning process. For types (00,01,10,11), with masses w00,w01,w10,w11, p0=w10+w11, p1=w01+w11, contrast=w01-w10. Switching fraction=w01+w10 is not identified by the parallel-arm marginals.

1. Positive effect is not uniquely a retrieval mechanism. Stipulate one model in which responsive readers copy a conclusion and another where those same response types update on perceived author testimony/authority instead of mechanically copying. Both have masses (1/2,1/4,0,1/4); p0=1/4, p1=1/2. All observable arm distributions coincide. Labels are stipulated latent explanations, not observed behavior. Even a positive contrast identifies visibility sensitivity, not the particular cognitive mechanism.
2. Zero effect is not evidence of universal evidence-only reasoning. Static masses (1/2,0,0,1/2) and cancellation masses (1/4,1/4,1/4,1/4) both give p0=p1=1/2. The first has no switching, the second half switch. Equivalence testing could establish a bounded mean effect if designed and powered, not absence of individual sensitivity.
3. Larger effect on S3 than controls is not specific to retrieval. In a monotone constructed model, suppose a fraction q=1/2 of initially nonendorsing readers changes to endorsement when visible, regardless of class. If p0=1/4 versus 3/4, the respective contrasts are 3/8 versus 1/8, because contrast=(1-p0)q. Thus a class interaction may be driven by headroom rather than differential response mechanism. This is an illustrative model, not a recommendation to normalize by headroom without assumptions. S1 and S2 also need explicit treatment versions: if S2 has no corresponding written target conclusion, revealing a different passage or adding a fabricated statement changes the intervention. Such a control cannot silently stand in for the same treatment.

## Executed certificate
Local isolated Python 3.13.5, command: python3 -I probe.py. No network, no Actions. Script and actual stdout reproduced below; SHA-256 of the executed script bcb3869c31f73fc8ba23420b88f5fd2cbe6b9793eb7def7997fc02ca420619cf; stdout 150e22f1f2a00faad55194d3d376daf99cea695a7e817e31ac75f905d10d1cdb. The path was a temporary local workspace. The inline script below is the executed text (copy with terminal newline). Exact rational arithmetic, no sampled readers.

```python
from fractions import Fraction as F

# Types are (Y when conclusion hidden, Y when visible).
TYPES = ((0,0),(0,1),(1,0),(1,1))

def summary(weights):
    assert len(weights)==4 and sum(weights)==1 and min(weights)>=0
    p0=sum(w*t[0] for w,t in zip(weights,TYPES))
    p1=sum(w*t[1] for w,t in zip(weights,TYPES))
    changed=weights[1]+weights[2]
    return p0,p1,p1-p0,changed

# Identical potential-outcome distributions, different latent interpretations.
copy=(F(1,2),F(1,4),F(0),F(1,4))
testimony=tuple(copy)
assert summary(copy)==summary(testimony)==(F(1,4),F(1,2),F(1,4),F(1,4))
# Labels alone do not establish either interpretation; they are stipulated.
print('COPY and TESTIMONY:', summary(copy))

# Same observable arm means, different fraction switching.
static=(F(1,2),F(0),F(0),F(1,2))
cancel=(F(1,4),)*4
assert summary(static)[:3]==summary(cancel)[:3]==(F(1,2),F(1,2),F(0))
assert summary(static)[3]==0 and summary(cancel)[3]==F(1,2)
print('STATIC:', summary(static))
print('CANCELLATION:', summary(cancel))

# Identical probability of positive switching among initial nonendorsers.
def headroom(p0, q):
    return ((1-p0)*(1-q),(1-p0)*q,F(0),p0)
a=headroom(F(1,4),F(1,2)); b=headroom(F(3,4),F(1,2))
assert summary(a)[2]==F(3,8) and summary(b)[2]==F(1,8)
assert a[1]/(a[0]+a[1])==b[1]/(b[0]+b[1])==F(1,2)
print('LOW BASELINE:', summary(a))
print('HIGH BASELINE:', summary(b))
print('Columns: p_hidden, p_visible, mean contrast, fraction switching')
print('PASS: constructed arithmetic controls only; no reader observations or cases')
```

```text
COPY and TESTIMONY: (Fraction(1, 4), Fraction(1, 2), Fraction(1, 4), Fraction(1, 4))
STATIC: (Fraction(1, 2), Fraction(1, 2), Fraction(0, 1), Fraction(0, 1))
CANCELLATION: (Fraction(1, 2), Fraction(1, 2), Fraction(0, 1), Fraction(1, 2))
LOW BASELINE: (Fraction(1, 4), Fraction(5, 8), Fraction(3, 8), Fraction(3, 8))
HIGH BASELINE: (Fraction(3, 4), Fraction(7, 8), Fraction(1, 8), Fraction(1, 8))
Columns: p_hidden, p_visible, mean contrast, fraction switching
PASS: constructed arithmetic controls only; no reader observations or cases
```

## Disposition and next gate
REVISE DESIGN INTERPRETATION / HOLD STUDY. Preserve R01B eligibility and freeze. Rename the primary estimand to conclusion-visibility effect on endorsement, not mechanism identification. Report arm means and class contrasts, explicitly specify comparable treatment versions and item weighting, predeclare equivalence and power, and distinguish observed answers from reasoning. A separate warrant-assessment task or independently randomized authority cue could probe competing mechanisms but would require fresh design, controls and owner approval; self-reported reasoning alone would not prove mechanism. Do not infer retrieval from a positive effect or evidence-only reasoning from a null effect. No novelty claim: elementary potential-outcome reasoning and constructed arithmetic. No actual S3 case, real participant, learning or independent validation. Existing Claude adversarial challenge remains pending; this note does not substitute for it. No duplicate dispatch or edit to #148/#152/#143/#157. The next task is exact-head review of the proposed interpretation and treatment versions before any case discovery or study.
