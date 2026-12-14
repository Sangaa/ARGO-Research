"""Paired ablation: identical DFS with optional R14 bounds."""
from horus_r14 import optimize
from random import Random
from time import perf_counter

def baseline(N,w,c,b,B):
 best=nodes=0
 def visit(i,removed,gain,spent):
  nonlocal best,nodes
  nodes+=1;best=max(best,gain)
  if i==len(w):return
  new=set(N[i])-removed;cost=sum(b[j] for j in new)
  if spent+cost<=B:visit(i+1,removed|new,gain+w[i]-sum(c[j] for j in new),spent+cost)
  visit(i+1,removed,gain,spent)
 visit(0,set(),0,0)
 return best,nodes

def run():
 rng=Random(1515)
 for n in (8,12,16):
  cases=[]
  for _ in range(20):
   m=8;N=[[j for j in range(m) if rng.random()<.3] for i in range(n)];cases.append((N,[rng.randrange(-4,15) for i in N],[rng.randrange(8) for j in range(m)],[rng.randrange(5) for j in range(m)],rng.randrange(4,13)))
  times=[0.,0.];counts=[0,0];wins=0
  for i,a in enumerate(cases):
   results={};elapsed={}
   for k in ([0,1] if i%2==0 else [1,0]):
    t=perf_counter();results[k]=(baseline if k==0 else optimize)(*a);elapsed[k]=perf_counter()-t;times[k]+=elapsed[k]
   assert results[0][0]==results[1][0]
   counts[0]+=results[0][1];counts[1]+=results[1][2];wins+=elapsed[1]<elapsed[0]
  print(n, 'cases=20', 'nodes baseline/R14=',counts,'seconds=',[round(t,6) for t in times], 'R14 faster cases=',wins,flush=True)
if __name__=='__main__':run()
