from itertools import product
from collections import Counter
# Independent certified global upper H; two measurements, at most one faulty.
c=Counter()
for H,B,e,f,a,b in product(range(1,7),range(1,10),range(1,4),range(1,7),range(1,7),range(1,7)):
 if not (f<=H<=B and a<=H and b<=H and (a>=f or b>=f)): continue
 # a,b are upper-bound certificates; one may underestimate arbitrarily.
 for name,u in [('fixed',H),('robust',max(a,b)),('mutant',min(a,b))]:
  explore=B-e>=u
  loss=B-e*explore<f
  c[name+'_explore']+=explore
  c[name+'_loss']+=loss
  if name!='mutant': assert not loss
 c['cases']+=1
assert c['mutant_loss']>0 and c['robust_explore']>c['fixed_explore']
# Outside contract: both certificates underestimate.
assert 5-3>=max(1,2) and 5-3<4
print(dict(c))
