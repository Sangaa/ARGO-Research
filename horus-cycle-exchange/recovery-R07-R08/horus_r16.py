"""Cheap exact bound: ignore future shared costs, but exclude individually infeasible choices."""
from random import Random
from time import perf_counter
from horus_r15 import baseline

def solve(N,w,c,b,B):
    if len(N)!=len(w) or len(c)!=len(b) or any(type(x)!=int for x in [*w,*c,*b,B]) or min([B,*c,*b])<0 or any(type(j)!=int or not 0<=j<len(c) for row in N for j in row): raise ValueError('invalid model')
    order=sorted(range(len(w)),key=lambda i:-w[i]); sets=[set(N[i]) for i in order]; best=nodes=pruned=0; witness=[]
    def visit(k,r,g,s,ids):
        nonlocal best,nodes,pruned,witness
        nodes+=1
        if g>best:best=g;witness=ids[:]
        if k==len(order):return
        upper=g+sum(max(0,w[order[t]]) for t in range(k,len(order)) if sum(b[j] for j in sets[t]-r)<=B-s)
        if upper<=best:pruned+=1;return
        i=order[k];new=sets[k]-r;cost=sum(b[j] for j in new)
        if w[i]>0 and s+cost<=B:visit(k+1,r|new,g+w[i]-sum(c[j] for j in new),s+cost,ids+[i])
        visit(k+1,r,g,s,ids)
    visit(0,set(),0,0,[])
    return best,witness,nodes,pruned

def run():
    rng=Random(1515)
    for n in (8,12,16):
        times=[0.,0.];counts=[0,0];wins=0;prunes=0
        for k in range(20):
            m=8;N=[[j for j in range(m) if rng.random()<.3] for i in range(n)];w=[rng.randrange(-4,15) for i in N];c=[rng.randrange(8) for j in range(m)];b=[rng.randrange(5) for j in range(m)];B=rng.randrange(4,13);a=(N,w,c,b,B)
            res={};dt={}
            for i in ([0,1] if k%2==0 else [1,0]):
                t=perf_counter();res[i]=(baseline,solve)[i](*a);dt[i]=perf_counter()-t;times[i]+=dt[i]
            v,ids,nodes,p=res[1];r={j for i in ids for j in N[i]};assert v==res[0][0]==sum(w[i] for i in ids)-sum(c[j] for j in r) and sum(b[j] for j in r)<=B
            counts[0]+=res[0][1];counts[1]+=nodes;prunes+=p;wins+=dt[1]<dt[0]
        print(n,counts,times,'wins',wins,'prunes',prunes)
    assert solve([[0],[0]],[6,6],[5],[1],1)[0]==7
    assert solve([[0]],[10],[0],[2],1)[0]==0
    print('PASS 60 paired comparisons and 2 controls')
if __name__=='__main__':run()
