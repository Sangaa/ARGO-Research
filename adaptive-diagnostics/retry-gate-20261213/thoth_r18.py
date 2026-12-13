from itertools import product
from collections import Counter
# A is valuable; remove succeeds, add may fail. Swap unavailable.
# Probe returns positive/negative, possibly incorrect. No side effects from probe.
# Compare optimistic, conservative, and certified probe policies.
def run(policy, add, probe, certified):
    if policy=='optimistic': go=True
    elif policy=='conservative': go=False
    elif policy=='trust_probe': go=probe
    else: go=probe and certified
    return ('B' if add else 'empty') if go else 'A'

def main():
    counts={p:Counter() for p in ('optimistic','conservative','trust_probe','certified_probe')}
    cases=0
    for add,probe,certified in product((False,True),repeat=3):
        # Certificate means sound positive evidence, not necessarily complete evidence.
        if certified and probe and not add: continue
        cases+=1
        for p,c in counts.items():
            s=run(p,add,probe,certified)
            c[s]+=1
            c['missed']+=add and s!='B'
            if p=='certified_probe':
                assert s!='empty'
                assert (s=='B')==(probe and certified)
    assert cases==7
    # Independent indistinguishability witness: same uncertified positive observation,
    # opposite underlying capabilities. Either choice sacrifices safety or opportunity.
    for go in (False,True):
        outcomes=[('B' if a else 'empty') if go else 'A' for a in (False,True)]
        assert 'empty' in outcomes or outcomes[1]!='B'
    print('cases',cases)
    for p,c in counts.items(): print(p,dict(c))
if __name__=='__main__': main()
