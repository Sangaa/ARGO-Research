from fractions import Fraction as F
from itertools import product


def miss(n,x,a,b,p):
    return (1-p)*a**x+p*b**(n-x)


def robust(n,x,a,b,l,u):
    return max(miss(n,x,a,b,l),miss(n,x,a,b,u))


def choose(n,a,b,l,u):
    # Convex sequence: first nonnegative forward difference, or right endpoint.
    lo,hi=0,n
    while lo<hi:
        mid=(lo+hi)//2
        if robust(n,mid+1,a,b,l,u)>=robust(n,mid,a,b,l,u):hi=mid
        else:lo=mid+1
    return lo


def main():
    vals=[F(0),F(1,4),F(1,2),F(3,4),F(1)]
    cases=comparisons=0
    for a,b in product(vals,repeat=2):
        for l in vals:
            for u in vals:
                if l>u:continue
                for n in range(13):
                    costs=[robust(n,x,a,b,l,u) for x in range(n+1)]
                    assert all(2*costs[i]<=costs[i-1]+costs[i+1] for i in range(1,n))
                    x=choose(n,a,b,l,u)
                    assert costs[x]==min(costs)
                    for y in range(n+1):
                        assert costs[x]<=costs[y]
                        comparisons+=1
                    cases+=1
    print('robust allocation cases:',cases,'exact comparisons:',comparisons)
    a,b=F(1,5),F(9,10)
    print('n | known tests (p=1%) | miss | known tests (p in [0,1]) | worst miss')
    for n in (5,10,20,50,100):
        x=choose(n,a,b,F(1,100),F(1,100));y=choose(n,a,b,F(0),F(1))
        print(n,x,format(float(miss(n,x,a,b,F(1,100))),'.9g'),y,format(float(robust(n,y,a,b,F(0),F(1))),'.9g'))
    # No positive lower sensitivity: zero is admissible, so unknown class cannot be excluded.
    for n in range(51):
        assert robust(n,choose(n,a,F(1),F(0),F(1,10)),a,F(1),F(0),F(1,10))>=F(1,10)
    print('zero-sensitivity floor checks: 51')
    # Finite-population blind transcript: at most m distinct examined inputs.
    # Uniform random defect location yields detection m/N for every fixed size-m subset.
    from itertools import combinations
    checks=0
    for N in range(1,10):
        for m in range(N+1):
            for subset in combinations(range(N),m):
                assert F(sum(i in subset for i in range(N)),N)==F(m,N)
                checks+=1
    print('single hidden witness subset checks:',checks)
    print('all exact assertions passed; displayed decimals are numerical proxies')


if __name__=='__main__':main()
