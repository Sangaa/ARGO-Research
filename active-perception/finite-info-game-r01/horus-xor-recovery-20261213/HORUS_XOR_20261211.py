from fractions import Fraction as F
from itertools import product
from collections import defaultdict, Counter
from pathlib import Path
import hashlib

def value(mask, target):
    groups=defaultdict(Counter)
    for x in product(range(2),repeat=2):
        groups[tuple(x[i] for i in mask)][target(*x)]+=1
    return F(sum(max(c.values()) for c in groups.values()),4)

masks=[(),(0,),(1,),(0,1)]
for name,target,expected in [('XOR',lambda a,b:a^b,[F(1,2),F(1,2),F(1,2),F(1)]),('FIRST',lambda a,b:a,[F(1,2),F(1),F(1,2),F(1)])]:
    vals=[value(m,target) for m in masks]
    assert vals==expected
    for c in [F(1,10),F(1,4),F(3,10)]:
        net=[v-vals[0]-len(m)*c for m,v in zip(masks,vals)]
        print(name,c,vals,net,max(net))
        if name=='XOR': assert max(net)==max(F(0),F(1,2)-2*c)
print('PASS: 8 value checks, 3 net optimum checks')
