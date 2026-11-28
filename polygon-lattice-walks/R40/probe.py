from functools import lru_cache
from itertools import product
from fractions import Fraction as F


def solve(tests, weights, costs):
    n=len(weights)
    @lru_cache(None)
    def mass(s):
        return sum(weights[i] for i in range(n) if s>>i&1)
    @lru_cache(None)
    def dp(s):
        if s.bit_count()<=1:return 0
        return min(costs[j]*mass(s)+dp(s&t)+dp(s&~t)
                   for j,t in enumerate(tests) if s&t and s&~t)
    return dp,mass


def trees(tests,s):
    if s.bit_count()<=1:
        yield ()
        return
    for j,t in enumerate(tests):
        if s&t and s&~t:
            for left in trees(tests,s&t):
                for right in trees(tests,s&~t):
                    yield (j,s,left,right)


def cost(tree,weights,costs):
    if not tree:return 0
    j,s,l,r=tree
    return costs[j]*sum(w for i,w in enumerate(weights) if s>>i&1)+cost(l,weights,costs)+cost(r,weights,costs)


def main():
    tests=(1,2,8,20,51,64,220);weights=(1,)*8;costs=(1,)*7
    dp,mass=solve(tests,weights,costs)
    vals=[(t, min(t.bit_count(),8-t.bit_count()),8+dp(t)+dp(255^t)) for t in tests]
    assert vals==[(1,1,29),(2,1,29),(8,1,28),(20,2,26),(51,4,26),(64,1,28),(220,3,25)]
    assert dp(255)==25
    print('mask | smaller branch | optimal total depth conditional on root')
    for v in vals:print(*v)
    print('expected cost: balanced',F(26,8),'optimal',F(25,8))
    # Four hypotheses; all possible nonconstant binary tests up to complementation.
    universe=tuple(range(1,8));families=cases=tree_checks=0
    for selection in range(1,1<<7):
        ts=tuple(t for i,t in enumerate(universe) if selection>>i&1)
        if len({tuple(bool(t>>i&1) for t in ts) for i in range(4)})!=4:continue
        forest=list(trees(ts,15));families+=1
        for ws in product((1,2,3),repeat=4):
            for cs in ((1,)*len(ts),tuple(1+t%3 for t in ts)):
                d,_=solve(ts,ws,cs)
                vals=[cost(tr,ws,cs) for tr in forest]
                assert d(15)==min(vals)
                tree_checks+=len(vals);cases+=1
    print('separating test families:',families,'weighted/cost cases:',cases,'tree cost checks:',tree_checks)
    print('all exact assertions passed')


if __name__=='__main__':
    main()
