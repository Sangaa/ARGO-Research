"""Unbudgeted maximum closure via min cut; certificate verified independently of search."""
import networkx as nx
from horus_r10 import validate

def graph(N,w,c):
 N=validate(N,w,c,0); g=nx.DiGraph(); s=-1;t=-2;g.add_nodes_from([s,t]); P=sum(max(0,x) for x in w); M=P+1
 for i,x in enumerate(w):
  g.add_edge(s,i,capacity=max(x,0));g.add_edge(i,t,capacity=max(-x,0))
  for j in N[i]:g.add_edge(i,len(w)+j,capacity=M)
 for j,x in enumerate(c):g.add_edge(len(w)+j,t,capacity=x)
 return g,P

def solve(N,w,c):
 g,P=graph(N,w,c); R=nx.algorithms.flow.edmonds_karp(g,-1,-2); reachable={-1}; stack=[-1]
 while stack:
  u=stack.pop()
  for v,a in R[u].items():
   if v not in reachable and a['flow']<a['capacity']:reachable.add(v);stack.append(v)
 ids=[i for i in range(len(w)) if i in reachable]; removed=sorted({j for i in ids for j in N[i]}); flow={(u,v):max(0,R[u][v]['flow']) if R.has_edge(u,v) else 0 for u,v in g.edges};return P-R.graph['flow_value'],ids,removed,flow

def verify(N,w,c,result):
 g,P=graph(N,w,c); value,ids,removed,f=result
 if any(type(i) is not int or not 0<=i<len(w) for i in ids) or len(set(ids))!=len(ids):return False
 expected={j for i in ids for j in N[i]}
 if sorted(expected)!=removed or value!=sum(w[i] for i in ids)-sum(c[j] for j in removed):return False
 if set(f)!=set(g.edges):return False
 balance=dict.fromkeys(g,0)
 for (u,v),x in f.items():
  if type(x) is not int or not 0<=x<=g[u][v]['capacity']:return False
  balance[u]-=x;balance[v]+=x
 return all(x==0 for u,x in balance.items() if u not in (-1,-2)) and balance[-2]==-balance[-1]==P-value

if __name__=='__main__':
 import random,itertools
 rng=random.Random(1212)
 for _ in range(1000):
  n=rng.randrange(1,10);m=rng.randrange(1,9);N=[[j for j in range(m) if rng.random()<.5] for i in range(n)];w=[rng.randrange(-8,20) for i in N];c=[rng.randrange(12) for j in range(m)]
  r=solve(N,w,c);best=max(sum(w[i] for i in ids)-sum(c[j] for j in {j for i in ids for j in N[i]}) for k in range(n+1) for ids in itertools.combinations(range(n),k));assert r[0]==best and verify(N,w,c,r)
 r=solve([[0]]*4,[3]*4,[5]);assert r[0]==7 and verify([[0]]*4,[3]*4,[5],r)
 assert not verify([[0]]*4,[3]*4,[5],(0,[],[],r[3]))
 print('PASS 1000 arbitrary graph comparisons; degree-3 sharing control; suboptimal witness rejected')
