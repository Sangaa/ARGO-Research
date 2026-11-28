from fractions import Fraction as F
from itertools import product


def parity(x):
    return x.bit_count() % 2


def spectrum(cells, N):
    return [[sum(1-2*parity(a&x) for x in C) for a in range(N)] for C in cells]


def stats(cells, N):
    W=spectrum(cells,N)
    assert all(sum(v*v for v in row)==N*len(C) for row,C in zip(W,cells))
    biases=[F(sum(abs(row[a]) for row in W),N) for a in range(1,N)]
    mean=sum(biases)/len(biases)
    assert mean**2<=F(len(cells)-1,N-1)
    return F(1,2)+mean/2, biases.count(1)


def partitions(n):
    def rec(i,cells):
        if i==n:
            yield tuple(tuple(c) for c in cells);return
        for c in cells:
            c.append(i);yield from rec(i+1,cells);c.pop()
        cells.append([i]);yield from rec(i+1,cells);cells.pop()
    yield from rec(0,[])


def main():
    checks=0; best={}
    for n in (1,2,3):
        N=1<<n
        for cells in partitions(N):
            v,exact=stats(cells,N)
            assert exact<=len(cells)-1
            key=(n,len(cells));best[key]=max(best.get(key,F(0)),v)
            checks+=1
    print('all partitions checked:',checks)
    print('best one-bit summary n=3:',best[3,2])
    witness=next(c for c in partitions(8) if len(c)==2 and stats(c,8)[0]==best[3,2])
    print("optimal witness:",witness,stats(witness,8))
    assert best[3,2]==F(37,56)
    linear=0
    for n in range(1,5):
        N=1<<n
        for k in range(4):
            for rows in product(range(N),repeat=k):
                cells={}
                for x in range(N):cells.setdefault(tuple(parity(a&x) for a in rows),[]).append(x)
                v,exact=stats(list(cells.values()),N)
                assert exact==len(cells)-1
                assert v==F(1,2)+F(len(cells)-1,2*(N-1))
                linear+=1
    print('linear maps checked:',linear)
    N=8
    majority=[[x for x in range(N) if x.bit_count()<2],[x for x in range(N) if x.bit_count()>=2]]
    coordinate=[[x for x in range(N) if x&1==b] for b in (0,1)]
    print('coordinate summary:',stats(coordinate,N))
    print('majority summary:',stats(majority,N))
    assert stats(coordinate,N)==(F(4,7),1)
    assert stats(majority,N)==(F(9,14),0)
    print('all exact assertions passed')


if __name__=='__main__':main()
