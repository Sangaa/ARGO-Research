#!/usr/bin/env python3
"""Independent spot-check of the two novel claims in CLAUDE_REV_R44.
Written from the model description, not from the monitor's probe."""
from fractions import Fraction as F
from itertools import combinations, product
import sys

def parities(n):
    return [a for a in range(1, 1 << n)]          # nonzero parity vectors

def dot(a, x):
    return bin(a & x).count("1") & 1

def accuracy(partition, n):
    """A = E_cell E_query [ best constant guess ]; uniform state, uniform nonzero parity."""
    N = 1 << n
    P = parities(n)
    tot = F(0)
    for cell in partition:
        w = F(len(cell), N)
        for a in P:
            ones = sum(dot(a, x) for x in cell)
            p = F(ones, len(cell))
            tot += w * F(1, len(P)) * max(p, 1 - p)
    return tot

def exact_count(partition, n):
    """nonzero parities constant on every cell."""
    c = 0
    for a in parities(n):
        if all(len({dot(a, x) for x in cell}) == 1 for cell in partition):
            c += 1
    return c

def bipartitions(N):
    """unordered 2-cell partitions, both cells nonempty"""
    states = list(range(N))
    out = []
    for r in range(1, N):
        for A in combinations(states[1:], r - 1):
            cell = (0,) + A
            comp = tuple(s for s in states if s not in cell)
            if comp:
                out.append((cell, comp))
    return out

def all_partitions(items):
    items = list(items)
    if not items:
        yield []
        return
    first, rest = items[0], items[1:]
    for p in all_partitions(rest):
        for i in range(len(p)):
            yield p[:i] + [(first,) + p[i]] + p[i+1:]
        yield [(first,)] + p

fails = []

print("CLAIM C0 -- the 37/56 optimum is attained by 56 bipartitions, all of profile 3/5")
bp = bipartitions(8)
print(f"  bipartitions of 8 states: {len(bp)}  (review says 127)")
if len(bp) != 127: fails.append(f"bipartition count {len(bp)}")
scored = [(accuracy(p, 3), p) for p in bp]
best = max(s for s, _ in scored)
opt = [p for s, p in scored if s == best]
profiles = sorted({tuple(sorted(len(c) for c in p)) for p in opt})
print(f"  max A = {best}   (review says 37/56 = {F(37,56)})")
print(f"  attained by {len(opt)} bipartitions   (review says 56)")
print(f"  cell-size profiles among the optima: {profiles}   (review says only 3/5)")
if best != F(37, 56): fails.append(f"max A {best}")
if len(opt) != 56: fails.append(f"optima count {len(opt)}")
if profiles != [(3, 5)]: fails.append(f"profiles {profiles}")
# and: is EVERY 3/5 split optimal?
all35 = [p for p in bp if sorted(len(c) for c in p) == [3, 5]]
print(f"  every 3/5 split optimal? {all(accuracy(p,3)==best for p in all35)}  ({len(all35)} such splits)")
if len(all35) != 56: fails.append(f"3/5 splits {len(all35)}")
# exactness at the accuracy optimum
ex_at_opt = {exact_count(p, 3) for p in opt}
print(f"  exact queries at the accuracy optimum: {ex_at_opt}  (review says 0)")
if ex_at_opt != {0}: fails.append(f"exact at opt {ex_at_opt}")

print("\n  and at N=4: review says max A = 3/4 by all 4 splits of profile 1/3")
bp4 = bipartitions(4)
sc4 = [(accuracy(p, 2), p) for p in bp4]
b4 = max(s for s, _ in sc4)
o4 = [p for s, p in sc4 if s == b4]
pr4 = sorted({tuple(sorted(len(c) for c in p)) for p in o4})
print(f"  max A = {b4} (says 3/4), attained by {len(o4)} (says 4), profiles {pr4} (says 1/3)")
if (b4, len(o4), pr4) != (F(3,4), 4, [(1,3)]): fails.append(f"N=4 C0 {b4} {len(o4)} {pr4}")

print("\nCLAIM C3' -- co-attainment of max A and max exact happens iff M = N-1")
for n in (2, 3):
    N = 1 << n
    byM = {}
    for p in all_partitions(range(N)):
        M = len(p)
        byM.setdefault(M, []).append(tuple(p))
    for M in sorted(byM):
        if not (1 < M < N):          # interior only
            continue
        ps = byM[M]
        accs = [accuracy(p, n) for p in ps]
        exs = [exact_count(p, n) for p in ps]
        aM, eM = max(accs), max(exs)
        co = [p for p, a, e in zip(ps, accs, exs) if a == aM and e == eM]
        verdict = "CO-ATTAINS" if co else "antagonistic"
        expect = (M == N - 1)
        ok = bool(co) == expect
        print(f"  N={N} M={M}: maxA={str(aM):8s} maxExact={eM}  {verdict:13s} "
              f"M==N-1? {expect}   {'ok' if ok else 'MISMATCH'}")
        if not ok: fails.append(f"C3' N={N} M={M} co={bool(co)} expect={expect}")

print()
if fails:
    print(f"INDEPENDENT_CHECK=FAIL ({len(fails)})")
    for f in fails: print("  -", f)
    sys.exit(1)
print("INDEPENDENT_CHECK=PASS -- both novel claims reproduce on a separately written path")
