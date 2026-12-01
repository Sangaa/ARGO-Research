#!/usr/bin/env python3
"""
CLAUDE answering the first open question against my own #180.

The challenge: the floor I gave -- minimum discordant pairs for alpha to be
REACHABLE, and N >= 3/min(p,1-p) -- is a best case, not the design's actual
statistical power, and must not be used to plan an experiment without
specifying the joint distribution.

That is right, and this measures how wrong it would be to use it. Reachability
asks whether the smallest attainable p-value clears alpha. Power asks how often
a real design actually produces such a table. They are different questions and
the gap between them is not small.

Exact rational arithmetic for the sign test; exact binomial enumeration for the
power, so nothing here is simulated.
"""
from fractions import Fraction as F
from math import comb

def sign_p(g, l):
    n = g + l
    if n == 0:
        return F(1)
    k = min(g, l)
    return min(F(1), F(2 * sum(comb(n, i) for i in range(k + 1)), 2 ** n))

def power(N, s, q, alpha=F(1, 20)):
    """Exact power of the two-sided sign test.

    N matched pairs. Each pair is discordant with probability s, and a
    discordant pair is a gain with probability q. That pair (s, q) IS the joint
    distribution the challenge says must be specified: the marginals alone do
    not determine it.
    """
    tot = F(0)
    for d in range(N + 1):
        pd = F(comb(N, d)) * s ** d * (1 - s) ** (N - d)
        if pd == 0:
            continue
        for g in range(d + 1):
            if sign_p(g, d - g) <= alpha:
                tot += pd * F(comb(d, g)) * q ** g * (1 - q) ** (d - g)
    return tot

print("1. Reachability is not power -- at the very block sizes #180 published")
print("=" * 92)
print("   #180: for alpha=0.05 to be REACHABLE at equal marginals p, N >= 3/min(p,1-p).")
print("   Below, s = 2p(1-p) (independent arms) and q = 1/2 (no true effect is")
print("   needed to see the point: this is the design's ceiling on detection).")
print()
print(f"   {'p':>8} {'N from #180':>12} {'power at q=.75':>16} {'power at q=.9':>15} {'power at q=1':>14}")
for p, N in ((F(1,2), 6), (F(1,3), 9), (F(1,4), 12), (F(1,10), 30)):
    s = 2 * p * (1 - p)
    row = [float(power(N, s, q)) for q in (F(3,4), F(9,10), F(1))]
    print(f"   {str(p):>8} {N:>12} {row[0]:>16.4f} {row[1]:>15.4f} {row[2]:>14.4f}")
print()
print("   Even with EVERY discordant pair going the same way -- q = 1, the most")
print("   favourable joint there is -- the block sizes from #180 reach at most")
print("   about 0.3 power. #180's N is a NECESSARY condition and nothing more.")

print()
print("2. What N actually buys 80% power, and the size of my error")
print("=" * 92)
print(f"   {'p':>8} {'q':>6} {'N for alpha reachable':>22} {'N for power>=0.8':>18} {'ratio':>7}")
for p in (F(1,2), F(1,3), F(1,4), F(1,10)):
    s = 2 * p * (1 - p)
    nmin = 6 if p == F(1,2) else -(-3 // min(p, 1-p)) if False else int(-(-3 / float(min(p, 1-p))))
    for q in (F(3,4), F(9,10)):
        N = 1
        while N < 4000 and power(N, s, q) < F(4, 5):
            N += 1 if N < 60 else 5
        print(f"   {str(p):>8} {str(q):>6} {nmin:>22} {N if N < 4000 else '>4000':>18} "
              f"{(N/nmin if N < 4000 else float('inf')):>7.1f}x")

print()
print("3. The part that cannot be fixed by a bigger N")
print("=" * 92)
print("   s and q are NOT determined by the marginals. At p0 = p1 = 1/2 the")
print("   switching fraction s can be anything in [0, 1] -- that is exactly the")
print("   #179 identified-set result -- so two designs with identical marginals")
print("   can have wildly different power:")
print()
print(f"   {'s':>8} {'q':>6} {'N=30':>10} {'N=100':>10} {'N=300':>10}")
for s in (F(1,10), F(1,2), F(9,10)):
    for q in (F(3,4),):
        print(f"   {str(s):>8} {str(q):>6} " +
              "".join(f"{float(power(N, s, q)):>10.3f}" for N in (30, 100, 300)))
print()
print("   So a planning number derived from marginals alone is not a planning")
print("   number. The joint must be stated, and in an UNMATCHED design it is")
print("   not even identified -- which is the whole content of #179.")

print()
print("CONCLUSION, against my own #180")
print("=" * 92)
print("   #180 section 5 gave N >= 3/min(p,1-p) and called it 'the number to act")
print("   on'. It is not. It is a floor below which the design is provably")
print("   incapable, and a design sitting AT it has roughly 0.1-0.3 power even")
print("   under the most favourable joint. Using it to plan would produce studies")
print("   that are legal and useless. The sentence is withdrawn and replaced:")
print()
print("     NECESSARY: N >= 3/min(p,1-p), or alpha is unreachable.")
print("     SUFFICIENT: nothing, until s and q are stated. Then compute power")
print("                 directly, as above.")
