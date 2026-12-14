from horus_r21 import solve, pareto, oracle
from random import Random
from itertools import combinations
from statistics import median
from time import perf_counter_ns

def features(N,w,c,b,B,e):
    p=list(range(len(w)))
    def root(i):
        while p[i]!=i:i=p[i]
        return i
    def join(i,j):p[root(i)]=root(j)
    owners={}
    for i,row in enumerate(N):
        for j in row:
            if j in owners:join(i,owners[j])
            owners[j]=i
    for i,j in e:join(i,j)
    sizes={}
    for i in range(len(w)):r=root(i);sizes[r]=sizes.get(r,0)+1
    return max(sizes.values(),default=0),len(sizes)

def cases(seed):
    rng=Random(seed)
    for size in (3,6,9,18):
      for density in (.05,.35,.8):
       for B in (4,12,30):
        n=18; N=[[j for j in range(n) if j//size==i//size and rng.random()<.2] for i in range(n)]
        e=[(i,j) for i,j in combinations(range(n),2) if i//size==j//size and rng.random()<density]
        yield N,[rng.randrange(1,15) for _ in N],[rng.randrange(6) for _ in N],[rng.randrange(4) for _ in N],B,e

def measure(seed):
    rows=[]
    for k,a in enumerate(cases(seed)):
        f=features(*a); times=[[],[]]; out={}
        for rep in range(3):
            for j in ((0,1) if (k+rep)%2 else (1,0)):
                t=perf_counter_ns();out[j]=(solve,pareto)[j](*a);times[j].append(perf_counter_ns()-t)
        assert out[0][0]==out[1][0]
        N,w,c,b,B,e=a
        for v,s,*_ in out.values():
            R={j for i in s for j in N[i]};assert v==sum(w[i] for i in s)-sum(c[j] for j in R) and sum(b[j] for j in R)<=B and not any(i in s and j in s for i,j in e)
        rows.append((f,tuple(map(median,times)),a))
    return rows

def main():
    train=measure(230);test=measure(231)
    def cost(rows,t):return sum(v[int(f[0]<=t)] for f,v,a in rows)
    t=min(range(19),key=lambda t:cost(train,t));print('threshold',t,'train',len(train),'test',len(test))
    for name,rows in [('train',train),('holdout',test)]:
        print(name,'direct_ns',cost(rows,0),'pareto_ns',cost(rows,18),'selector_ns',cost(rows,t),'oracle_choice_ns',sum(min(v) for f,v,a in rows),'wins',sum(v[int(f[0]<=t)]==min(v) for f,v,a in rows))
    overhead=[]
    for f,v,a in test:
        start=perf_counter_ns();assert features(*a)==f;overhead.append(perf_counter_ns()-start)
    print('holdout_feature_ns',sum(overhead))
    for f,v,a in test[::9]:assert solve(*a)[0]==oracle(*a)
    print('exhaustive_checks',len(test[::9]))
if __name__=='__main__':main()
