from itertools import product
from collections import Counter
# Capability at issuance is true. Each tick may revoke it; reservation
# blocks revocation only during the atomic consume operation.
# A certificate can be fresh at check yet stale at effect.
def run(policy, before, between, reserved, expired):
    available=not before
    if policy=='certificate': go=True
    elif policy=='recheck': go=available
    else: go=available and reserved and not expired
    if not go: return 'A'
    if policy=='atomic_reservation': return 'B' # modeled atomic contract
    return 'B' if available and not between else 'empty'

def main():
    counts={p:Counter() for p in ('certificate','recheck','atomic_reservation')}
    for before,between,reserved,expired in product((False,True),repeat=4):
        for p,c in counts.items():
            outcome=run(p,before,between,reserved,expired)
            c[outcome]+=1
        assert run('atomic_reservation',before,between,reserved,expired)!='empty'
    assert counts['certificate']==Counter(B=4,empty=12)
    assert counts['recheck']==Counter(A=8,B=4,empty=4)
    assert counts['atomic_reservation']==Counter(A=14,B=2)
    # Counterexample to check-then-act even with a positive fresh check.
    assert run('recheck',False,True,True,False)=='empty'
    # If atomic contract is broken, same accepted case can lose A.
    assert run('atomic_reservation',False,True,True,False)=='B'
    print('16 cases / 48 policy runs',counts)
if __name__=='__main__': main()
