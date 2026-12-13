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


def oracle(N,w,c,b,B,edges):
    best=0
    for mask in range(1<<len(w)):
        S={i for i in range(len(w)) if mask>>i&1}
        if any(i in S and j in S for i,j in edges):continue
        R={j for i in S for j in N[i]}
        if sum(b[j] for j in R)<=B:best=max(best,sum(w[i] for i in S)-sum(c[j] for j in R))
    return best

from random import Random
from itertools import combinations
from time import perf_counter

def split(N,w,c,b,B,edges):
    n=len(w); parent=list(range(n))
    def root(i):
        while parent[i]!=i:i=parent[i]
        return i
    def join(i,j):parent[root(i)]=root(j)
    owners={}
    for i,row in enumerate(N):
        for j in row:
            if j in owners:join(i,owners[j])
            owners[j]=i
    for i,j in edges:join(i,j)
    groups={}
    for i in range(n):groups.setdefault(root(i),[]).append(i)
    dp={0:(0,[])};nodes=0
    for ids in groups.values():
        idx={i:k for k,i in enumerate(ids)}; es=[(idx[i],idx[j]) for i,j in edges if i in idx and j in idx]; opts={}
        for cap in range(B+1):
            v,s,k=solve([N[i] for i in ids],[w[i] for i in ids],c,b,cap,es);nodes+=k
            chosen=[ids[i] for i in s];r=sum(b[j] for j in {j for i in chosen for j in N[i]});opts[r]=max(opts.get(r,(-1,[])),(v,chosen))
        nxt={}
        for a,(v,s) in dp.items():
            for r,(u,t) in opts.items():
                if a+r<=B and v+u>nxt.get(a+r,(-1,[]))[0]:nxt[a+r]=(v+u,s+t)
        dp=nxt
    v,s=max(dp.values());return v,s,nodes,len(groups)

def run():
    rng=Random(20); totals=[0,0];times=[0.,0.]
    for t in range(400):
        n= rng.randrange(1,11);m=6;N=[[j for j in range(m) if rng.random()<.2 and (t%2 or j//2==i%3)] for i in range(n)];w=[rng.randrange(-3,12) for i in N];c=[rng.randrange(6) for _ in range(m)];b=[rng.randrange(4) for _ in range(m)];B=rng.randrange(8);e=[(i,j) for i,j in combinations(range(n),2) if rng.random()<.15 and (t%2 or i%3==j%3)]
        args=N,w,c,b,B,e
        a=perf_counter();v,s,k=solve(*args);times[0]+=perf_counter()-a
        a=perf_counter();u,z,l,g=split(*args);times[1]+=perf_counter()-a
        r={j for i in z for j in N[i]};assert u==v==oracle(*args)==sum(w[i] for i in z)-sum(c[j] for j in r);assert sum(b[j] for j in r)<=B and not any(i in z and j in z for i,j in e);totals[0]+=k;totals[1]+=l
    assert split([[0],[0]],[6,6],[5],[1],1,[])[0]==7
    assert split([[0],[1]],[6,7],[0,0],[1,1],1,[])[0]==7
    print('PASS 400 oracle/witness comparisons and 2 targeted controls');print('nodes monolithic/split',totals,'seconds',times)
if __name__=='__main__':run()
