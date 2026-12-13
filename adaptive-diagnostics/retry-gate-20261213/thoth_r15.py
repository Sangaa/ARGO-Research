from itertools import product
from collections import Counter
# A exists initially; desired B. Removal may be irreversible, unauthorized,
# or fail. Addition may fail. Final observation is authoritative in this model.
def run(reversible, authorized, remove_ok, add_ok, policy):
    actual={'A'}
    if policy=='blind':
        if reversible and authorized and remove_ok: actual.remove('A')
        if add_ok: actual.add('B')
        return actual, 'DONE'
    if not reversible or not authorized: return actual,'DECISION_REQUIRED'
    if not remove_ok: return actual,'RETRY_REMOVE'
    actual.remove('A')
    if not add_ok: return actual,'RETRY_ADD'
    actual.add('B')
    return actual,'DONE'

def oracle(r,a,m,b):
    # Declarative reachable effects under ordered remove-before-add contract.
    if not (r and a and m): return {'A'}
    return {'B'} if b else set()

if __name__=='__main__':
    cases=list(product((False,True),repeat=4))
    for policy in ('blind','guarded'):
        counts=Counter();
        for c in cases:
            actual,status=run(*c,policy)
            counts['false_done']+=status=='DONE' and actual!={'B'}
            counts['extra_effect']+=actual=={'A','B'}
            counts['empty_intermediate']+=not actual
            counts['oracle_mismatch']+=actual!=oracle(*c)
            counts[status]+=1
        print(policy,dict(counts))
    assert all(run(*c,'guarded')[0]==oracle(*c) for c in cases)
    assert all((run(*c,'guarded')[1]=='DONE')==(run(*c,'guarded')[0]=={'B'}) for c in cases)
    assert run(True,True,True,False,'guarded')==(set(),'RETRY_ADD')
    assert run(False,True,True,True,'guarded')==({'A'},'DECISION_REQUIRED')
