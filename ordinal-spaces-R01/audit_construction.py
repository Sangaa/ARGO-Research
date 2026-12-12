"""Audit of WASL's inductive construction for #264, implemented from its PROSE only.

Shares no code with search.py. Ball counting follows Keller-Petrov Definitions
1.2 and 3.1 exactly as verify_n6_counterexample.py does: cuts of Sp(c) with A a
nonempty down-set, Sp(c) including 0, balls counted as distinct SETS.

Narrow band: all distances in [1,2), so the largest is under twice the smallest
and the triangle inequality is free. Checked, not assumed.
"""
from fractions import Fraction as F
from itertools import combinations, permutations

def count_balls(order, n, check_axioms=False):
    d = {}
    for r, (i, j) in enumerate(order):
        v = F(1000 + r, 1000)
        d[(i, j)] = v; d[(j, i)] = v
    for i in range(n): d[(i, i)] = F(0)
    assert len(order) == n*(n-1)//2, f"n={n}: {len(order)} pairs, need {n*(n-1)//2}"
    assert len({tuple(sorted(p)) for p in order}) == len(order), "duplicate pair"
    if check_axioms:
        assert all(d[(i,j)] == d[(j,i)] for i in range(n) for j in range(n))
        assert all((d[(i,j)] == 0) == (i == j) for i in range(n) for j in range(n))
        assert all(d[(i,j)] > 0 for i,j in combinations(range(n),2))
        assert all(d[(x,z)] <= d[(x,y)] + d[(y,z)] for x,y,z in permutations(range(n),3))
        assert len({d[(i,j)] for i,j in combinations(range(n),2)}) == n*(n-1)//2
    balls = set()
    for c in range(n):
        Sp = sorted({d[(c,x)] for x in range(n)})
        for k in range(1, len(Sp)+1):
            A = set(Sp[:k])
            balls.add(frozenset(x for x in range(n) if d[(c,x)] in A))
    return len(balls)

def P(s):  # "01 12 23" -> [(0,1),(1,2),(2,3)]
    return [(int(t[0]), int(t[1])) for t in s.split()]

# the two deposited starts, verbatim from the delivery
EVEN0, EVEN1 = P("01 12 23"), P("03 02 13")
ODD0,  ODD1  = P("01 12 23 34"), P("03 02 04 14 13 24")

def step(head, tail, n, endpoints, lead=None):
    """One round: insert a=n, b=n+1 at the ORIGINAL separator (between head and
    tail). a's edges to every old vertex first, then b's likewise; inside each
    block the start-path endpoints come first, then the remaining vertices in
    their order. ab goes last of all. The old order is preserved."""
    a, b = n, n+1
    first = list(lead) if lead else list(endpoints)
    rest = [v for v in range(n) if v not in first]
    vorder = first + rest
    A = [(a, v) for v in vorder]
    B = [(b, v) for v in vorder]
    return head, A + B + tail + [(a, b)]

def run(start_head, start_tail, endpoints, nmax, control_at=None, control_lead=None):
    out = {}
    head, tail, n = start_head, start_tail, len(endpoints) + len(
        {v for p in start_head+start_tail for v in p}) - len(endpoints)
    n = len({v for p in start_head + start_tail for v in p})
    out[n] = count_balls(head + tail, n, check_axioms=True)
    ctrl = None
    while n + 2 <= nmax:
        if control_at == n and control_lead is not None:
            _, bad_tail = step(head, tail, n, endpoints, lead=control_lead)
            ctrl = (n+2, count_balls(head + bad_tail, n+2))
        head, tail = step(head, tail, n, endpoints)
        n += 2
        out[n] = count_balls(head + tail, n, check_axioms=(n <= 9))
    return out, ctrl

def M(n):
    if n == 2: return 3
    if n == 3: return 6
    return n*n - n if n % 2 == 0 else n*n - n - 1

print("1. the two deposited starts")
for label, h, t, n, want in (("even  01 12 23 | 03 02 13", EVEN0, EVEN1, 4, 12),
                             ("odd   01 12 23 34 | 03 02 04 14 13 24", ODD0, ODD1, 5, 19)):
    got = count_balls(h + t, n, check_axioms=True)
    print(f"   n={n}  {label}\n         balls={got}  claimed={want}  closed form={M(n)}  "
          f"{'OK' if got == want == M(n) else 'MISMATCH'}")

print("\n2. iterate the construction, both families, to n=29")
ev, ctrl_ev = run(EVEN0, EVEN1, (0,3), 28, control_at=6, control_lead=(4,))
od, _       = run(ODD0,  ODD1,  (0,4), 29)
bad = []
for fam, res in (("even", ev), ("odd", od)):
    for n in sorted(res):
        hit = res[n] == M(n)
        if not hit: bad.append((fam, n, res[n], M(n)))
    span = f"{min(res)}..{max(res)}"
    print(f"   {fam}: sizes {span}  "
          f"{'every size equals the closed form' if all(res[k]==M(k) for k in res) else 'MISMATCHES'}")
print(f"   mismatches: {bad if bad else 'none'}")

print("\n3. the gain per round is exactly 4n+2")
g = []
for fam, res in (("even", ev), ("odd", od)):
    ks = sorted(res)
    for n, m in zip(ks, ks[1:]):
        if res[m] - res[n] != 4*n + 2: g.append((fam, n, res[m]-res[n], 4*n+2))
print(f"   deviations: {g if g else 'none'}")

print("\n4. their implementation control: 6 -> 8 leading with the isolated vertex 4")
print(f"   got {ctrl_ev}, claimed (8, 55); correct order gives {ev.get(8)}  "
      f"{'REPRODUCED' if ctrl_ev == (8,55) and ev.get(8)==56 else 'NOT REPRODUCED'}")

print("\n5. the four recounted witnesses")
for n, claim in ((6,30),(7,41),(8,56),(9,71)):
    got = ev.get(n, od.get(n))
    print(f"   n={n}: construction {got}, reported {claim}, closed form {M(n)}  "
          f"{'agree' if got == claim == M(n) else 'DISAGREE'}")

ok = (not bad) and (not g) and ctrl_ev == (8,55)
print(f"\nRESULT={'PASS' if ok else 'FAIL'}")
raise SystemExit(0 if ok else 1)
