"""Compact monotone failure query: no enumeration of minimal cuts.
A witness is inclusion-minimal within the allowed set, not minimum cardinality.
"""
from audit_v4 import evaluate, cuts
from itertools import product
from pathlib import Path
import hashlib,json,time

def query(tree, values, allowed):
    allowed=set(allowed)
    if not allowed <= values.keys(): raise ValueError('unknown guard')
    calls=1
    if not evaluate(tree,values,allowed): return None,calls
    for g in sorted(allowed):
        calls+=1
        if evaluate(tree,values,allowed-{g}): allowed.remove(g)
    return sorted(allowed),calls

def run():
    trees=[('AND','a','b','c'),('OR','a','b','c'),('AND',('OR','a','b'),('OR','a','c')),('OR',('AND','a','b'),('AND','a','c')),('AND',('OR','a','b'),('OR','b','c'))]
    count=0
    for t in trees:
        for bits in product([False,True],repeat=3):
            v=dict(zip('abc',bits)); explicit=cuts(t,v)
            for mask in product([False,True],repeat=3):
                a={g for g,b in zip('abc',mask) if b}; w,c=query(t,v,a)
                expected=[s for s in explicit if s<=a]
                assert (w is not None)==bool(expected)
                if w is not None: assert frozenset(w) in expected
                assert c<=len(a)+1; count+=1
    # Greedy is not cardinality-optimal: deleting a first leaves b,c.
    t=trees[2]; v=dict.fromkeys('abc',False)
    assert query(t,v,v)[0]==['b','c'] and query(t,v,{'a'})[0]==['a']
    # Negative control: treating shared guard as unavailable changes feasibility.
    assert query(t,v,{'a'})[0] is not None and query(t,v,set())[0] is None
    # Existing acceptance is an empty witness, not impossible.
    assert query('a',{'a':True},set())[0]==[]
    growth=[]
    for n in (8,16,32,64,128):
        t=('AND',*(('OR',f'a{i}',f'b{i}') for i in range(n))); v={f'{c}{i}':False for i in range(n) for c in 'ab'}
        start=time.perf_counter(); w,c=query(t,v,v); elapsed=time.perf_counter()-start
        assert len(w)==n and c==2*n+1
        assert query(t,v,set(v)-{'a0','b0'})[0] is None
        growth.append(dict(guards=2*n,implicit_minimal_sets=str(2**n),witness_size=len(w),evaluations=c,seconds=elapsed))
    return dict(source_v4_sha256=hashlib.sha256(Path(__file__).with_name('audit_v4.py').read_bytes()).hexdigest(),crosschecks=count,greedy_not_minimum_cardinality=True,empty_witness_distinct=True,growth=growth,scope='fixed finite monotone AND/OR; single inclusion-minimal witness; no exact counting or minimum cardinality; author-designed local tests')
if __name__=='__main__': print(json.dumps(run(),indent=2))
