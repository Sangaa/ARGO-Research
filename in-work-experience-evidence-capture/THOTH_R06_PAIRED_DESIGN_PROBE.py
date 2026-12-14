"""Exposed design-feasibility calculation; no agent data or inference."""
from fractions import Fraction
from math import comb


def exact_two_sided(wins, losses):
    n = wins + losses
    if n == 0:
        return Fraction(1)
    tail = sum(comb(n, j) for j in range(min(wins, losses)+1))
    return min(Fraction(1), Fraction(2*tail, 2**n))

blocks = 6
arms = 3
print('proposed task blocks:', blocks)
print('separate session slots:', blocks * arms)
print('discordant_pairs wins losses ties exact_two_sided_under_sharp_null')
for wins, losses in ((6,0),(5,1),(5,0),(4,2),(3,0),(0,0)):
    print(wins+losses, wins, losses, blocks-wins-losses, exact_two_sided(wins,losses))
assert exact_two_sided(6,0) == Fraction(1,32)
assert exact_two_sided(5,1) == Fraction(7,32)
assert exact_two_sided(5,0) == Fraction(1,16)
assert exact_two_sided(0,0) == 1
print('PASS: design arithmetic only; no model evaluation')
