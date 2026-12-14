"""Conflict-aware exact solver, integer nonnegative removal costs/resources."""
from itertools import combinations
from random import Random
from horus_r18 import oracle

def solve(N,w,c,b,B,edges):
    n=len(w)
    if len(N)!=n or len(c)!=len(b) or any(type(x)!=int for x in [*w,*c,*b,B]) or min([B,*c,*b])<0 or any(type(j)!=int or not 0<=j<len(c) for row in N for j in row): raise ValueError('invalid model')
    adj=[0]*n
    for i,j in edges:
        if type(i)!=int or type(j)!=int or not 0<=i<n or not 0<=j<n or i==j: raise ValueError('invalid edge')
        adj[i]|=1<<j;adj[j]|=1<<i
    N=list(map(set,N));order=sorted(range(n),key=lambda i:-w[i]);best=nodes=0; witness=[]
    def visit(k,r,g,s,ids,blocked):
        nonlocal best,nodes,witness
        nodes+=1
        if g>best:best=g;witness=ids[:]
        eligible=[i for i in order[k:] if not blocked>>i&1 and w[i]>0 and sum(b[j] for j in N[i]-r)<=B-s]
        if g+sum(w[i] for i in eligible)<=best:return
        i=eligible[0];k=order.index(i,k)+1;new=N[i]-r
        visit(k,r|new,g+w[i]-sum(c[j] for j in new),s+sum(b[j] for j in new),ids+[i],blocked|adj[i])
        visit(k,r,g,s,ids,blocked)
    visit(0,set(),0,0,[],0)
    return best,witness,nodes

def run():
    rng=Random(19);nodes=0
    for t in range(600):
        n=rng.randrange(1,11);m=5;N=[[j for j in range(m) if rng.random()<.4] for i in range(n)];w=[rng.randrange(-3,12) for i in N];c=[rng.randrange(6) for j in range(m)];b=[rng.randrange(4) for j in range(m)];B=rng.randrange(9);edges=[e for e in combinations(range(n),2) if rng.random()<[0,.2,.7,1][t%4]]
        v,ids,k=solve(N,w,c,b,B,edges);r={j for i in ids for j in N[i]};assert v==oracle(N,w,c,b,B,edges)==sum(w[i] for i in ids)-sum(c[j] for j in r);assert sum(b[j] for j in r)<=B and not any(i in ids and j in ids for i,j in edges);nodes+=k
    assert solve([[],[]],[5,6],[],[],0,[(0,1)])[0]==6
    assert solve([[0],[0]],[6,6],[5],[1],1,[])[0]==7
    for edge in [(0,0),(-1,0),(0,2),(True,0)]:
        try:solve([[],[]],[5,6],[],[],0,[edge])
        except ValueError:pass
        else:raise AssertionError(edge)
    print('PASS 600 oracle and witness comparisons; 2 targeted controls; 4 invalid edges rejected; nodes',nodes)
if __name__=='__main__':run()
