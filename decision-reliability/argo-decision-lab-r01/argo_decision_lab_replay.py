"""SESSION-DERIVED / NON-CANONICAL / REQUIRES VALIDATION.
Source: argo_decision_lab_v3.py SHA256 c0145ef1925a0e8d84a5e754b06eed25d0a441896671f7628a14b292f7880047; prior handoff #931 comment 7644740847.
Same-author alternative oracle, not independent peer review. Synthetic copy-mixture only.
NEXT: peer replay and governed full deposit, no expansion.
"""
import itertools, hashlib
from pathlib import Path
from fractions import Fraction as F
import argo_decision_lab_v3 as m
assert hashlib.sha256(Path(m.__file__).read_bytes()).hexdigest()=='c0145ef1925a0e8d84a5e754b06eed25d0a441896671f7628a14b292f7880047'
opts=[0,1]+list(itertools.product(range(2),repeat=2)); n=0
for p,q,r,c in itertools.product([F(i,4) for i in range(5)],[F(i,8) for i in range(4,9)],[F(i,4) for i in range(5)],[F(0),F(1,20),F(1,2)]):
 def evaluate(tree):
  loss=c
  for y,x,z in itertools.product(range(2),repeat=3):
   w=(p if y else 1-p)*(q if x==y else 1-q)*(r*(z==x)+(1-r)*(q if z==y else 1-q))
   a=tree[x]; extra=isinstance(a,tuple); decision=a[z] if extra else a
   loss+=w*(c*extra+(10 if y else 3)*(decision!=y))
  return loss
 best=min([10*p,3*(1-p)]+[evaluate(t) for t in itertools.product(opts,repeat=2)])
 assert best==m.dependent(p,q,r,c)[1],(p,q,r,c,best)
 n+=1
print('PASS',n,'parameter sets;',n*36,'trees')
# Robust copy-mixture extension: worst endpoint is sufficient for a single policy.
# Discordant signals have equal likelihood under both states; their optimal
# action is the prior-optimal action. Copying shifts mass from discordance to
# concordance. A policy optimal at the upper endpoint can choose prior action
# on discordance; its loss slope is nonnegative (or zero for constant actions).
# All policy losses are affine in rho, so endpoint enumeration is exact.
n=0
for p,q,c in itertools.product([F(i,10) for i in range(11)],[F(i,10) for i in range(5,11)],[F(0),F(1,20),F(1,2)]):
 def loss(t,r):
  return c+sum((p if y else 1-p)*m.joint(y,x,z,q,r)*(c*isinstance(t[x],tuple)+(10 if y else 3)*((t[x][z] if isinstance(t[x],tuple) else t[x])!=y)) for y,x,z in itertools.product(range(2),repeat=3))
 vals=[[loss(t,F(i,4)) for i in range(5)] for t in itertools.product(opts,repeat=2)]+[[10*p]*5,[3*(1-p)]*5]
 for l,h in itertools.combinations_with_replacement(range(5),2):
  assert min(max(v[l],v[h]) for v in vals)==m.dependent(p,q,F(h,4),c)[1]
  n+=1
print('PASS',n,'robust intervals')
# Unequal accuracy extension, same-author proof: conditional on x, discordant
# mass is (1-rho) times its independent mass. Choose its Bayes action even
# at rho=1 (zero mass). Relative to always using the concordant action,
# this can only reduce loss on discordant mass. Thus each continued branch
# has nonnegative slope; stopping branches have zero slope. An upper-end
# optimal tree is robust, including against randomized alternatives.
# Source: session copy-mixture model; no empirical calibration.
n=0
for p,q,s,c in itertools.product([F(i,5) for i in range(6)],[F(i,8) for i in range(4,9)],[F(i,8) for i in range(4,9)],[F(0),F(1,20),F(1,2)]):
 def unequal(t,r):
  return c+sum((p if y else 1-p)*(q if x==y else 1-q)*(r*(z==x)+(1-r)*(s if z==y else 1-s))*(c*isinstance(t[x],tuple)+(10 if y else 3)*((t[x][z] if isinstance(t[x],tuple) else t[x])!=y)) for y,x,z in itertools.product(range(2),repeat=3))
 vals=[[unequal(t,F(i,2)) for i in range(3)] for t in itertools.product(opts,repeat=2)]+[[10*p]*3,[3*(1-p)]*3]
 for l,h in itertools.combinations_with_replacement(range(3),2):
  assert min(max(v[l],v[h]) for v in vals)==min(v[h] for v in vals)
  n+=1
print('PASS',n,'unequal-accuracy robust intervals')
# NEXT: governed deposit and peer review; no new file needed.
