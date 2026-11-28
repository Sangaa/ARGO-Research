from fractions import Fraction as F
from itertools import product
from collections import defaultdict

N = 8

def cells(mask):
    return [[x for x in range(N) if bool(mask >> x & 1) == b] for b in (True, False)]

def distribution(C):
    d = defaultdict(F)
    for cell in C:
        for a in range(1, N):
            z = sum((a & x).bit_count() % 2 for x in cell)
            d[F(min(z, len(cell)-z),len(cell))] += F(len(cell),N*(N-1))
    assert sum(d.values()) == 1
    return d

def loss(d, c, r=F(1)):
    return sum(w*min(e,c+(1-r)*e) for e,w in d.items())

def direct(cell,a,c,r):
    z = sum((a&x).bit_count()%2 for x in cell)
    e0,e1=F(z,len(cell)),F(len(cell)-z,len(cell))
    return min(e0,e1,c+(1-r)*e0,c+(1-r)*e1)

def main():
    ds=[distribution(cells(m)) for m in range(1,255,2)]
    coord=distribution(cells(85))
    majority=distribution(cells(23))
    nonlinear=distribution(cells(31))
    candidates=[coord,majority,nonlinear]
    assert [loss(d,F(1)) for d in candidates]==[F(3,7),F(5,14),F(19,56)]
    assert [loss(d,F(1,10)) for d in candidates]==[F(3,35),F(1,10),F(53,560)]
    # Exact envelope: all functions piecewise affine in c for r=1.
    # The proposed envelope switches at 1/3 and 11/24.
    points=sorted({F(0),F(1),F(1,3),F(11,24)}|{e for d in ds for e in d})
    comparisons=0
    for c in points:
        expected=loss(coord,c) if c<=F(1,3) else loss(majority,c) if c<=F(11,24) else loss(nonlinear,c)
        assert expected==min(loss(d,c) for d in candidates)
        for d in ds:
            assert expected<=loss(d,c)
            comparisons+=1
    print('two-cell partitions:',len(ds),'envelope breakpoints:',len(points),'exact comparisons:',comparisons)
    # At each cell/query, enumerate two direct guesses and two retrieval/fallback guesses.
    local=0
    for m in range(1,255,2):
        for C,a in product(cells(m),range(1,N)):
            z=sum((a&x).bit_count()%2 for x in C)
            e=F(min(z,len(C)-z),len(C))
            for r,c in product((F(0),F(1,4),F(1,2),F(1)),(F(0),F(1,20),F(1,10),F(1,4),F(1,2),F(1))):
                assert direct(C,a,c,r)==min(e,c+(1-r)*e)
                assert (c+(1-r)*e<e)==(c<r*e)
                local+=1
    print('local action comparisons:',local)
    print('cost | coordinate | majority | nonlinear | global optimum')
    for c in (F(1,10),F(1,3),F(2,5),F(11,24),F(1,2)):
        print(c,*(loss(d,c) for d in candidates),min(loss(d,c) for d in ds))
    print('all exact assertions passed')

if __name__=='__main__':
    main()
