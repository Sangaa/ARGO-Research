from random import Random
from itertools import combinations
from time import perf_counter

def pareto(N,w,c,b,B,edges):
    n=len(w); N=list(map(set,N)); adj=[set() for _ in w]; owners={}
    for i,j in edges: adj[i].add(j);adj[j].add(i)
    links=[set(a) for a in adj]
    for i,row in enumerate(N):
        for j in row:
            if j in owners:
                k=owners[j];links[i].add(k);links[k].add(i)
            owners[j]=i
    remaining=set(range(n)); groups=[]
    while remaining:
        stack=[min(remaining)]; group=set()
        while stack:
            i=stack.pop()
            if i in group:continue
            group.add(i);stack.extend(links[i]-group)
        remaining-=group;groups.append(sorted(group))
    def prune(d):
        out={};best=-1
        for r,(v,s) in sorted(d.items()):
            if v>best:out[r]=(v,s);best=v
        return out
    dp={0:(0,())};nodes=0
    for group in groups:
        opts={0:(0,())}
        def visit(k,R,r,v,S,blocked):
            nonlocal nodes
            nodes+=1
            if k==len(group):
                if v>opts.get(r,(-1,()))[0]:opts[r]=(v,S)
                return
            i=group[k];visit(k+1,R,r,v,S,blocked)
            if i not in blocked and w[i]>0:
                new=N[i]-R;rr=r+sum(b[j] for j in new)
                if rr<=B:visit(k+1,R|new,rr,v+w[i]-sum(c[j] for j in new),S+(i,),blocked|adj[i])
        visit(0,set(),0,0,(),set());opts=prune(opts);nxt={}
        for a,(v,s) in dp.items():
            for r,(u,t) in opts.items():
                if a+r<=B and v+u>nxt.get(a+r,(-1,()))[0]:nxt[a+r]=(v+u,s+t)
        dp=prune(nxt)
    v,s=max(dp.values());return v,s,nodes,len(groups)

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


def experiment():
    rng=Random(21)
    for n,count,check in [(10,300,True),(30,30,False)]:
        times=[0.,0.,0.];nodes=[0,0,0]
        for t in range(count):
            m=n; N=[[j for j in range(m) if j//3==i//3 and rng.random()<.5] for i in range(n)];w=[rng.randrange(-3,12) for i in N];c=[rng.randrange(6) for _ in range(m)];b=[rng.randrange(4) for _ in range(m)];B=rng.randrange(5,15);e=[(i,j) for i,j in combinations(range(n),2) if i//3==j//3 and rng.random()<.3];args=N,w,c,b,B,e
            results={}
            for k in ([0,1,2] if t%2 else [2,1,0]):
                start=perf_counter();res=[solve,split,pareto][k](*args);times[k]+=perf_counter()-start;nodes[k]+=res[2];results[k]=res
                v,s=res[:2];R={j for i in s for j in N[i]};assert len(s)==len(set(s)) and v==sum(w[i] for i in s)-sum(c[j] for j in R) and sum(b[j] for j in R)<=B and not any(i in s and j in s for i,j in e)
            assert len({r[0] for r in results.values()})==1
            if check:assert results[2][0]==oracle(*args)
        print(n,count,'seconds',times,'nodes',nodes,flush=True)
    assert pareto([[0],[0]],[6,6],[5],[1],1,[])[0]==7
    assert pareto([[0],[1]],[6,7],[0,0],[1,1],1,[])[0]==7
    print('PASS two targeted controls')
if __name__=='__main__':experiment()
