"""The upper-bound proof rests on two structural claims. Machine-check them.
  (a) the nearest-neighbour map has no cycle of length >= 3
  (b) the farthest map has no cycle of length >= 3
If either is false the bound collapses, so test them over many random orders."""
import random, itertools

def maps(order, n):
    nn, far = {}, {}
    for c in range(n):
        oth = sorted((x for x in range(n) if x != c),
                     key=lambda x: order[(min(c,x), max(c,x))])
        nn[c] = oth[0]; far[c] = oth[-1]
    return nn, far

def cycles(f, n):
    out = []
    for s in range(n):
        seen, cur = {}, s
        while cur not in seen:
            seen[cur] = len(seen); cur = f[cur]
        out.append(len(seen) - seen[cur])
    return out

rng = random.Random(20261211)
bad_nn = bad_far = 0; trials = 0
maxcyc_nn = maxcyc_far = 0
odd_far_injective = 0; odd_trials = 0
for n in range(3, 10):
    pairs = [(i,j) for i in range(n) for j in range(i+1,n)]
    for _ in range(4000):
        perm = list(range(len(pairs))); rng.shuffle(perm)
        order = {p: perm[i] for i,p in enumerate(pairs)}
        nn, far = maps(order, n)
        cn, cf = max(cycles(nn,n)), max(cycles(far,n))
        maxcyc_nn = max(maxcyc_nn, cn); maxcyc_far = max(maxcyc_far, cf)
        if cn > 2: bad_nn += 1
        if cf > 2: bad_far += 1
        if any(nn[c] == c for c in range(n)): bad_nn += 1
        if any(far[c] == c for c in range(n)): bad_far += 1
        if n % 2 == 1:
            odd_trials += 1
            if len(set(far.values())) == n: odd_far_injective += 1
        trials += 1

print(f"trials: {trials} random orders, n = 3..9")
print(f"  (a) nearest-neighbour map: longest cycle seen = {maxcyc_nn}, violations = {bad_nn}")
print(f"  (b) farthest map:          longest cycle seen = {maxcyc_far}, violations = {bad_far}")
print(f"  (c) odd n: trials {odd_trials}, times the farthest map was injective = {odd_far_injective}")
print()
print("  both maps show only 2-cycles and no fixed point" if bad_nn==0 and bad_far==0 else "  CLAIM BROKEN")
print("  the farthest map was never injective for odd n, as the parity argument requires"
      if odd_far_injective == 0 else "  PARITY CLAIM BROKEN")
print()
print("so: at least one size-2 collision always; plus one size-(n-1) collision when n is odd")
print("=> M(n) <= n^2 - n   (n>=3),   and   M(n) <= n^2 - n - 1   (odd n >= 5)")

raise SystemExit(0 if bad_nn == 0 and bad_far == 0 and odd_far_injective == 0 else 1)
