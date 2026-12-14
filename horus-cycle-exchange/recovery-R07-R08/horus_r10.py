"""Independent witness checker and strict integer input boundary for R09.
Feasibility and objective verification do not certify optimality.
"""
from horus_r09 import solve

def validate(N,w,c,k):
    if type(k) is not int or k<0 or len(N)!=len(w): raise ValueError('shape/budget')
    if any(type(x) is not int for x in w) or any(type(x) is not int or x<0 for x in c): raise ValueError('weights/costs')
    rows=[]
    for row in N:
        row=list(row)
        if any(type(x) is not int or not 0<=x<len(c) for x in row) or len(set(row))!=len(row): raise ValueError('indices/duplicates')
        rows.append(row)
    return rows

def verify(N,w,c,k,result):
    N=validate(N,w,c,k)
    if result is None:return False
    v,ids,removed=result
    if type(v) is not int or any(type(i) is not int or not 0<=i<len(N) for i in ids):return False
    if len(set(ids))!=len(ids) or any(type(i) is not int for i in removed):return False
    expected={j for i in ids for j in N[i]}
    return len(removed)==len(expected)<=k and set(removed)==expected and v==sum(w[i] for i in ids)-sum(c[j] for j in expected)

def run(N,w,c,k):
    N=validate(N,w,c,k)
    r=solve(N,w,c,k)
    if r is not None and not verify(N,w,c,k,r):raise RuntimeError('invalid witness')
    return r

if __name__=='__main__':
    import random,time,tracemalloc
    from horus_r07 import brute
    rng=random.Random(1010);count=0
    for _ in range(1000):
        n=rng.randrange(1,11);N=[[i] for i in range(n)]
        for i in range(n-1):
            if rng.random()<.7:N[i].append(n+i);N[i+1].append(n+i)
        w=[rng.randrange(-4,20) for i in N];c=[rng.randrange(8) for _ in range(2*n)];k=rng.randrange(2*n+1)
        r=run(N,w,c,k);assert r[0]==brute(N,w,c,k);count+=1
    for args in [([[0,0]],[2],[1],1),([[0]],[float('nan')],[1],1),([[0]],[2],[float('inf')],1),([[0]],[True],[1],1)]:
        try:run(*args)
        except ValueError:pass
        else:raise AssertionError(args)
    args=([[0],[1]],[3,3],[1,1],2)
    for r in [(5,[0,1],[0,1]),(4,[0,1],[0]),(4,[0,0],[0]),(4,[-1,1],[0,1])]:assert not verify(*args,r)
    assert verify(*args,(2,[0],[0])) # feasible but suboptimal: deliberate boundary
    print('PASS',count,'oracle comparisons; 4 invalid inputs; 4 corrupted witnesses; feasible suboptimal accepted as intended')
    for n in (32,128,512):
        N=[[i,i+1] for i in range(n)];w=[3]*n;c=[1]*(n+1);k=16
        tracemalloc.start();t=time.perf_counter();r=run(N,w,c,k);elapsed=time.perf_counter()-t;_,peak=tracemalloc.get_traced_memory();tracemalloc.stop()
        assert r[0]==29
        print(n,'budget',k,'gain',r[0],'seconds',round(elapsed,4),'peak bytes',peak)
