import random, itertools

def count(order, n):
    out = set()
    for c in range(n):
        others = sorted((x for x in range(n) if x != c),
                        key=lambda x: order[(min(c,x), max(c,x))])
        m = 1 << c; out.add(m)
        for x in others:
            m |= 1 << x; out.add(m)
    return len(out)

def pairs_of(n): return [(i,j) for i in range(n) for j in range(i+1,n)]

def exhaustive(n):
    ps = pairs_of(n); best = 0
    for perm in itertools.permutations(range(len(ps))):
        c = count({p: perm[i] for i,p in enumerate(ps)}, n)
        if c > best: best = c
    return best

def anneal(n, iters, seed):
    rng = random.Random(seed); ps = pairs_of(n)
    perm = list(range(len(ps))); rng.shuffle(perm)
    order = {p: perm[i] for i,p in enumerate(ps)}
    cur = count(order, n); best = cur
    for it in range(iters):
        a, b = rng.randrange(len(ps)), rng.randrange(len(ps))
        if a == b: continue
        pa, pb = ps[a], ps[b]
        order[pa], order[pb] = order[pb], order[pa]
        new = count(order, n)
        if new >= cur or rng.random() < 0.02:
            cur = new
            if cur > best: best = cur
        else:
            order[pa], order[pb] = order[pb], order[pa]
    return best

conj = {2:3, 3:6, 4:12, 5:19, 6:29, 7:40}
print("CONTROL - exhaustive where feasible, annealing otherwise")
print(f"{'n':>2} {'conjectured':>12} {'computed':>9} {'method':>12} {'trivial max':>12}")
ok = True
for n in (2,3,4,5):
    b = exhaustive(n); m = "exhaustive"
    s = "" if b == conj[n] else "  <-- MISMATCH"
    if b != conj[n]: ok = False
    print(f"{n:>2} {conj[n]:>12} {b:>9} {m:>12} {n*n-n+1:>12}{s}")
# n = 6 is NOT a control. It is the finding: the conjecture says 29 and this
# lane's construction reaches 30, so DISAGREEMENT here is the expected result
# and agreement would be the failure. Keeping it inside `ok` would have made
# the refutation read as a broken method -- caught on 2026-12-17 while giving
# this script an exit code, which is the point: adding an exit code is not
# free, and a wrong one turns a finding into a failure.
exceeds_at_6 = False
for n in (6,):
    b = max(anneal(n, 120000, 7+s) for s in range(6)); m = "annealing"
    exceeds_at_6 = b > conj[n]
    st = "  <-- EXCEEDS, which is this lane's finding" if b > conj[n] else (
        "" if b == conj[n] else "  <-- BELOW the conjecture")
    print(f"{n:>2} {conj[n]:>12} {b:>9} {m:>12} {n*n-n+1:>12}{st}")
print("  ok    method reproduces A263511 on every n where the conjecture holds"
      if ok else "  FAIL  method disagrees with the conjecture on a CONTROL value")
print("  ok    and exceeds it at n=6, as the counterexample requires"
      if exceeds_at_6 else "  FAIL  n=6 did not exceed 29; the counterexample is not reproduced")
print()
print("n = 7 :  conjecture 40 | preprint claims 41 | trivial upper bound 43")
best = 0
for s in range(14):
    b = anneal(7, 150000, 1000+s)
    if b > best: best = b
    print(f"   seed {1000+s}: run={b}  best={best}")
print()
print(f"MAXIMUM FOUND FOR n=7 : {best}")

# Two conditions, and they point opposite ways on purpose: the method must
# AGREE with A263511 on the exhaustive controls n=2..5, and must EXCEED it at
# n=6. The n=7 search printed below is a measurement, not a gate.
raise SystemExit(0 if ok and exceeds_at_6 else 1)
