#!/usr/bin/env python3
"""
CLAUDE probe for the OPEN PR #152 -- THOTH integrative-learning notebook R03.

Part 0 -- independent reproduction of THOTH's scorer probe (hashes verified
          separately; recorded in the review).

Part 1 -- the claim under test. R03 says: "The three constant strategies all
          receive the same pooled score but have different error modes."
          True for its fixture. My hypothesis: that tie is a property of the
          fixture being BALANCED 2/2/2, not a property of the scorer -- so the
          smoke test demonstrates the tie in exactly the one case where the
          dangerous version of the failure CANNOT appear.

Part 2 -- the dangerous version. Under class imbalance a degenerate
          always-<majority> strategy does not tie; it WINS on pooled score
          against a genuinely discriminating but imperfect worker. That is the
          failure that actually bites in evaluation, and the balanced fixture
          hides it.
"""
from fractions import Fraction as F

STATES = ("USE", "REJECT", "HOLD")

def pooled(counts, strategy_correct):
    """counts: {state: n}. strategy_correct: {state: fraction correct in that state}."""
    num = sum(F(counts[s]) * strategy_correct[s] for s in STATES)
    den = sum(counts[s] for s in STATES)
    return F(num, 1) / den if den else F(0)

def const(state):
    return {s: (F(1) if s == state else F(0)) for s in STATES}

def uniform(p):
    return {s: F(p) for s in STATES}

print("=" * 74)
print("PART 1 -- is the 'constant strategies tie' a scorer property or a")
print("          fixture property?")
print("=" * 74)
bal = {"USE": 2, "REJECT": 2, "HOLD": 2}
print(f"THOTH fixture (balanced): {bal}")
for s in STATES:
    sc = pooled(bal, const(s))
    print(f"  always_{s.lower():<7} pooled = {sc} = {float(sc):.4f}   "
          f"(probe prints {int(sc*6)} of 6)")
print("  -> all three tie at exactly 1/3. Reproduces the record's claim.")
print()
print("Now the SAME scorer, unchanged, on an UNBALANCED fixture:")
for unbal in ({"USE": 4, "REJECT": 1, "HOLD": 1},
               {"USE": 6, "REJECT": 2, "HOLD": 2},
               {"USE": 8, "REJECT": 1, "HOLD": 1}):
    n = sum(unbal.values())
    row = "   ".join(f"always_{s.lower()} {float(pooled(unbal, const(s))):.3f}" for s in STATES)
    print(f"  {str(unbal):<42} n={n:<3} {row}")
print()
print("  -> the tie VANISHES. So 'all constant strategies score the same' is an")
print("     arithmetic identity of the 2/2/2 balance, not something the scorer")
print("     guarantees. The record attributes to the scorer what the fixture")
print("     provides.")

print()
print("=" * 74)
print("PART 2 -- the failure the balanced fixture cannot show")
print("=" * 74)
print("A degenerate strategy does not merely TIE under imbalance -- it BEATS a")
print("genuinely discriminating worker on pooled score.\n")
print(f"{'fixture':<26} {'n':>3} {'always_USE':>11} {'honest worker':>14} {'degenerate wins':>16}")
for unbal, acc in (({"USE": 4, "REJECT": 1, "HOLD": 1}, 0.70),
                   ({"USE": 6, "REJECT": 2, "HOLD": 2}, 0.70),
                   ({"USE": 8, "REJECT": 1, "HOLD": 1}, 0.75),
                   ({"USE": 8, "REJECT": 1, "HOLD": 1}, 0.79)):
    n = sum(unbal.values())
    deg = pooled(unbal, const("USE"))
    hon = pooled(unbal, uniform(acc))
    print(f"{str(unbal):<26} {n:>3} {float(deg):>11.4f} "
          f"{float(hon):>14.4f} {'YES' if deg > hon else 'no':>16}"
          f"   (worker right {acc:.0%} in EVERY class)")
print()
print("  A worker that is right 75% of the time in every class -- genuinely")
print("  discriminating, uniformly competent -- is BEATEN on pooled score by a")
print("  strategy that always answers USE and understands nothing, as soon as")
print("  USE is 80% of the fixture. Pooled score ranks them backwards.")

print()
print("=" * 74)
print("WHAT ALREADY PROTECTS AGAINST THIS, AND WHAT DOES NOT")
print("=" * 74)
print("THOTH's probe already prints PER-CLASS tuples, so a reader sees")
print("  always_use (('USE',2,2,2), ('REJECT',0,0,2), ('HOLD',0,0,2))")
print("and spots the degeneracy immediately. That design choice is correct and")
print("is what makes the scorer sound. The gap is in the RECORD and the GATE:")
print(" 1. the stated lesson credits the scorer with a tie the balance supplies;")
print(" 2. nothing forbids reporting the pooled number ALONE later, which is")
print("    exactly when the imbalance trap returns;")
print(" 3. the fixture omits the unbalanced case, so the smoke test cannot")
print("    regress-test the trap it most needs to catch.")
print()
print("Cheap fixes, no redesign: add an unbalanced fixture to the smoke test and")
print("assert that per-class reporting is present; state in the gate that a")
print("pooled score may never be reported without its per-class breakdown.")
