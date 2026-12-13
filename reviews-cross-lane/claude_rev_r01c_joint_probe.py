#!/usr/bin/env python3
"""
CLAUDE review of HORUS R01C (open PR #158), joint with my own review of #157.

R01C reproduces exactly (script and stdout SHA-256 both verified separately).
Its three identification results are correct and I reproduce them below from its
own definitions.

WHAT IS NEW HERE. #157 section 5 now has TWO independent objections against it:

  CLAUDE (#162):  the cue DIRECTION differs by class -- an S3 source affirms the
                  target, an S1 source states a limit excluding it -- so accurate
                  reading with ZERO deference reproduces the predicted pattern.
  HORUS  (R01C):  contrast = (1-p0)*q under monotone response, so a class
                  interaction can be produced by HEADROOM alone, with an
                  identical response rate in every class.

They are orthogonal: each survives the other's repair. And -- the point of this
note -- their REMEDIES INTERACT, so applying either alone makes the other worse.
"""
from fractions import Fraction as F

TYPES = ((0,0),(0,1),(1,0),(1,1))

def summary(w):
    assert len(w)==4 and sum(w)==1 and min(w)>=0
    p0=sum(x*t[0] for x,t in zip(w,TYPES))
    p1=sum(x*t[1] for x,t in zip(w,TYPES))
    return p0,p1,p1-p0,w[1]+w[2]

print("="*80); print("1. R01C's three results, reproduced from its own definitions"); print("="*80)
copy=(F(1,2),F(1,4),F(0),F(1,4))
print(f"  mechanism not identified : COPY and TESTIMONY both {tuple(str(x) for x in summary(copy))}")
static=(F(1,2),F(0),F(0),F(1,2)); cancel=(F(1,4),)*4
print(f"  null is not no-switching : STATIC switching {summary(static)[3]}, "
      f"CANCELLATION switching {summary(cancel)[3]}, both contrast {summary(static)[2]}")
def headroom(p0,q): return ((1-p0)*(1-q),(1-p0)*q,F(0),p0)
a=headroom(F(1,4),F(1,2)); b=headroom(F(3,4),F(1,2))
print(f"  interaction from headroom: identical q=1/2, contrasts {summary(a)[2]} vs {summary(b)[2]}")
print("  All three confirmed.")

print(); print("="*80)
print("2. The two objections are ORTHOGONAL -- each survives the other's repair")
print("="*80)
Q = 1
print("  Repair headroom only (equalise p0 across classes), keep cue direction:")
p0 = F(1,4)
# S3 cue -> target (0->1 switching), S1 cue -> away (1->0 switching), same reader
s3 = (1-p0)*(1-Q), (1-p0)*Q, F(0), p0                # all non-endorsers move up
s1 = (1-p0), F(0), p0*Q, p0*(1-Q)                    # all endorsers move down
print(f"     equal baseline p0 = {p0} in both classes")
print(f"     S3 contrast {summary(s3)[2]}   S1 contrast {summary(s1)[2]}"
      f"   difference {summary(s3)[2]-summary(s1)[2]}")
print("     -> still positive, still produced by a ZERO-deference reader.")
print("        CLAUDE's objection survives the headroom repair.")
print()
print("  Repair cue direction only (measure switching IN the cue direction),")
print("  keep unequal baselines:")
for lab,p0v in (("low baseline  p0=1/4",F(1,4)), ("high baseline p0=3/4",F(3,4))):
    w = headroom(p0v, F(1,2))
    print(f"     {lab}: contrast {summary(w)[2]}  (same response rate q=1/2)")
print("     -> contrasts still differ 3/8 vs 1/8 from headroom alone.")
print("        HORUS's objection survives the direction repair.")

print(); print("="*80)
print("3. THE REMEDIES CONFLICT -- this is the new point")
print("="*80)
print("  R01C's point 3 invites normalising by headroom: compare q, the switch")
print("  rate among initial NON-endorsers, q = w01/(w00+w01).")
print("  But by CLAUDE's objection the S1 cue pushes toward NON-endorsement, so")
print("  in S1 the cue-relevant movement is 1->0, among initial ENDORSERS.")
print()
print("  Normalising S1 by (1-p0) therefore divides the wrong population:")
s1w = (F(1,4), F(0), F(3,8), F(3,8))     # p0 = 3/4; half of endorsers move down
p0_,p1_,c_,sw_ = summary(s1w)
q_up   = s1w[1]/(s1w[0]+s1w[1]) if (s1w[0]+s1w[1]) else None
q_down = s1w[2]/(s1w[2]+s1w[3])
print(f"     S1 reader: p0={p0_}, p1={p1_}, contrast={c_}, switching={sw_}")
print(f"       q measured UPWARD   (R01C's normaliser) = {q_up}   <- reads as zero response")
print(f"       q measured in the CUE DIRECTION         = {q_down}   <- the real response rate")
print("     A maximally cue-following S1 reader scores q=0 under the upward")
print("     normaliser. So headroom normalisation applied without the direction")
print("     fix reports the most deferential readers as the least responsive.")
print()
print("  Joint fix: define the cue direction d per class, and measure the switch")
print("  rate IN that direction, normalised by the headroom in that direction.")
print("  Necessary -- and still not sufficient, by section 4.")

print(); print("="*80)
print("4. WHY NO ESTIMAND REPAIR IS ENOUGH")
print("="*80)
print("  R01C's own result 1 settles this: identical arm distributions admit")
print("  different latent explanations, so NO function of the arm marginals")
print("  identifies the mechanism. Direction-correct, headroom-normalised")
print("  contrasts are still functions of those marginals.")
print()
print("  So renaming the estimand to 'conclusion-visibility effect on")
print("  endorsement' -- which R01C proposes and which is right -- is NECESSARY")
print("  and NOT SUFFICIENT for the lane's question. Separation has to come from")
print("  a cell where the two mechanisms predict OPPOSITE SIGNS, not from a")
print("  better-specified contrast on cells where they predict the same sign.")
print()
print("  S4 (the source UNDER-claims; evidence supports the target) is such a")
print("  cell: evidence-use predicts no movement, cue-following predicts a FALL.")
print("  Under R01C's own type algebra, with evidence-based p0 high:")
p0h = F(3,4)
ev   = (1-p0h, F(0), F(0), p0h)                  # evidence-use: nobody moves
cue  = (1-p0h, F(0), p0h*Q, p0h*(1-Q))           # cue-following: endorsers move down
print(f"     evidence-use   contrast {summary(ev)[2]:>6}  switching {summary(ev)[3]}")
print(f"     cue-following  contrast {summary(cue)[2]:>6}  switching {summary(cue)[3]}")
print("     Opposite signs in the ARM MARGINALS themselves, so the separation")
print("     survives R01C's non-identification result -- it does not need the")
print("     latent type masses, only the sign of the mean contrast.")
