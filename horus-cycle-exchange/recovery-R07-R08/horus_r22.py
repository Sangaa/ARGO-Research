from horus_r21 import solve, pareto, oracle
from random import Random
from itertools import combinations
from time import perf_counter
from statistics import median

def experiment():
    rng=Random(22)
    for size in (3,6,9,18):
        times=[[],[]]; nodes=[0,0]; wins=0
        for t in range(12):
            n=18; N=[[j for j in range(n) if j//size==i//size and rng.random()<.35] for i in range(n)]
            w=[rng.randrange(1,15) for _ in N]; c=[rng.randrange(6) for _ in N]; b=[rng.randrange(4) for _ in N]; B=12
            e=[(i,j) for i,j in combinations(range(n),2) if i//size==j//size and rng.random()<.2]; args=N,w,c,b,B,e
            out={}; elapsed={}
            for k in ([0,1] if t%2 else [1,0]):
                start=perf_counter(); out[k]=[solve,pareto][k](*args); elapsed[k]=perf_counter()-start; times[k].append(elapsed[k]); nodes[k]+=out[k][2]
                v,s=out[k][:2]; R={j for i in s for j in N[i]}; assert v==sum(w[i] for i in s)-sum(c[j] for j in R) and sum(b[j] for j in R)<=B and not any(i in s and j in s for i,j in e)
            assert out[0][0]==out[1][0]; wins+=elapsed[1]<elapsed[0]
        print(size,'median_ms',*[round(median(x)*1000,3) for x in times],'nodes',nodes,'pareto_wins',wins,flush=True)
if __name__=='__main__':experiment()
