"""Mechanism audit, second attempt. The first encoded the claims wrongly.

mechanism.py tested "every old ball is still a ball" and reported losses. That is
NOT what the proof claims. Its words are: "by projecting away a,b, every old ball
has an extension" -- the old ball is the PROJECTION of a new ball, not still a
ball itself. Of course it is not: inserting a,b in the middle of the order changes
every prefix that reaches past the insertion point. The first test's failures were
my encoding's, not the construction's, and the totals were right throughout.

Encoded as stated this time:
  (i)   for every old ball B there is a new ball B' with B' n {old vertices} = B
  (ii)  at each old centre, the separator prefix C_c has exactly 3 extensions:
        without a,b / with a / with both -> +2 per old centre -> 2n
  (iii) each new centre contributes n+1 balls not obtainable at any old centre
"""
from fractions import Fraction as F

def dmap(order, n):
    d = {}
    for r, (i, j) in enumerate(order):
        v = F(1000+r, 1000); d[(i,j)] = v; d[(j,i)] = v
    for i in range(n): d[(i,i)] = F(0)
    return d

def by_centre(order, n):
    d = dmap(order, n); out = {}
    for c in range(n):
        Sp = sorted({d[(c,x)] for x in range(n)})
        out[c] = [frozenset(x for x in range(n) if d[(c,x)] in set(Sp[:k]))
                  for k in range(1, len(Sp)+1)]
    return out

def P(s): return [(int(t[0]), int(t[1])) for t in s.split()]
EVEN0, EVEN1 = P("01 12 23"), P("03 02 13")
ODD0,  ODD1  = P("01 12 23 34"), P("03 02 04 14 13 24")

def step(head, tail, n, endpoints):
    a, b = n, n+1
    first = list(endpoints); rest = [v for v in range(n) if v not in first]
    vo = first + rest
    return head, [(a,v) for v in vo] + [(b,v) for v in vo] + tail + [(a,b)]

def audit(h, t, endpoints, nmax):
    n = len({v for p in h+t for v in p}); rows = []
    while n + 2 <= nmax:
        old_by_c = by_centre(h+t, n)
        old_all = set().union(*old_by_c.values())
        sep = len(h)                      # the original separator position
        dold = dmap(h+t, n)
        # C_c: the prefix at the separator, per centre
        Cc = {}
        for c in range(n):
            thresh = F(1000+sep-1, 1000)
            Cc[c] = frozenset(x for x in range(n) if dold[(c,x)] <= thresh)
        h, t = step(h, t, n, endpoints); m = n+2
        a, b = n, n+1
        new_by_c = by_centre(h+t, m)
        new_all = set().union(*new_by_c.values())
        olds = set(range(n))

        proj = {frozenset(B & olds) for B in new_all}
        missing = [sorted(B) for B in old_all if B not in proj]

        ext = {}
        for c in range(n):
            ext[c] = sorted(sorted(B) for B in new_by_c[c] if frozenset(B & olds) == Cc[c])

        at_old = set()
        for c in range(n): at_old |= set(new_by_c[c])
        newc = {c: len([B for B in new_by_c[c] if B not in at_old]) for c in (a, b)}

        rows.append((n, m, missing,
                     {c: len(v) for c, v in ext.items()},
                     newc, len(new_all) - len(old_all)))
        n = m
    return rows

print("n->n+2 | old balls with no projection | extensions of C_c per old centre | new centres | gain | 4n+2")
bad = []
for fam, (h, t, e) in (("even", (EVEN0, EVEN1, (0,3))), ("odd", (ODD0, ODD1, (0,4)))):
    print(f"\n[{fam}]")
    for n, m, missing, extc, newc, total in audit(h, t, e, 20):
        ok_i   = not missing
        ok_ii  = sorted(set(extc.values())) == [3]
        ok_iii = sorted(newc.values()) == [n+1, n+1]
        ok_tot = total == 4*n+2
        print(f"  {n:2d}->{m:2d} | {'none' if ok_i else missing[:3]} | "
              f"{'all 3' if ok_ii else extc} | {sorted(newc.values())} (want {n+1},{n+1}) | "
              f"{total} | {4*n+2}  {'OK' if all((ok_i,ok_ii,ok_iii,ok_tot)) else 'FAIL'}")
        if not all((ok_i, ok_ii, ok_iii, ok_tot)):
            bad.append((fam, n, missing[:3], extc, newc, total))
print(f"\ndeviations: {bad if bad else 'none'}")
print(f"RESULT={'PASS' if not bad else 'FAIL'}")
raise SystemExit(0 if not bad else 1)
