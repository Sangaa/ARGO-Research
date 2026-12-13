from itertools import combinations
from math import comb
from fractions import Fraction as F
from functools import lru_cache


def subset_masks(m,k):
    for ix in combinations(range(m),k):
        yield sum(1<<i for i in ix)


def cert(m,H,h):
    return next(k for k in range(m+1) if any(all((v^h)&q for v in H if v!=h) for q in subset_masks(m,k)))


def classify(m,H):
    @lru_cache(None)
    def depth(q,a):
        compatible=[v for v in range(1<<m) if v&q==a]
        if all(v in H for v in compatible) or all(v not in H for v in compatible):return 0
        return 1+min(max(depth(q|b,a),depth(q|b,a|b)) for b in (1<<i for i in range(m)) if not q&b)
    return depth(0,0)


def main():
    parity=0
    for m in range(1,9):
        H={v for v in range(1<<m) if v.bit_count()%2==0}
        assert classify(m,H)==m
        for q in range((1<<m)-1):
            b=next(1<<i for i in range(m) if not q>>i&1)
            assert (b&q)==0 and b not in H and 0 in H
            parity+=1
        if m>=2:assert cert(m,H,0)==m-1
    print('parity partial-transcript checks:',parity)
    # One candidate, arbitrary alternatives at Hamming distance >=d.
    certs=checks=0
    for m in range(1,11):
        for d in range(1,m+1):
            U=[v for v in range(1<<m) if v.bit_count()>=d]
            for q in range(1<<m):
                witness=(1<<m)-1^q
                assert (witness.bit_count()>=d)==any(v&q==0 for v in U)
                assert (not any(v&q==0 for v in U))==(q.bit_count()>=m-d+1)
                checks+=1
            certs+=1
    print('distance certificate cases:',certs,'exact subset checks:',checks)
    # Random audit of a frozen candidate; worst discrepancy count d.
    audits=0
    for m in range(1,9):
        for d in range(1,m+1):
            for k in range(m+1):
                bad=(1<<d)-1
                found=sum(not(q&bad) for q in subset_masks(m,k))
                p=F(comb(m-d,k),comb(m,k)) if k<=m-d else F(0)
                assert F(found,comb(m,k))==p
                audits+=1
    print('random-audit probability checks:',audits)
    print('m=100, min differences, audit size for miss <= 1/20')
    for d in (1,2,5,10,20):
        k=next(k for k in range(101) if (F(comb(100-d,k),comb(100,k)) if k<=100-d else F(0))<=F(1,20))
        print(d,k)
    print('all exact assertions passed')


if __name__=='__main__':main()
