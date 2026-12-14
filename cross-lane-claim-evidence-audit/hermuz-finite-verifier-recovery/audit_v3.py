"""Exact minimal jointly disabled guard sets for finite AND verifiers."""
from itertools import product, combinations
import json

def audit(domains, guards, oracle, baseline):
    keys=list(domains); names=list(guards); rows=[]
    for vals in product(*(domains[k] for k in keys)):
        e=dict(zip(keys,vals)); truth=bool(oracle(e)); failed=frozenset(k for k,f in guards.items() if not f(e)); rows.append((e,truth,failed))
    rows.sort(key=lambda r:sum(r[0][k]!=baseline[k] for k in keys))
    patterns={}; errors=[]
    for e,t,f in rows:
        if t != (not f): errors.append(e)
        if not t and f: patterns.setdefault(f,e)
    minimal=[f for f in patterns if not any(g<f for g in patterns)]
    # Independent brute-force comparison over all nonempty removal subsets.
    hits=[]
    for n in range(1,len(names)+1):
        for c in combinations(names,n):
            s=frozenset(c)
            if any(not t and f and f<=s for e,t,f in rows) and not any(h<s for h in hits): hits.append(s)
    assert set(minimal)==set(hits)
    return {'cases':len(rows),'baseline_errors':errors,'minimal_joint_failures':[{'remove':sorted(f),'witness':patterns[f]} for f in sorted(minimal,key=lambda f:(len(f),sorted(f)))], 'brute_force_subsets':2**len(names)-1}

def run():
    d={'head':[0,1],'path':[0,1],'quota':[0,1]}; b=dict.fromkeys(d,1); oracle=lambda e:e==b
    g={k:lambda e,k=k:bool(e[k]) for k in d}
    normal=audit(d,g,oracle,b)
    duplicate=audit(d,{**g,'head_copy':g['head']},oracle,b)
    # A guard overlaps two otherwise distinct requirements.
    overlap=audit(d,{**g,'combined':lambda e:e['head'] and e['path']},oracle,b)
    missing=audit(d,{k:v for k,v in g.items() if k!='quota'},oracle,b)
    assert {tuple(x['remove']) for x in duplicate['minimal_joint_failures']}=={('head','head_copy'),('path',),('quota',)}
    assert {tuple(x['remove']) for x in overlap['minimal_joint_failures']}=={('combined','head'),('combined','path'),('quota',)}
    assert len(missing['baseline_errors'])==1 and not normal['baseline_errors']
    # Exhaustively cross-check all three-guard truth tables over four states.
    count=0
    for masks in product(range(16),repeat=3):
        for valid in (1,3,5,15):
            audit({'x':range(4)},{str(i):lambda e,m=m:bool(m&(1<<e['x'])) for i,m in enumerate(masks)},lambda e:bool(valid&(1<<e['x'])),{'x':0});count+=1
    return {'normal':normal,'duplicate':duplicate,'overlap':overlap,'missing':missing,'exhaustive_crosschecks':count,'scope':'finite AND only; newly admitted invalid cases, not pre-existing errors; oracle supplied by author'}
if __name__=='__main__': print(json.dumps(run(),indent=2))
