"""Exact budgeted optimizer for nonnegative removal costs, degree<=2 sharing graph.
Enumerate runs with binary-state DP on each path/cycle, charging each old item once.
An old item can have three owners only in a triangle; handle triangles by enumeration.
"""
import itertools, random


def solve(N,w,c,k):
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
    if len(u)<=k:put(local,len(u),(sum(w[i] for i in ids)-sum(c[x] for x in u),sum(1<<i for i in ids)))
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
       z=used+len(new)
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
 from horus_r07 import brute
 rng=random.Random(909); accepted=rejected=0
 def check(N,w,c,k):
  global accepted,rejected
  r=solve(N,w,c,k)
  if r is None:rejected+=1;return
  v,ids,removed=r
  assert len(ids)==len(set(ids)) and all(0<=i<len(N) for i in ids)
  assert set(removed)==set().union(*(N[i] for i in ids))
  assert len(removed)<=k and v==sum(w[i] for i in ids)-sum(c[j] for j in removed)
  assert v==brute(N,w,c,k)
  accepted+=1
 for mask in range(4096):
  N=[{j for j in range(3) if mask>>(3*i+j)&1} for i in range(4)]
  for k in range(4):check(N,[rng.randrange(-5,10) for i in N],[rng.randrange(10) for j in range(3)],k)
 for _ in range(500):
  n=rng.randrange(4,13);N=[{i} for i in range(n)]
  for i in range(n):
   if rng.random()<.8:N[i].add(n+i);N[(i+1)%n].add(n+i)
  check(N,[rng.randrange(-5,20) for i in N],[rng.randrange(10) for i in range(2*n)],rng.randrange(2*n+1))
 assert solve([{0},{1}],[3,3],[1,1],2)==(4,[0,1],[0,1])
 for bad in (-1,1):
  try:solve([{bad}],[1],[1],1)
  except ValueError:pass
  else:raise AssertionError('invalid index accepted')
 print('PASS',accepted,'witness comparisons;',rejected,'ineligible; invalid-index controls PASS')
