from itertools import combinations
from math import comb


def subsets(n, lo=0):
    for r in range(lo,n+1):
        for inds in combinations(range(n),r):
            yield sum(1<<i for i in inds)


def base(x):
    return 3+sum((i+1) for i in range(x.bit_length()) if x>>i&1)


def residual(x,S,c):
    return c if x&S==S else 0


def recover(n,query):
    full=(1<<n)-1
    c=query(full)
    assert c!=0
    S=sum(1<<i for i in range(n) if query(full^(1<<i))!=c)
    return S,c


def main():
    cases=calibration=holdout=0
    for n in range(2,10):
        full=(1<<n)-1
        for S in subsets(n,2):
            for c in (-3,-1,1,3):
                query=lambda x:base(x)+residual(x,S,c)-base(x)
                assert all(query(x)==0 for x in [0]+[1<<i for i in range(n)])
                calibration+=n+1
                assert recover(n,query)==(S,c)
                training={full}|{full^(1<<i) for i in range(n)}|{0}|{1<<i for i in range(n)}
                for x in subsets(n):
                    if x not in training:
                        assert residual(x,*recover(n,query))==query(x)
                        holdout+=1
                assert all(query(x)==0 for x in subsets(n) if x.bit_count()<S.bit_count())
                assert query(S)==c
                cases+=1
    print('single interaction cases:',cases,'anchor checks:',calibration,'unused input checks:',holdout)
    # Same discovery transcript for two distinct positive pair-interaction laws.
    def a(x):return residual(x,3,1)+residual(x,12,1)
    def b(x):return residual(x,5,1)+residual(x,10,1)
    train={0,1,2,4,8,15,14,13,11,7}
    assert all(a(x)==b(x) for x in train)
    diffs=[x for x in subsets(4) if a(x)!=b(x)]
    assert set(diffs)=={3,5,10,12} and not set(diffs)&train
    print('two-mechanism counterexample: equal discovery inputs',len(train),'distinguishing inputs',len(diffs))
    # Each mixed difference recovers a pair coefficient for quadratic laws.
    pair_checks=0
    for n in range(2,9):
        for A,B in combinations(list(subsets(n,2)),2):
            if A.bit_count()!=2 or B.bit_count()!=2:continue
            def f(x):return base(x)+residual(x,A,2)-residual(x,B,3)
            for i,j in combinations(range(n),2):
                mask=(1<<i)|(1<<j)
                assert f(mask)-f(1<<i)-f(1<<j)+f(0)==(2 if mask==A else -3 if mask==B else 0)
                pair_checks+=1
    print('quadratic mixed-difference checks:',pair_checks)
    print('all exact assertions passed')


if __name__=='__main__':
    main()
