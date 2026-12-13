from itertools import product
from fractions import Fraction as F


def value(w,d,groups):
    return F(sum(max(0,sum(w[i]*d[i] for i in g)) for g in groups),sum(w))


def main():
    partitions=[((0,1,2,3),),((0,1),(2,3)),((0,2),(1,3)),((0,),(1,),(2,),(3,))]
    cases=zero_checks=synergy=0
    for w in product((1,2),repeat=4):
        for d in product(range(-2,3),repeat=4):
            v=[value(w,d,g) for g in partitions]
            assert v[0]<=min(v[1:3])<=max(v[1:3])<=v[3]
            for g,a in zip(partitions,v):
                sums=[sum(w[i]*d[i] for i in b) for b in g]
                assert (a==v[0])==(min(sums)>=0 or max(sums)<=0)
                zero_checks+=1
            synergy+=int(v[0]==v[1]==v[2]<v[3]);cases+=1
    print('weighted utility cases:',cases,'zero-value checks:',zero_checks,'zero-single-positive-joint:',synergy)
    checks=0
    for k in range(2,9):
        n=1<<k; w=[1]*n; d=[1 if i.bit_count()%2 else -1 for i in range(n)]
        for mask in range(n):
            bins={}
            for i in range(n):bins.setdefault(i&mask,[]).append(i)
            assert value(w,d,bins.values())==(F(1,2) if mask==n-1 else 0)
            checks+=1
        c=F(1,2*k+1)
        assert F(1,2)-k*c>0 and -c<0
        print('parity bits:',k,'cost per bit:',c,'net joint value:',F(1,2)-k*c)
    print('parity subset checks:',checks)
    # Exact two-bit example: either bit alone cannot improve success probability.
    assert F(1)-2*F(1,5)==F(3,5)>F(1,2)>F(1,2)-F(1,5)
    print('two-bit success net: stop 1/2; one 3/10; both 3/5')
    print('all exact assertions passed')


if __name__=='__main__':main()
