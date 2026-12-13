from math import comb
from time import perf_counter
import sys

def multiply(a,b):
    out=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):
            out[i+j]+=x*y
    return out

def shifted(t,W,B):
    left=right=[1]
    for i in range(t):
        a=2*i-t+1; b=2*i+1
        left=multiply(left,[24*B*B+12*a*B+W-5*t*t-1-6*a-6*a*a,48*B+12*a,24])
        right=multiply(right,[24*B*B-6*b*b,48*B,24])
    return [a-b for a,b in zip(left,right)]

def bracket(t):
    return [(11,1),(24,0),(3,9),(8,16),(3,9),(24,0)][t%6]

def passes(t,B):
    L,R=bracket(t)
    p=shifted(t,-L,B); q=shifted(t,R,B)
    return p[0]<0 and max(p)<=0 and q[0]>0 and min(q)>=0

def threshold(t):
    lo=t+1; hi=max(lo,(2*t*t+2)//3)
    assert passes(t,hi), ('fixed threshold failed',t,hi)
    while lo<hi:
        mid=(lo+hi)//2
        if passes(t,mid): hi=mid
        else: lo=mid+1
    assert passes(t,lo)
    assert lo==t+1 or not passes(t,lo-1)
    return lo

calls=0
def diff(n,k,t):
    global calls
    calls+=1
    a=b=1
    for i in range(t): a*=(n-i)*(k+i+1)
    for i in range(2*t): b*=n-k-i
    return a-b

def root(n,t):
    lo,hi=1,(n-3*t)//2
    if lo>hi:return None
    if diff(n,lo,t)>0 or diff(n,hi,t)<0:return None
    while lo<hi:
        mid=(lo+hi)//2
        if diff(n,mid,t)<0:lo=mid+1
        else:hi=mid
    return lo if diff(n,lo,t)==0 else None

print('Python',sys.version.split()[0]);start=perf_counter()
ctrl=[(n,k) for n in range(5,1201) if (k:=root(n,1)) is not None]
assert ctrl==[(15,5),(104,39),(714,272)],ctrl
assert all(comb(n,k)==comb(n-1,k+1) for n,k in ctrl)
print('t=1 positive controls',ctrl)
# Independently compare sign against actual binomial coefficients on deterministic boundary and midpoint fixtures.
check=0
for t in range(21,41):
    for n in (3*t+2,3*t+3,4*t+5,10*t+7):
        hi=(n-3*t)//2
        for k in sorted({1,(1+hi)//2,hi}):
            a=diff(n,k,t); b=comb(n,k)-comb(n-t,k+t)
            assert (a>0)-(a<0)==(b>0)-(b<0)
            check+=1
print('direct binomial sign controls',check)
calls=0;total=0;hits=[];fixedrows=0
for t in range(21,41):
    B=threshold(t); nmax=2*B-t-2 # strict Q<B => n<2B-t-1
    nmin=3*t+2
    rows=max(0,nmax-nmin+1)
    fixedrows+=max(0,3*t*t-t-2-nmin+1)
    got=[(n,k,t) for n in range(nmin,nmax+1) if (k:=root(n,t)) is not None]
    assert all(comb(n,k)==comb(n-t,k+t) for n,k,t in got)
    total+=rows;hits.extend(got)
    print('t',t,'B',B,'nmax',nmax,'rows',rows,'hits',len(got))
print('TOTAL',total,'exact diff calls',calls,'hits',hits,'candidate 3t² bound rows',fixedrows)
print('elapsed_seconds',round(perf_counter()-start,3))
