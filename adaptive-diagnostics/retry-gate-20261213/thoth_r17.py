from itertools import product
from collections import Counter
# Unknown fixed capabilities; probe is safe only if successful transition is safe.
EDGES={'A':[('remove',''),('add','AB'),('swap','B')], '':[('add','B')], 'AB':[('remove','B')], 'B':[]}
def safe(s,e,c): return not(e and len(s)>1 or c and not s)
def policy(e,c,bits):
    s='A'; failed=set(); trace=[]
    while s!='B':
        options=[(a,t) for a,t in EDGES[s] if a not in failed and safe(t,e,c)]
        if not options: break
        a,t=min(options,key=lambda x: (x[0]!='swap',x[0]))
        ok=bits[a]; trace.append((s,a,ok))
        if ok:s=t
        else:failed.add(a)
    return s,trace
# Independent exhaustive enumeration of complete successful routes.
def oracle(e,c,b):
    return b['swap'] or (b['add'] and b['remove'] and (not c or not e))
if __name__=='__main__':
    counts=Counter(); witnesses=[]
    for e,c,*v in product((False,True),repeat=5):
        b=dict(zip(('add','remove','swap'),v)); s,t=policy(e,c,b)
        assert all(safe(x,e,c) for x,_,_ in t) and safe(s,e,c)
        assert (s=='B')==oracle(e,c,b)
        counts['cases']+=1; counts['done']+=s=='B';counts['incomplete']+=s!='B';counts['attempts']+=len(t)
        if s!='B' and s!='A':witnesses.append((e,c,b,s,t))
    print(dict(counts));print('partial witnesses',len(witnesses));print(witnesses)
