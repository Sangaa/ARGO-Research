from horus_r21 import solve,pareto,oracle
from horus_r23 import features
from random import Random
from itertools import combinations
from statistics import median
from time import perf_counter_ns

def run(a,mode):
 N,w,c,b,B,e=a
 if len(N)!=len(w) or len(c)!=len(b) or any(type(x)!=int for x in [*w,*c,*b,B]) or min([B,*c,*b])<0: raise ValueError('invalid model')
 if any(type(j)!=int or not 0<=j<len(c) for row in N for j in row): raise ValueError('invalid resource')
 if any(len(edge)!=2 or any(type(i)!=int or not 0<=i<len(w) for i in edge) or edge[0]==edge[1] for edge in e): raise ValueError('invalid edge')
 engine=(solve,pareto)[mode if mode<2 else int(features(*a)[0]<=9)]
 v,s,*_=engine(*a)
 if any(type(i)!=int or not 0<=i<len(w) for i in s): raise RuntimeError('invalid index')
 R={j for i in s for j in N[i]}
 if len(set(s))!=len(s) or any(i in s and j in s for i,j in e) or sum(b[j] for j in R)>B or v!=sum(w[i] for i in s)-sum(c[j] for j in R): raise RuntimeError('invalid witness')
 return v,s

def main():
 rng=Random(2501); order_rng=Random(2502)
 for n in (8,16,24):
  totals=[0]*3; wins=[0]*3; checks=0
  for k in range(36):
   size=(3,6,12,n)[k%4]; density=(.1,.5,.9)[(k//4)%3]
   N=[[j for j in range(n) if j//size==i//size and rng.random()<.25] for i in range(n)]
   a=N,[rng.randrange(-3,16) for _ in N],[rng.randrange(8) for _ in N],[rng.randrange(5) for _ in N],(3,12,30)[(k//12)%3],[(i,j) for i,j in combinations(range(n),2) if i//size==j//size and rng.random()<density]
   ts=[[],[],[]]; vals=[]
   for rep in range(7):
    order=list(range(3));order_rng.shuffle(order)
    for i in order:
     t=perf_counter_ns();v,s=run(a,i);ts[i].append(perf_counter_ns()-t);vals.append(v)
   assert len(set(vals))==1
   if n==8: assert vals[0]==oracle(*a);checks+=1
   m=list(map(median,ts));wins[min(range(3),key=lambda i:m[i])]+=1
   totals=[x+y for x,y in zip(totals,m)]
  print(n,'cases',36,'sum_median_ns',totals,'wins',wins,'oracle',checks)
if __name__=='__main__':main()
