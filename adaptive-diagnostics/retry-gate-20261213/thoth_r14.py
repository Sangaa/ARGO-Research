from itertools import product
from collections import Counter
# One desired effect, A or B or none. Revision is authoritative.
# Reconciliation is atomic in this model; compensation is removal of old effect.
def run(seq, policy):
    desired='A'; actual=set(); history=[]
    for event in seq:
        if event in ('A','B','NONE'): desired=event
        else:
            if policy=='append':
                if desired!='NONE': actual.add(desired)
            elif policy=='replace':
                actual={desired} if desired!='NONE' else set()
            elif policy=='cancel_only':
                if desired=='NONE': actual.clear()
                else: actual.add(desired)
            history.append((desired,tuple(sorted(actual))))
    expected=set() if desired=='NONE' else {desired}
    return actual!=expected, any(set(a)-({d} if d!='NONE' else set()) for d,a in history)
if __name__=='__main__':
    for p in ('append','cancel_only','replace'):
        c=Counter(run(s+('SYNC',),p) for s in product(('A','B','NONE','SYNC'),repeat=6))
        print(p,dict(c), 'final mismatch',sum(n for (f,h),n in c.items() if f),'unsafe sync',sum(n for (f,h),n in c.items() if h))
    assert run(('SYNC','B','SYNC'),'append')==(True,True)
    assert run(('SYNC','NONE','SYNC'),'replace')==(False,False)
    assert all(run(s+('SYNC',),'replace')==(False,False) for s in product(('A','B','NONE','SYNC'),repeat=6))
