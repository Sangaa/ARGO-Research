import itertools as it, random, json, hashlib, statistics as st
from pathlib import Path
from audit_v9 import run_policy
cases=list(it.product(range(4),range(-1,5),range(1,5),[False,True],[False,True]))
mutants=['ignore_freeze','negative','admin_denied','strict','ignore_used','ignore_size','off_by_one','zero_denied','admin_frozen']
ref=[run_policy(x) for x in cases]
masks=[{m for m in mutants if run_policy(x,m)!=r} for x,r in zip(cases,ref)]
assert all(any(m in s for s in masks) for m in mutants)
assert not any(run_policy(x)!=r for x,r in zip(cases,ref))
def distance(i,j):return sum(abs(a-b)/s for a,b,s in zip(cases[i],cases[j],[3,5,3,1,1]))
def select(train,k,mode,rng):
    p=[]; seen=set(); order=list(range(len(cases)));rng.shuffle(order)
    for t in range(k):
        def score(i):
            gain=len((masks[i]&train)-seen)
            d=min((distance(i,j) for j in p),default=0)
            return (d,gain) if mode=='hybrid' and t%2 else (gain,d if mode=='hybrid' else 0)
        i=next(i for i in order if i not in p) if mode=='random' else max((i for i in order if i not in p),key=score)
        p.append(i);seen|=masks[i]&train
    return p
rows=[]
for hold in it.combinations(mutants,3):
    hold=set(hold);train=set(mutants)-hold
    for k in [2,3,6]:
        for seed in range(3):
            for mode in ['random','greedy','hybrid']:
                p=select(train,k,mode,random.Random(seed));hits=set().union(*(masks[i] for i in p));rows.append(dict(k=k,mode=mode,seed=seed,hold=sorted(hold),known=len(hits&train),hidden=len(hits&hold)))
summary=[]
for k in [2,3,6]:
    for mode in ['random','greedy','hybrid']:
        r=[x for x in rows if x['k']==k and x['mode']==mode];summary.append(dict(k=k,mode=mode,n=len(r),known=st.mean(x['known'] for x in r),hidden=st.mean(x['hidden'] for x in r)))
# Negative control: a deliberately false claim that no mutant is detectable must fail.
assert any(masks)
# Leakage check: changing hidden labels cannot affect selection scores, which intersect train.
train=set(mutants[:6]);p=select(train,6,'hybrid',random.Random(0));original=[s.copy() for s in masks]
for s in masks:s.difference_update(set(mutants)-train)
assert p==select(train,6,'hybrid',random.Random(0))
masks[:]=original
out=dict(source_sha256=hashlib.sha256(Path(__file__).with_name('audit_v9.py').read_bytes()).hexdigest(),summary=summary,rows=rows,scope='same-author synthetic mutants; overlapping folds; descriptive only; equal test counts not runtime; no exact optimizer this cycle',resume='compare behavior-space diversity and input-space diversity on a new program; predefine held-out fault families')
Path(__file__).with_name('audit_v10_results.json').write_text(json.dumps(out,indent=2));print(json.dumps(summary,indent=2))
