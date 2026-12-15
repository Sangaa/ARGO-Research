from itertools import combinations_with_replacement, product


def ideal(a, p, T):
    S, C, E = [], [], []
    for ai, pi in zip(a, p):
        S.append(max(ai, C[-1] if C else 0))
        C.append(S[-1] + pi)
        E.append(max(T, C[-1], E[-1]+1 if E else 0))
    K = max((sum(e > s for e in E[:i]) for i, s in enumerate(S[1:], 1)), default=0)
    return tuple(S), tuple(C), tuple(E), K


def simulate(a, p, T, K):
    # Independent discrete event state machine. Completion, channel entry,
    # berth clearance, then next start, in that order at each integer tick.
    n = len(a)
    S, C, B, E = [None]*n, [None]*n, [None]*n, [None]*n
    holding = []
    berth = None
    next_start = next_entry = 0
    for t in range(max(a)+sum(p)+max(T,0)+n+2):
        if berth is not None and C[berth] is None and t == S[berth]+p[berth]:
            C[berth] = t
        if next_entry < n and t >= T and C[next_entry] is not None:
            if next_entry in holding:
                holding.remove(next_entry)
            else:
                assert berth == next_entry
                B[berth] = t
                berth = None
            E[next_entry] = t
            next_entry += 1
        if berth is not None and C[berth] is not None and len(holding) < K:
            holding.append(berth)
            B[berth] = t
            berth = None
        if berth is None and next_start < n and t >= a[next_start]:
            berth = next_start
            S[berth] = t
            next_start += 1
        assert len(holding) <= K
        if next_entry == n:
            assert None not in S+C+B+E
            return tuple(S),tuple(C),tuple(B),tuple(E)
    raise AssertionError(('time bound', a,p,T,K))


def main():
    instances=checks=preT=ties=0
    for n in range(1,5):
        for a in combinations_with_replacement(range(5),n):
            for p in product((1,2),repeat=n):
                for T in range(7):
                    S,C,E,kstar=ideal(a,p,T)
                    instances+=1
                    if C[-1]<T:
                        assert kstar==n-1
                        preT+=1
                    if any(e==s for i,s in enumerate(S[1:],1) for e in E[:i]):
                        ties+=1
                    for k in range(n+1):
                        actual=simulate(a,p,T,k)
                        assert (actual[1]==C)==(k>=kstar),(a,p,T,k,kstar,actual,C)
                        if k>=kstar:
                            assert actual[0]==S and actual[3]==E
                        checks+=1
    print(f'instances={instances}; capacity comparisons={checks}; strict pre-T={preT}; equality-time instances={ties}')
    for a,p,T in [((0,0,0),(1,1,1),10),((0,10,20),(1,1,1),10),((0,10),(1,1),10),((0,0,0),(1,1,1),2)]:
        S,C,E,k=ideal(a,p,T)
        print(f'a={a}; p={p}; T={T}; baseline S={S}; C={C}; E={E}; minimum K={k}')
        print(f'  K=0 completions={simulate(a,p,T,0)[1]}')
    print('PASS: bounded grid; general result requires stated model and proof')

if __name__=='__main__':
    main()
