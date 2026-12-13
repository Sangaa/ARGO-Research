"""Exact branch and bound using residual closure bounds; integer inputs."""
from horus_r13 import bound
import random

def optimize(N,w,c,b,B):
 best=0; witness=[]; nodes=pruned=0
 def visit(i,chosen,removed,gain,spent):
  nonlocal best,witness,nodes,pruned
  nodes+=1
  if gain>best: best,witness=gain,chosen[:]
  if i==len(w):return
  cc=[0 if j in removed else x for j,x in enumerate(c)]
  bb=[0 if j in removed else x for j,x in enumerate(b)]
  upper=min(bound(N[i:],w[i:],cc,bb,B-spent,p,1)[0] for p in (0,1,4,16))
  if gain+upper<best+1:pruned+=1;return
  new=set(N[i])-removed; cost=sum(b[j] for j in new)
  if spent+cost<=B:visit(i+1,chosen+[i],removed|new,gain+w[i]-sum(c[j] for j in new),spent+cost)
  visit(i+1,chosen,removed,gain,spent)
 visit(0,[],set(),0,0)
 return best,witness,nodes,pruned

def run():
 rng=random.Random(1414);nodes=pruned=full=0
 for k in range(300):
  n=rng.randrange(1,10);m=rng.randrange(1,7);N=[[j for j in range(m) if rng.random()<.5] for i in range(n)];w=[rng.randrange(-4,15) for i in N];c=[rng.randrange(8) for j in range(m)];b=[rng.randrange(5) for j in range(m)];B=rng.randrange(9)
  def evaluate(ids):
   r={j for i in ids for j in N[i]};return sum(w[i] for i in ids)-sum(c[j] for j in r),sum(b[j] for j in r)
  opt=max(g for mask in range(1<<n) for g,s in [evaluate([i for i in range(n) if mask>>i&1])] if s<=B)
  v,ids,a,z=optimize(N,w,c,b,B);assert v==opt and evaluate(ids)[0]==v and evaluate(ids)[1]<=B
  nodes+=a;pruned+=z;full+=(1<<(n+1))-1
 assert optimize([[0]],[10],[0],[2],1)[0]==0
 assert optimize([[0],[0]],[6,6],[5],[1],1)[0]==7
 print(f'PASS 300 exhaustive comparisons + 2 controls; visited={nodes}; bound-pruned={pruned}; full binary tree nodes={full}')
if __name__=='__main__':run()
