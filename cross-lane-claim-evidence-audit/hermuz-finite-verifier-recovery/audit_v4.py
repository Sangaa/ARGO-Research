"""Finite monotone AND/OR guard trees; disabled guard evaluates True.
Return inclusion-minimal sets of guard names that admit invalid states.
"""
from itertools import combinations, product
from time import perf_counter
import json, hashlib
from pathlib import Path

def minimize(sets):
    out=[]
    for s in sorted(set(sets),key=lambda x:(len(x),sorted(x))):
        if not any(t<=s for t in out): out.append(s)
    return out

def cuts(tree, values):
    if isinstance(tree,str): return [frozenset()] if values[tree] else [frozenset([tree])]
    op,*children=tree
    if op=='OR': return minimize(s for c in children for s in cuts(c,values))
    if op=='AND':
        out=[frozenset()]
        for c in children: out=minimize(a|b for a in out for b in cuts(c,values))
        return out
    raise ValueError(op)

def evaluate(tree,values,disabled):
    if isinstance(tree,str): return tree in disabled or values[tree]
    op,*children=tree
    return {'AND':all,'OR':any}[op](evaluate(c,values,disabled) for c in children)

def brute(tree,values):
    names=list(values); out=[]
    for n in range(len(names)+1):
        for c in combinations(names,n):
            s=frozenset(c)
            if not any(t<=s for t in out) and evaluate(tree,values,s): out.append(s)
    return out

def run():
    trees=[('AND','a','b','c'),('OR','a','b','c'),('AND',('OR','a','b'),('OR','a','c')),('OR',('AND','a','b'),('AND','a','c')),('AND',('OR','a','b'),('OR','b','c'))]
    count=0
    for tree in trees:
        for bits in product([False,True],repeat=3):
            v=dict(zip('abc',bits)); assert set(cuts(tree,v))==set(brute(tree,v)); count+=1
    v=dict.fromkeys('abc',False); tree=trees[2]; expected={frozenset('a'),frozenset('bc')}; assert set(cuts(tree,v))==expected
    # Negative control: wrongly treating OR as AND must be detected.
    assert set(cuts(('AND','a','b'),v))!=set(brute(('OR','a','b'),v))
    # Existing false acceptance: empty cut; distinguish from new failures.
    assert cuts(('OR','a','b'),{'a':True,'b':False})==[frozenset()]
    # Worst-case output size: AND of disjoint two-way ORs.
    growth=[]
    for n in (2,4,6,8):
        t=('AND',*(('OR',f'a{i}',f'b{i}') for i in range(n))); vals={f'{c}{i}':False for i in range(n) for c in 'ab'}
        start=perf_counter(); result=cuts(t,vals); elapsed=perf_counter()-start
        assert len(result)==2**n and all(len(s)==n for s in result)
        growth.append({'guards':2*n,'minimal_sets':len(result),'seconds':elapsed})
    return {'source_v3_sha256':hashlib.sha256(Path(__file__).with_name('audit_v3.py').read_bytes()).hexdigest(),'crosschecks':count,'negative_control_detected':True,'existing_acceptance_empty_cut':True,'shared_guard_example':[sorted(s) for s in cuts(tree,v)],'output_growth':growth,'scope':'monotone AND/OR only; finite fixed guard values; no NOT, side effects, or production validation; author-designed tests'}
if __name__=='__main__': print(json.dumps(run(),indent=2))
