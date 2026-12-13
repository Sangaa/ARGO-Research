from horus_r21 import solve, pareto, oracle
from horus_r23 import features
from random import Random
from itertools import combinations
from statistics import median
from time import perf_counter_ns

def adaptive(N,w,c,b,B,e):
    if len(N)!=len(w) or len(c)!=len(b) or any(type(x)!=int for x in [*w,*c,*b,B]) or min([B,*c,*b])<0: raise ValueError('invalid model')
    if any(type(j)!=int or not 0<=j<len(c) for row in N for j in row): raise ValueError('invalid resource')
    if any(len(edge)!=2 or any(type(i)!=int or not 0<=i<len(w) for i in edge) or edge[0]==edge[1] for edge in e): raise ValueError('invalid edge')
    engine=pareto if features(N,w,c,b,B,e)[0]<=9 else solve
    v,s,*_=engine(N,w,c,b,B,e)
    R={j for i in s for j in N[i]}
    if len(set(s))!=len(s) or any(i in s and j in s for i,j in e) or sum(b[j] for j in R)>B or v!=sum(w[i] for i in s)-sum(c[j] for j in R): raise RuntimeError('invalid witness')
    return v,s

def main():
    rng=Random(2401)
    for n in (8,16,24):
        times=[[],[],[]]; wins=0; checks=0
        for k in range(24):
            size=(3,6,12,n)[k%4]; density=(.1,.5,.9)[k%3]
            N=[[j for j in range(n) if j//size==i//size and rng.random()<.25] for i in range(n)]
            a=N,[rng.randrange(-3,16) for _ in N],[rng.randrange(8) for _ in N],[rng.randrange(5) for _ in N],(3,12,30)[k%3],[(i,j) for i,j in combinations(range(n),2) if i//size==j//size and rng.random()<density]
            ts=[[],[],[]]; vals={}
            for rep in range(5):
                order=list(range(3));rng.shuffle(order)
                for i in order:
                    t=perf_counter_ns(); vals[i]=(solve,pareto,adaptive)[i](*a)[0];ts[i].append(perf_counter_ns()-t)
            assert len(set(vals.values()))==1
            if n==8: assert vals[2]==oracle(*a);checks+=1
            m=list(map(median,ts));wins+=m[2]<=min(m[:2]);
            for i in range(3):times[i].append(m[i])
        print(n,'cases',24,'sum_median_ns',list(map(sum,times)),'adaptive_fastest',wins,'exhaustive',checks)
    bad=[([[]],[1],[],[],0,[(0,0)]),([[0]],[1],[],[],0,[]),([[]],[1],[],[],-1,[]),([[]],[True],[],[],0,[])]
    for a in bad:
        try:adaptive(*a)
        except ValueError:continue
        raise AssertionError('accepted invalid model')
    print('invalid rejected',len(bad))
if __name__=='__main__':main()
