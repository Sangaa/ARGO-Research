"""Weighted minimum monotone breach, via binary MILP; local research prototype."""
from itertools import product
from pathlib import Path
import hashlib,json,time
import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint
from scipy.sparse import coo_matrix
from audit_v4 import evaluate
from audit_v5 import query

def solve(tree, values, costs, allowed):
    names=sorted(values); allowed=set(allowed)
    if set(costs)!=set(names) or not allowed<=set(names) or any(type(c)!=int or c<0 for c in costs.values()): raise ValueError('invalid costs/allowed')
    if sum(costs.values())>10**9: raise ValueError('cost bound')
    ids={g:i for i,g in enumerate(names)}; objective=[costs[g] for g in names]; lo=[0]*len(names); hi=[int(g in allowed) for g in names]; rows=[]
    def new():
        i=len(lo); lo.append(0); hi.append(1); objective.append(0); return i
    def row(d,l,u): rows.append((d,l,u))
    def encode(t):
        if isinstance(t,str):
            if not values[t]: return ids[t]
            i=new(); lo[i]=1; return i
        op,*children=t; cs=set(map(encode,children)); i=new()
        if op=='AND':
            for j in cs: row({i:1,j:-1},-np.inf,0)
            row({i:1,**{j:-1 for j in cs}},1-len(cs),np.inf)
        elif op=='OR':
            for j in cs: row({i:1,j:-1},0,np.inf)
            row({i:1,**{j:-1 for j in cs}},-np.inf,0)
        else: raise ValueError(op)
        return i
    root=encode(tree); row({root:1},1,1)
    rr=[]; cc=[]; dd=[]
    for k,(d,l,u) in enumerate(rows):
        for j,v in d.items(): rr.append(k);cc.append(j);dd.append(v)
    mat=coo_matrix((dd,(rr,cc)),shape=(len(rows),len(lo))).tocsc()
    res=milp(objective,integrality=np.ones(len(lo)),bounds=Bounds(lo,hi),constraints=LinearConstraint(mat,[r[1] for r in rows],[r[2] for r in rows]),options={'mip_rel_gap':0,'time_limit':10})
    if res.status==2: return None
    if res.status!=0: raise RuntimeError(f'unresolved solver status {res.status}')
    w={g for g in names if res.x[ids[g]]>.5}; cost=sum(costs[g] for g in w)
    assert w<=allowed and evaluate(tree,values,w) and abs(cost-res.fun)<1e-5
    return cost,sorted(w)

def brute(t,v,c,a):
    a=sorted(a); return min((sum(c[g] for g in w) for bits in product((0,1),repeat=len(a)) if evaluate(t,v,w:={g for g,b in zip(a,bits) if b})),default=None)

def run():
    trees=[('AND','a','b','c'),('OR','a','b','c'),('AND',('OR','a','b'),('OR','a','c')),('OR',('AND','a','b'),('AND','a','c')),('AND','a','a'),('OR',),('AND',)]
    n=0
    for t in trees:
        for bits in product((False,True),repeat=3):
            v=dict(zip('abc',bits))
            for c in [dict(zip('abc',(1,1,1))),dict(zip('abc',(5,1,2))),dict(zip('abc',(0,2,0)))]:
                for a in [set(v),{'a','c'},set()]:
                    r=solve(t,v,c,a); assert (None if r is None else r[0])==brute(t,v,c,a);n+=1
    t=trees[2];v=dict.fromkeys('abc',False);c=dict.fromkeys('abc',1)
    greedy=query(t,v,v)[0]; optimal=solve(t,v,c,v);assert len(greedy)==2 and optimal[0]==1
    # Negative control: independently optimizing OR branches double-counts shared guard.
    c=dict(zip('abc',(3,2,2))); assert solve(t,v,c,v)[0]==3 and brute(t,v,c,v)==3
    # A local branch minimum chooses b,c (4) instead of shared a (3).
    assert min(c['a'],c['b'])+min(c['a'],c['c'])==4
    growth=[]
    for k in (8,32,128):
        t=('AND',*(('OR',f'a{i}',f'b{i}') for i in range(k)));v={f'{x}{i}':False for i in range(k) for x in 'ab'};c={g:1 if g[0]=='a' else 2 for g in v};start=time.perf_counter();r=solve(t,v,c,v);dt=time.perf_counter()-start;assert r[0]==k;growth.append(dict(guards=2*k,cost=r[0],seconds=dt))
    return dict(source_v5_sha256=hashlib.sha256(Path(__file__).with_name('audit_v5.py').read_bytes()).hexdigest(),crosschecks=n,greedy_cost=2,optimal_cost=1,shared_branch_local_cost=4,shared_global_cost=3,growth=growth,scope='synthetic monotone fixed-state binary MILP; solver optimal status, not independently certified for large instances; no general polynomial guarantee')
if __name__=='__main__': print(json.dumps(run(),indent=2))
