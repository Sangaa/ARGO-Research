"""Session-derived consolidation; sources: argo_abstention_v2.py, argo_voi.py and preceding interval/stop proofs. No empirical calibration. Run directly for exact self-tests."""
from fractions import Fraction as F
from itertools import product

def losses(p, m=10, f=3): return (m*p,f*(1-p))
def risk(p,m=10,f=3): return min(losses(p,m,f))
def robust(a,b,d,m=10,f=3):
    assert 0<=a<=b<=1 and min(d,m,f)>=0
    return (m*b,f*(1-a),d)
def after(p,s,t,m=10,f=3):
    return min(m*p*s,f*(1-p)*(1-t))+min(m*p*(1-s),f*(1-p)*t)
def stop(p,c,m=10,f=3): return c>=risk(p,m,f)
def policy_risk(p,s,t,policy,m=10,f=3):
    pairs=((m*p*s,f*(1-p)*(1-t)),(m*p*(1-s),f*(1-p)*t))
    return sum(pair[action] for pair,action in zip(pairs,policy))
def robust_test(p,lo,hi,c):
    # A single policy must work for every unknown sensitivity/specificity.
    corners=list(product((lo,hi),repeat=2))
    return min(max(policy_risk(p,s,t,policy) for s,t in corners)+c for policy in product(range(2),repeat=2))
def run():
    grid=[F(i,20) for i in range(21)]; n=0
    for p,s,t in product(grid,repeat=3):
        r=risk(p); a=after(p,s,t)
        assert 0<=a<=r
        assert a==min(policy_risk(p,s,t,k) for k in product(range(2),repeat=2))
        assert stop(p,r) and r-a-r<=0
        n+=1
    intervals=0
    for a in grid:
        for b in grid:
            if a>b: continue
            assert robust(a,b,1)==tuple(max(robust(p,p,1)[i] for p in (a,b)) for i in range(3))
            intervals+=1
    p=F(1,5); c=F(1,2)
    assert robust_test(p,F(1,2),F(1),c)==F(5,2)
    assert robust_test(p,F(3,4),F(1),c)==F(8,5)
    print({'grid_cases':n,'interval_cases':intervals,'baseline':str(risk(p)), 'uncertain_test_total':str(robust_test(p,F(1,2),F(1),c)), 'bounded_test_total':str(robust_test(p,F(3,4),F(1),c))})
if __name__=='__main__': run()
# NEXT: compare randomized policies and sequential tests; fixed deterministic policies only.
# SESSION-DERIVED / NON-CANONICAL / REQUIRES VALIDATION

# Sequential extension: conditional independence, symmetric known accuracy.
def sequential(a,b,q,c,n):
    immediate=min(10*a,3*b)
    if not n: return immediate
    return min(immediate,c*(a+b)+sequential(a*q,b*(1-q),q,c,n-1)+sequential(a*(1-q),b*q,q,c,n-1))
def sequential_checks():
    p=F(1,5); q=F(13,20); c=F(1,20)
    values=[sequential(p,1-p,q,c,n) for n in range(3)]
    assert values[:2]==[F(2),F(159,100)]
    assert values[2]<=F(1549,1000)
    count=0
    for p,q,c in product([F(i,10) for i in range(11)],[F(i,10) for i in range(5,11)],[F(0),F(1,20),F(1,2),F(3)]):
        v=[sequential(p,1-p,q,c,n) for n in range(3)]
        assert v[0]>=v[1]>=v[2]>=0
        assert v[1]==min(risk(p),after(p,q,q)+c)
        if q==F(1,2) or c>=risk(p): assert v[2]==v[0]
        count+=1
    print({'sequential_cases':count,'example':[str(x) for x in values]})
if __name__=='__main__': sequential_checks()
# NEXT: correlated tests; compare identical repeated signal with independent signal.
# Source: prior decision_lab.py and exact conditional probability tree; synthetic only.

# Source: session copy-mixture model, not empirical reviewer data.
def joint(y,x,z,q,rho):
    return (q if x==y else 1-q)*((1-rho)*(q if z==y else 1-q)+rho*(x==z))
def dependent(p,q,rho,c):
    total=0; adaptive=0
    for x in range(2):
        a=p*(q if x else 1-q); b=(1-p)*(1-q if x else q)
        continuation=c*(a+b)+sum(min(10*p*joint(1,x,z,q,rho),3*(1-p)*joint(0,x,z,q,rho)) for z in range(2))
        total+=continuation; adaptive+=min(10*a,3*b,continuation)
    return total+c,min(risk(p),adaptive+c)
def dependence_checks():
    n=0
    for p,q,r in product([F(i,10) for i in range(11)],[F(i,10) for i in range(5,11)],[F(i,10) for i in range(11)]):
        c=F(1,20); fixed,adapt=dependent(p,q,r,c)
        assert adapt<=min(risk(p),after(p,q,q)+c,fixed)
        if r==0: assert adapt==sequential(p,1-p,q,c,2)
        if r==1: assert fixed==after(p,q,q)+2*c and adapt==min(risk(p),after(p,q,q)+c)
        n+=1
    print('dependence cases',n)
    for r in (F(0),F(1,2),F(1)):
        print(str(r),*[str(v) for v in dependent(F(1,5),F(13,20),r,F(1,20))])
if __name__=='__main__': dependence_checks()
# NEXT: peer replay and empirical calibration before deployment; no canonical promotion.
