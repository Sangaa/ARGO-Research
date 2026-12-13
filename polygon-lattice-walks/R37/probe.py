from fractions import Fraction as F
from itertools import product


def allocations(n,k):
    if k==1:
        yield (n,)
    else:
        for a in range(n+1):
            for rest in allocations(n-a,k-1):
                yield (a,*rest)


def miss(p,s,a):
    return sum(pi*(1-si)**ai for pi,si,ai in zip(p,s,a))


def main():
    comparisons=cases=0
    for weights in product((1,2,3),repeat=3):
        p=[F(x,sum(weights)) for x in weights]
        for s in product((F(1,4),F(1,2),F(1)),repeat=3):
            a=[0]*3
            for n in range(9):
                g=miss(p,s,a)
                for b in allocations(n,3):
                    assert g<=miss(p,s,b)
                    comparisons+=1
                cases+=1
                i=max(range(3),key=lambda i:p[i]*s[i]*(1-s[i])**a[i]);a[i]+=1
    print('weighted prefix cases:',cases,'exact allocation comparisons:',comparisons)
    windows=0
    for k in range(2,9):
        for n in range(1,33):
            q,r=divmod(n,k)
            for start in range(k):
                a=[sum((start+j)%k==i for j in range(n)) for i in range(k)]
                assert sorted(a)==[q]*(k-r)+[q+1]*r
                for s in (F(1,4),F(1,2),F(1)):
                    assert miss([F(1,k)]*k,[s]*k,a)==(1-s)**q*(1-F(r,k)*s)
                    windows+=1
    print('cyclic window checks:',windows)
    print('n | repeated A | falsely independent marginal | alternating (miss probabilities)')
    for n in (1,2,4,10,20):
        p=[F(1,2)]*2;s=[F(4,5)]*2
        print(n,miss(p,s,[n,0]),F(3,5)**n,miss(p,s,[(n+1)//2,n//2]))
    # General bound: unobservable mass remains even after infinite repetitions.
    assert miss([F(1,2)]*2,[F(4,5),F(0)],[100,100])>=F(1,2)
    print('all assertions passed')


if __name__=='__main__':
    main()
