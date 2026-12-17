"""Synthetic prototype: test a verifier against deliberately corrupted evidence."""
import hashlib, json
from itertools import product

def digest(s): return hashlib.sha256(s.encode()).hexdigest()
def verify(e, expected):
    return (e['head']==expected['head'] and e['path']==expected['path'] and e['complete'] is True and e['digest']==digest(e['body']) and e['digest']==expected['digest'])
base={'head':'h1','path':'a.txt','complete':True,'body':'hello','digest':digest('hello')}
mutations={'head': 'h0','path':'b.txt','complete':False,'body':'changed','digest':digest('changed')}
assert verify(base,base)
results=[]
for bits in product([False,True],repeat=5):
    e=base.copy(); e.update({k:v for (k,v),b in zip(mutations.items(),bits) if b})
    assert verify(e,base)==(not any(bits)),bits
for name in ['head','path','complete','digest','body']:
    # Remove one predicate from verifier and find a surviving corruption.
    def mutant(e):
        checks={'head':e['head']==base['head'],'path':e['path']==base['path'],'complete':e['complete'] is True,'digest':e['digest']==base['digest'],'body':e['digest']==digest(e['body'])}
        return all(v for k,v in checks.items() if k!=name)
    witnesses=[]
    for bits in product([False,True],repeat=5):
        e=base.copy(); e.update({k:v for (k,v),b in zip(mutations.items(),bits) if b})
        if mutant(e) and not verify(e,base): witnesses.append([k for k,b in zip(mutations,bits) if b])
    assert witnesses,name
    results.append({'removed':name,'witness':min(witnesses,key=len)})
print(json.dumps({'cases':32,'valid':1,'invalid':31,'mutants_detected':len(results),'witnesses':results},indent=2))
