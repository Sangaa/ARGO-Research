"""Constraint generation for synthetic reliability reinforcement; no plan enumeration in optimizer."""
from audit_v6 import solve
from audit_v7 import oracle
from scipy.optimize import milp, Bounds, LinearConstraint
import numpy as np
import random,json,hashlib,time,math
from pathlib import Path

def optimize(t,v,c,b,k):
    names=sorted(c); n=len(names); witnesses=[]; upper=sum(c.values())+sum(b.values()); rounds=0
    while True:
        rows=[[1]*n+[0]]; limits=[k]
        for w in witnesses:
            rows.append([-b[g] if g in w else 0 for g in names]+[1]); limits.append(sum(c[g] for g in w))
        r=milp([0]*n+[-1],integrality=np.ones(n+1),bounds=Bounds([0]*(n+1),[1]*n+[upper]),constraints=LinearConstraint(rows,-np.inf,limits),options={'mip_rel_gap':0,'time_limit':10})
        if r.status!=0: raise RuntimeError(f'master unresolved {r.status}')
        p={g for i,g in enumerate(names) if r.x[i]>.5}; z=round(r.x[-1]); rounds+=1
        assert len(p)<=k and all(z<=sum(c[g]+b[g]*(g in p) for g in w) for w in witnesses)
        a=solve(t,v,{g:c[g]+b[g]*(g in p) for g in names},names)
        if a is None:return None,rounds,[]
        value,w=a
        assert value<=z
        if value==z:return value,rounds,sorted(p)
        w=frozenset(w); assert w not in witnesses; witnesses.append(w)

def run():
    rng=random.Random(8); count=0; rounds=0
    for i in range(60):
        names='abcde'; v={g:rng.choice([False,False,True]) for g in names}; c={g:rng.randint(1,5) for g in names}; b={g:rng.randint(1,5) for g in names}
        t=(rng.choice(['AND','OR']),('OR','a','b'),('AND','b','c'),('OR','d','e'))
        k=rng.randrange(6); val,r,p=optimize(t,v,c,b,k); assert val==oracle(t,v,c,b,k); count+=1; rounds+=r
    growth=[]
    for n in (16,32,64):
        names=[str(i) for i in range(n)]; t=('OR',*names); v=dict.fromkeys(names,False); c=dict.fromkeys(names,1); b=dict.fromkeys(names,3); k=n//2
        start=time.perf_counter(); val,r,p=optimize(t,v,c,b,k); elapsed=time.perf_counter()-start; assert val==1
        growth.append(dict(n=n,budget=k,plans=sum(math.comb(n,i) for i in range(k+1)),rounds=r,seconds=elapsed))
    t=('OR','a','b');v=dict.fromkeys('ab',False);c=dict.fromkeys('ab',1);b=dict.fromkeys('ab',3)
    assert optimize(t,v,c,b,1)[0]==1 and optimize(t,v,c,b,2)[0]==4
    mutant=4; assert mutant!=oracle(t,v,c,b,1)
    return dict(source_v7_sha256=hashlib.sha256(Path(__file__).with_name('audit_v7.py').read_bytes()).hexdigest(),crosschecks=count,rounds=rounds,growth=growth,negative_control={'mutant':mutant,'correct':1},scope='synthetic monotone reliability; unit investment cost; solver status not independent certificate; no general iteration bound; ties not minimized')
if __name__=='__main__':print(json.dumps(run(),indent=2))
