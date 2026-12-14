from horus_r16 import solve
from random import Random
from itertools import combinations
# Transfer boundary: new-new conflicts are absent from R16.
def oracle(N,w,c,b,B,edges):
    best=0
    for mask in range(1<<len(w)):
        S={i for i in range(len(w)) if mask>>i&1}
        if any(i in S and j in S for i,j in edges):continue
        R={j for i in S for j in N[i]}
        if sum(b[j] for j in R)<=B:best=max(best,sum(w[i] for i in S)-sum(c[j] for j in R))
    return best

def guarded(N,w,c,b,B,edges):
    # Conservative admission: no mutual conflicts, even if redundant.
    if edges:return 'UNSUPPORTED',None
    return 'SUPPORTED',solve(N,w,c,b,B)[0]

if __name__=='__main__':
    a=([[],[]],[5,6],[],[],0)
    assert solve(*a)[0]==11 and oracle(*a,[(0,1)])==6
    rng=Random(18); bad=0
    for _ in range(300):
        n=6;N=[[j for j in range(4) if rng.random()<.4] for i in range(n)];w=[rng.randrange(-2,10) for i in N];c=[rng.randrange(4) for j in range(4)];b=[rng.randrange(3) for j in range(4)];B=rng.randrange(6);a=N,w,c,b,B
        edges=[e for e in combinations(range(n),2) if rng.random()<.25] or [(0,1)]
        assert guarded(*a,[] )==('SUPPORTED',oracle(*a,[]))
        assert guarded(*a,edges)==('UNSUPPORTED',None)
        bad+=solve(*a)[0]>oracle(*a,edges)
    print('counterexample: unrestricted=11, conflict-aware=6')
    print('300 supported oracle matches; 300 conflict models rejected; strict overestimates:',bad)
