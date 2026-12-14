"""Exact budgeted optimizer for nonnegative removal costs, degree<=2 sharing graph.
Enumerate runs with binary-state DP on each path/cycle, charging each old item once.
An old item can have three owners only in a triangle; handle triangles by enumeration.
"""
import itertools, random
from horus_r07 import brute

def solve(N,w,c,k):
 if k<0 or any(x<0 for x in c): raise ValueError('invalid budget/cost')
 n=len(N); adj=[set() for _ in N]; owners={}
 for i,ns in enumerate(N):
  for x in ns: owners.setdefault(x,[]).append(i)
 for ids in owners.values():
  if len(ids)>3:return None
  for i,j in itertools.combinations(ids,2):adj[i].add(j);adj[j].add(i)
 if any(len(a)>2 for a in adj):return None
 total={0:0}; seen=set()
 def put(d,key,v):d[key]=max(d.get(key,float('-inf')),v)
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
    if len(u)<=k:put(local,len(u),sum(w[i] for i in ids)-sum(c[x] for x in u))
  else:
   for first in (0,1):
    dp={(0,0):0}
    for t,i in enumerate(order):
     nd={}
     for (used,last),v in dp.items():
      for b in ((first,) if t==0 else (0,1)):
       new=set(N[i]) if b else set()
       if t and last:new-=N[order[t-1]]
       if cyc and t==len(order)-1 and first:new-=N[order[0]]
       z=used+len(new)
       if z<=k:put(nd,(z,b),v+b*w[i]-sum(c[x] for x in new))
     dp=nd
    for (z,b),v in dp.items():put(local,z,v)
  nxt={}
  for a,v in total.items():
   for b,u in local.items():
    if a+b<=k:put(nxt,a+b,v+u)
  total=nxt
 return max(total.values())

if __name__=='__main__':
 assert solve([{0},{1}],[3,3],[1,1],2)==4
 rng=random.Random(802);count=0;reject=0
 for mask in range(4096):
  N=[{j for j in range(3) if mask>>(3*i+j)&1} for i in range(4)]
  for _ in range(5):
   w=[rng.randrange(-3,10) for i in N];c=[rng.randrange(10) for j in range(3)];k=rng.randrange(4);r=solve(N,w,c,k)
   if r is None:reject+=1;continue
   assert r==brute(N,w,c,k),(N,w,c,k,r);count+=1
 print('exhaustive topology comparisons',count,'rejected',reject)
 for _ in range(1000):
  n=rng.randrange(4,13);N=[{i} for i in range(n)]
  for i in range(n):
   if rng.random()<.8:N[i].add(n+i);N[(i+1)%n].add(n+i)
  w=[rng.randrange(-3,20) for i in N];c=[rng.randrange(10) for i in range(2*n)];k=rng.randrange(2*n+1)
  assert solve(N,w,c,k)==brute(N,w,c,k)
 print('larger path/cycle comparisons 1000 PASS')
