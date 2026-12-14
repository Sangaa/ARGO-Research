"""Exact budgeted optimizer for nonnegative removal costs, degree<=2 sharing graph.
Enumerate runs with binary-state DP on each path/cycle, charging each old item once.
An old item can have three owners only in a triangle; handle triangles by enumeration.
"""
import itertools, random


def solve(N,w,c,k,budget_cost):
 from horus_r10 import validate
 N=validate(N,w,c,k)
 if len(budget_cost)!=len(c) or any(type(x) is not int or x<0 for x in budget_cost):raise ValueError("budget costs")
 if type(k) is not int or len(N)!=len(w) or any(type(x) is not int or not 0<=x<len(c) for ns in N for x in ns): raise ValueError("invalid input")
 N=[set(ns) for ns in N]
 if k<0 or any(x<0 for x in c): raise ValueError('invalid budget/cost')
 n=len(N); adj=[set() for _ in N]; owners={}
 for i,ns in enumerate(N):
  for x in ns: owners.setdefault(x,[]).append(i)
 for ids in owners.values():
  if len(ids)>3:return None
  for i,j in itertools.combinations(ids,2):adj[i].add(j);adj[j].add(i)
 if any(len(a)>2 for a in adj):return None
 total={0:(0,0)}; seen=set()
 def put(d,key,v):d[key]=max(d.get(key,(float('-inf'),0)),v)
 for s in range(n):
  if s in seen:continue
  comp={s}; stack=[s]
  while stack:
   for j in adj[stack.pop()]-comp:comp.add(j);stack.append(j)
  seen|=comp; ends=[i for i in comp if len(adj[i])<2]; cyc=not ends; order=[];cur=min(ends or comp);prev=-1
  while cur not in order:
   order.append(cur); nxt=adj[cur]-{prev}
   if not nxt:break
   prev,cur=cur,min(nxt)
  local={}
  if len(order)<=3:
   for bits in itertools.product((0,1),repeat=len(order)):
    ids=[i for i,b in zip(order,bits) if b];u=set().union(*(N[i] for i in ids))
    if sum(budget_cost[x] for x in u)<=k:put(local,sum(budget_cost[x] for x in u),(sum(w[i] for i in ids)-sum(c[x] for x in u),sum(1<<i for i in ids)))
  else:
   for first in (0,1):
    dp={(0,0):(0,0)}
    for t,i in enumerate(order):
     nd={}
     for (used,last),v in dp.items():
      for b in ((first,) if t==0 else (0,1)):
       new=set(N[i]) if b else set()
       if t and last:new-=N[order[t-1]]
       if cyc and t==len(order)-1 and first:new-=N[order[0]]
       z=used+sum(budget_cost[x] for x in new)
       if z<=k:put(nd,(z,b),(v[0]+b*w[i]-sum(c[x] for x in new),v[1]|(b<<i)))
     dp=nd
    for (z,b),v in dp.items():put(local,z,v)
  nxt={}
  for a,v in total.items():
   for b,u in local.items():
    if a+b<=k:put(nxt,a+b,(v[0]+u[0],v[1]|u[1]))
  total=nxt
 value,mask=max(total.values())
 ids=[i for i in range(n) if mask>>i&1]
 removed=set().union(*(N[i] for i in ids))
 return value,ids,sorted(removed)



if __name__=='__main__':
 rng=random.Random(1111); count=0
 for _ in range(1500):
  n=rng.randrange(1,11); N=[{i} for i in range(n)]
  for i in range(n):
   if rng.random()<.7:N[i].add(n+i);N[(i+1)%n].add(n+i)
  w=[rng.randrange(-5,20) for i in N];c=[rng.randrange(10) for i in range(2*n)];b=[rng.randrange(6) for i in c];k=rng.randrange(20)
  r=solve(N,w,c,k,b);best=0
  for mask in range(1<<n):
   ids=[i for i in range(n) if mask>>i&1];u=set().union(*(N[i] for i in ids))
   if sum(b[j] for j in u)<=k:best=max(best,sum(w[i] for i in ids)-sum(c[j] for j in u))
  v,ids,u=r;assert v==best and sum(b[j] for j in u)<=k and set(u)==set().union(*(N[i] for i in ids)) and v==sum(w[i] for i in ids)-sum(c[j] for j in u);count+=1
 assert solve([[0],[1]],[10,6],[1,1],1,[2,1])==(5,[1],[1])
 assert solve([[0],[1]],[10,6],[1,1],0,[0,1])==(9,[0],[0])
 assert solve([[0]]*4,[1]*4,[0],1,[1]) is None
 print('PASS',count,'weighted-budget oracle comparisons; 3 targeted controls')
