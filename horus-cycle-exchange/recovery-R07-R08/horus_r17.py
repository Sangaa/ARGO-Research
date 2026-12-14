from random import Random
from time import perf_counter
from itertools import product
from horus_r15 import baseline

def solve(N,w,c,b,B,sort,positive,bound):
    order=sorted(range(len(w)),key=lambda i:-w[i]) if sort else list(range(len(w)))
    sets=list(map(set,N)); best=nodes=0
    def visit(k,r,g,s):
        nonlocal best,nodes
        nodes+=1;best=max(best,g)
        if k==len(order):return
        if bound and g+sum(max(0,w[i]) for i in order[k:] if sum(b[j] for j in sets[i]-r)<=B-s)<=best:return
        i=order[k];new=sets[i]-r;cost=sum(b[j] for j in new)
        if (not positive or w[i]>0) and s+cost<=B:visit(k+1,r|new,g+w[i]-sum(c[j] for j in new),s+cost)
        visit(k+1,r,g,s)
    visit(0,set(),0,0);return best,nodes

def run():
    rng=Random(1717); modes=list(product((False,True),repeat=3)); totals={m:[0,0.] for m in modes}
    for k in range(120):
        n=(8,12,16)[k%3];m=8;N=[[j for j in range(m) if rng.random()<.3] for i in range(n)];w=[rng.randrange(-4,15) for i in N];c=[rng.randrange(8) for j in range(m)];b=[rng.randrange(5) for j in range(m)];B=rng.randrange(4,13);a=N,w,c,b,B
        ref=baseline(*a)[0]; seq=modes[:];rng.shuffle(seq)
        for mode in seq:
            t=perf_counter();v,nodes=solve(*a,*mode);elapsed=perf_counter()-t;assert v==ref;totals[mode][0]+=nodes;totals[mode][1]+=elapsed
    for mode,(nodes,t) in totals.items():print(''.join(str(int(x)) for x in mode),nodes,round(t,6))
    print('PASS 960 comparisons; flags: sort, positive, bound; seed 1717')
if __name__=='__main__':run()
