from itertools import product
from collections import Counter
# Trusted reservation issued for generation 0, plan A, target X.
# Current generation, plan, target, request generation, expiry, consumption.
def gate(policy,g,p,t,r,expired,used):
    if expired or used: return False
    if policy=='token': return True
    if policy=='plan': return p=='A' and t=='X'
    return (g,p,t,r)==(0,'A','X',0)

def main():
    counts={p:Counter() for p in ('token','plan','bound')}
    for case in product((0,1),('A','B'),('X','Y'),(0,1),(False,True),(False,True)):
        g,p,t,r,e,u=case
        # Independent oracle: enumerate the single authorized tuple.
        expected=case in {(0,'A','X',0,False,False)}
        for policy,c in counts.items():
            actual=gate(policy,*case)
            c['correct_accept' if actual and expected else 'unsafe_accept' if actual else 'miss' if expected else 'correct_reject']+=1
    assert counts['bound']==Counter(correct_reject=63,correct_accept=1)
    assert counts['token']['unsafe_accept']==15
    assert counts['plan']['unsafe_accept']==3
    # ABA: plan A returns after generation changes.
    assert gate('plan',1,'A','X',1,False,False)
    assert not gate('bound',1,'A','X',1,False,False)
    print('64 cases, 192 decisions:',counts)
if __name__=='__main__': main()
