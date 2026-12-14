"""Integer Lagrangian certificates for budgeted closure, using R12."""
from horus_r12 import solve,verify
from fractions import Fraction
import random

def bound(N,w,c,b,B,p,q):
 assert p>=0 and q>0
 ww=[q*x for x in w];cc=[q*x+p*y for x,y in zip(c,b)]
 r=solve(N,ww,cc)
 assert verify(N,ww,cc,r)
 return Fraction(r[0]+p*B,q),r

def run():
 rng=random.Random(1313); exact=0; gaps=[]
 for _ in range(500):
  n=rng.randrange(1,9);m=rng.randrange(1,7);N=[[j for j in range(m) if rng.random()<.4] for i in range(n)];w=[rng.randrange(-3,15) for i in N];c=[rng.randrange(8) for j in range(m)];b=[rng.randrange(5) for j in range(m)];B=rng.randrange(8)
  opt=0
  for mask in range(1<<n):
   ids=[i for i in range(n) if mask>>i&1];rem={j for i in ids for j in N[i]}
   if sum(b[j] for j in rem)<=B:opt=max(opt,sum(w[i] for i in ids)-sum(c[j] for j in rem))
  upper=min(bound(N,w,c,b,B,p,2)[0] for p in range(25));assert upper>=opt
  gap=upper.numerator//upper.denominator-opt;exact+=gap==0;gaps.append(gap)
 print('500 comparisons; 12500 flow certificates; exact integer upper bounds:',exact,'max integer gap:',max(gaps))
 # One item costs two units, budget one: fractional relaxation gap.
 assert bound([[0]],[10],[0],[2],1,5,1)[0]==5
 print('strict gap control: optimum 0, best Lagrangian bound 5')
if __name__=='__main__':run()
