"""Synthetic defensive investment: maximize minimum failure cost, exact finite budget."""
from itertools import combinations, product
from pathlib import Path
import hashlib,json,random
from audit_v4 import evaluate
from audit_v6 import solve

def subsets(names,k):
    return (frozenset(s) for i in range(k+1) for s in combinations(sorted(names),i))

def optimize(tree,values,costs,boost,budget):
    # Each investment costs one budget unit; positive integer cost increment.
    names=set(costs)
    if set(values)!=names or set(boost)!=names or not 0<=budget<=len(names) or any(type(x)!=int or x<=0 for x in (*costs.values(),*boost.values())): raise ValueError('invalid inputs')
    best=None; witnesses=set(); calls=0; rounds=0
    plans=list(subsets(names,budget))
    def cost(w,p): return sum(costs[g]+(boost[g] if g in p else 0) for g in w)
    while True:
        rounds+=1
        # Known failure witnesses upper-bound the true minimum for every plan.
        p=max(plans,key=lambda p:(min((cost(w,p) for w in witnesses),default=float('inf')),-len(p),tuple(sorted(p))))
        upper=min((cost(w,p) for w in witnesses),default=float('inf'))
        r=solve(tree,values,{g:costs[g]+(boost[g] if g in p else 0) for g in names},names); calls+=1
        if r is None: return dict(cost=None,plan=[],calls=calls,rounds=rounds)
        lower,w=r; w=frozenset(w)
        if lower==upper: return dict(cost=lower,plan=sorted(p),calls=calls,rounds=rounds,witnesses=[sorted(w) for w in sorted(witnesses,key=lambda w:tuple(sorted(w)))])
        assert lower<upper and w not in witnesses
        witnesses.add(w)

def oracle(t,v,c,b,k):
    failures=[w for w in subsets(c,len(c)) if evaluate(t,v,w)]
    if not failures:return None
    return max(min(sum(c[g]+b[g]*(g in p) for g in w) for w in failures) for p in subsets(c,k))

def run():
    rng=random.Random(77); n=0; calls=0; baseline=0
    trees=[('OR','a','b','c'),('AND','a','b','c'),('OR','a',('AND','b','c')),('AND',('OR','a','b'),('OR','a','c')),('AND',),('OR',)]
    for t in trees:
        for bits in product((False,True),repeat=3):
            v=dict(zip('abc',bits)); c={g:rng.randint(1,4) for g in v}; b={g:rng.randint(1,5) for g in v}
            for k in (0,1,2):
                r=optimize(t,v,c,b,k); assert r['cost']==oracle(t,v,c,b,k); n+=1;calls+=r['calls'];baseline+=len(list(subsets(c,k)))
    t=('OR','a','b');v=dict.fromkeys('ab',False);c=dict.fromkeys('ab',1);b=dict.fromkeys('ab',3)
    example=[optimize(t,v,c,b,k) for k in range(3)];assert [r['cost'] for r in example]==[1,1,4]
    # Negative control: optimizing against only first witness gives false improvement.
    mutant=max(sum(c[g]+b[g]*(g in p) for g in ['a']) for p in subsets(c,1));assert mutant==4 and example[1]['cost']==1
    return dict(source_v6_sha256=hashlib.sha256(Path(__file__).with_name('audit_v6.py').read_bytes()).hexdigest(),crosschecks=n,solver_calls=calls,baseline_plan_calls=baseline,example=example,negative_control=mutant,scope='finite enumerated investment plans, monotone fixed-state model; no general speed guarantee; oracle shares evaluator but not MILP')
if __name__=='__main__': print(json.dumps(run(),indent=2))
