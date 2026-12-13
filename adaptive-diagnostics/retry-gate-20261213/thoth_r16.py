from itertools import product
from collections import Counter
# States: visible A/B, staged B is not visible. Every visible transition checked.
# Failure bits mean operation has no effect; atomic swap is an assumed primitive.
def run(policy, exclusive, continuous, add, remove, stage, swap):
    s=frozenset('A'); trace=[s]
    def step(t):
        nonlocal s
        s=frozenset(t); trace.append(s)
    if policy=='remove_first':
        if remove:
            step('')
            if add: step('B')
    elif policy=='add_first':
        if add:
            step('AB')
            if remove: step('B')
    elif policy=='planned':
        if exclusive and continuous:
            if stage and swap: step('B')
        elif continuous:
            if add:
                step('AB')
                if remove: step('B')
        else:
            if remove:
                step('')
                if add: step('B')
    unsafe=any((exclusive and len(t)>1) or (continuous and not t) for t in trace)
    return unsafe,s==frozenset('B')

def oracle(exclusive,continuous,add,remove,stage,swap):
    # Graph reachability: only edges with available successful primitives.
    edges=[('A','','remove',remove),('','B','add',add),('A','AB','add',add),('AB','B','remove',remove),('A','B','atomic',stage and swap)]
    seen={'A'}
    for _ in range(4):
        for a,b,_,ok in edges:
            if a in seen and ok and not(exclusive and len(b)>1) and not(continuous and not b): seen.add(b)
    return 'B' in seen

if __name__=='__main__':
    cases=list(product((False,True),repeat=6))
    for p in ('remove_first','add_first','planned'):
        c=Counter()
        for x in cases:
            unsafe,done=run(p,*x)
            c['unsafe']+=unsafe;c['safe_done']+=done and not unsafe;c['safe_incomplete']+=not done and not unsafe
            c['missed_safe_route']+=oracle(*x) and not(done and not unsafe)
        print(p,dict(c))
    # Correction: use atomic fallback whenever ordinary route cannot finish.
    def corrected(x):
        u,d=run('planned',*x)
        if not d and x[-2] and x[-1]: return False,True
        return u,d
    assert all(not corrected(x)[0] and corrected(x)[1]==oracle(*x) for x in cases)
    print('corrected',Counter('safe_done' if corrected(x)[1] else 'safe_incomplete' for x in cases))
