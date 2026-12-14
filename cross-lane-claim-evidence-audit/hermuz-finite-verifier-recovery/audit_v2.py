"""Finite-domain verifier audit against a separately supplied specification."""
from itertools import product
import json, hashlib

def audit(domains, checks, oracle, baseline):
    keys=list(domains)
    cases=[dict(zip(keys,v)) for v in product(*(domains[k] for k in keys))]
    cases.sort(key=lambda e:sum(e[k]!=baseline[k] for k in keys))
    rows=[(e,bool(oracle(e)),{k:bool(f(e)) for k,f in checks.items()}) for e in cases]
    def diff(e): return {k:e[k] for k in keys if e[k]!=baseline[k]}
    errors=[{'changes':diff(e),'expected':truth,'actual':all(c.values())} for e,truth,c in rows if truth!=all(c.values())]
    mutants={}
    for name in checks:
        hits=[diff(e) for e,truth,c in rows if not truth and not all(c.values()) and all(v for k,v in c.items() if k!=name)]
        mutants[name]={'status':'DETECTED' if hits else 'NO_WITNESS_IN_DOMAIN','witness':hits[0] if hits else None}
    return {'cases':len(rows),'oracle_valid':sum(t for _,t,_ in rows),'baseline_errors':errors,'mutants':mutants}

def digest(s): return hashlib.sha256(s.encode()).hexdigest()
base={'head':'h1','path':'a.txt','complete':True,'body':'hello','digest':digest('hello')}
domains={k:[v,w] for (k,v),w in zip(base.items(),['h0','b.txt',False,'changed',digest('changed')])}
checks={'head':lambda e:e['head']=='h1','path':lambda e:e['path']=='a.txt','complete':lambda e:e['complete'] is True,'reference':lambda e:e['digest']==base['digest'],'integrity':lambda e:e['digest']==digest(e['body'])}
# Independent fixture specification: only the exact original record is acceptable in this domain.
oracle=lambda e:e==base
normal=audit(domains,checks,oracle,base)
assert not normal['baseline_errors'] and all(v['status']=='DETECTED' for v in normal['mutants'].values())
# A duplicate check masks removal of either copy; not proof of global redundancy.
redundant=audit(domains,{**checks,'head_copy':checks['head']},oracle,base)
assert redundant['mutants']['head']['status']==redundant['mutants']['head_copy']['status']=='NO_WITNESS_IN_DOMAIN'
# A missing condition in the original verifier is invisible to mutation-only testing.
broken=audit(domains,{k:v for k,v in checks.items() if k!='path'},oracle,base)
assert len(broken['baseline_errors'])==1 and broken['baseline_errors'][0]['changes']=={'path':'b.txt'}
# A second, unrelated domain: admission requires permission and remaining quota.
b={'permission':True,'quota':1}; d={'permission':[True,False],'quota':[1,0,-1]}
other=audit(d,{'permission':lambda e:e['permission'],'quota':lambda e:e['quota']>0},lambda e:(e['permission'],e['quota'])==(True,1),b)
assert not other['baseline_errors'] and all(v['status']=='DETECTED' for v in other['mutants'].values())
print(json.dumps({'normal':normal,'duplicate_guard':redundant,'missing_guard':broken,'second_domain':other},indent=2))
